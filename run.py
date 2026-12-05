import sys
import math

def parse(path):
    """Read a netlist. Returns (cells, nets, init): a list of cell names,
    a dict net name -> list of its cells, and the list of .init cells."""
    tokens = []
    with open(path) as f:
        for line in f:
            tokens += line.split('#', 1)[0].split()

    # Group tokens by directive, so a directive may span several lines.
    groups = []
    for t in tokens:
        if t.startswith('.'):
            groups.append([t])
        elif groups:
            groups[-1].append(t)
        else:
            sys.exit(f'{path}: "{t}" before any directive')

    cells, nets, init = [], {}, []
    for g in groups:
        if g[0] == '.cells':
            cells += g[1:]
        elif g[0] == '.net' and len(g) > 1:
            nets[g[1]] = list(dict.fromkeys(g[2:]))  # drop repeated pins
        elif g[0] == '.init':
            init += g[1:]
        else:
            sys.exit(f'{path}: bad directive {" ".join(g)}')
    return cells, nets, init


def cut_size(nets, part0):
    """Number of nets with cells on both sides."""
    return sum(1 for pins in nets.values() if len({c in part0 for c in pins}) == 2)


def print_result(cells, nets, part0):
    part1 = [c for c in cells if c not in part0]
    print('CUT', cut_size(nets, part0))
    print(' '.join(['PART0'] + sorted(part0)))
    print(' '.join(['PART1'] + sorted(part1)))

def balance_bounds(cells):
    #return the lower and upper bounds on the number of cells in PART0
    n = len(cells)
    return math.floor(0.4 * n), math.ceil(0.6 * n)

def cell_nets(cells, nets):
    #return a dict cell name -> list of its nets
    result = {c: [] for c in cells}
    for net, pins in nets.items():
        for c in pins:
            result[c].append(net)
    return result

def gains(cell, nets, cnets, part0):
    #Return the decrease in cut size caused by moving cell
    gain = 0
    for net in cnets[cell]:
        pins = nets[net]

        if len(pins) < 2:
            continue

        cells_in_part0 = sum(pin in part0 for pin in pins)
        cells_in_part1 = len(pins) - cells_in_part0

        if cell in part0:
            if cells_in_part0 == 1:
                gain += 1
            elif cells_in_part0 == len(pins):
                gain -= 1
        else:
            if cells_in_part1 == 1:
                gain += 1
            elif cells_in_part1 == len(pins):
                gain -= 1

    return gain   
    



def fm_pass(cells, nets, part0):
    lower_bound, upper_bound = balance_bounds(cells)
    cnets = cell_nets(cells, nets)
    locked = set()

    best_cut = cut_size(nets, part0)
    best_part0 = set(part0)

    while True:
        #Compute gains for all unlocked cells.
        cell_gains = {
            c: gains(c, nets, cnets, part0)
            for c in cells
            if c not in locked
        }
        if not cell_gains:
            break

        #Find the best gain that maintains balance.
        #Tie-break by ascending cell name.
        best_cell = None
        best_gain = -math.inf
        for cell in sorted(cell_gains):
            gain = cell_gains[cell]
            new_part0_size = len(part0) + (1 if cell not in part0 else -1)

            if lower_bound <= new_part0_size <= upper_bound:
                if gain > best_gain or (
                    gain == best_gain
                    and (best_cell is None or cell < best_cell)
                ):
                    best_gain = gain
                    best_cell = cell

        if best_cell is None:
            break

        #Move the best cell to the other partition and lock it.
        if best_cell in part0:
            part0.remove(best_cell)
        else:
            part0.add(best_cell)
        locked.add(best_cell)

        #Keep the partition from the best prefix. Since equal cuts
        #are deliberately not replaced, the first and shortest prefix wins.
        current_cut = cut_size(nets, part0)
        if current_cut < best_cut:
            best_cut = current_cut
            best_part0 = set(part0)

        #So now it saves the whole best cut not just the gain coming from it (to allow for rollingback)    

    #Roll back to the best cut found during this pass.
    part0.clear()
    part0.update(best_part0)
    return part0


def random_start(cells, rng):
    #Random balanced start
    lower_bound, upper_bound = balance_bounds(cells)
    size = rng.randint(lower_bound, upper_bound)
    return set(rng.sample(cells, size))


def fm_full(cells, nets, starts=10, seed=3304):
    #from several random balanced starts, repeat fm_pass until the
    #cut stops improving, and keep the best partition over all starts.
    import random
    rng = random.Random(seed) #fixed (See default argument) seed so runs are reproducible

    best_part0, best_cut = None, math.inf
    for i in range(starts):
        part0 = random_start(cells, rng)
        cut = cut_size(nets, part0)
        while True:
            fm_pass(cells, nets, part0)
            new_cut = cut_size(nets, part0)
            if new_cut >= cut:
                break
            cut = new_cut
        if cut < best_cut:
            best_cut, best_part0 = cut, set(part0)
    return best_part0

def main():
    if len(sys.argv) < 3:
        sys.exit('usage: python3 run.py pass|part|draw FILE [PARTITION]')
    cmd, path = sys.argv[1], sys.argv[2]
    cells, nets, init = parse(path)
    if cmd == 'pass':
        print_result(cells, nets, fm_pass(cells, nets, set(init)))
    elif cmd == 'part':
        print_result(cells, nets, fm_full(cells, nets))
    else:
        sys.exit(f'unknown command {cmd}')


if __name__ == '__main__':
    main()
