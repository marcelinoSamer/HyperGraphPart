import sys
import math
from xml.sax.saxutils import escape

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

def read_partition(path):
    """Read a partition file (CUT / PART0 / PART1 lines). Returns the PART0 cells."""
    with open(path) as f:
        for line in f:
            tokens = line.split('#', 1)[0].split()
            if tokens and tokens[0] == 'PART0':
                return set(tokens[1:])
    sys.exit(f'{path}: no PART0 line')
def draw(cells, nets, part0):
    """Return an SVG string: two side regions, every cell labelled, every net as a star."""
    sp, top, gap = 70, 90, 60   # cell spacing, room for title + legend, space between regions (px)
    sides = [sorted(c for c in cells if c in part0), sorted(c for c in cells if c not in part0)]
    biggest = max(1, len(sides[0]), len(sides[1]))
    cols = math.ceil(math.sqrt(biggest))
    rows = math.ceil(biggest / cols)
    region_w, region_h = cols * sp + sp, rows * sp + sp
    width, height = 2 * region_w + gap + 40, top + region_h + 20

    # cells on a grid inside their side's region
    pos = {}
    for side, names in enumerate(sides):
        x0 = 20 + side * (region_w + gap)
        for i, name in enumerate(names):
            pos[name] = (x0 + sp + (i % cols) * sp, top + sp + (i // cols) * sp)

    cut = {n for n, pins in nets.items() if len({c in part0 for c in pins}) == 2}

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" font-family="sans-serif">',
           f'<rect width="{width}" height="{height}" fill="white"/>',
           f'<text x="20" y="30" font-size="20" font-weight="bold">'
           f'CUT {len(cut)} | PART0 {len(sides[0])} cells | PART1 {len(sides[1])} cells</text>',
           '<line x1="20" y1="60" x2="50" y2="60" stroke="red" stroke-width="3"/>',
           '<text x="56" y="65" font-size="14">cut net</text>',
           '<line x1="130" y1="60" x2="160" y2="60" stroke="#bbb"/>',
           '<text x="166" y="65" font-size="14">uncut net</text>',
           '<circle cx="260" cy="60" r="4" fill="black"/>',
           '<text x="270" y="65" font-size="14">net centre</text>',
           '<circle cx="370" cy="60" r="6" fill="steelblue"/>',
           '<text x="380" y="65" font-size="14">cell</text>']

    for side, fill in ((0, '#e8f0fe'), (1, '#fef3e0')):
        x0 = 20 + side * (region_w + gap)
        out.append(f'<rect x="{x0}" y="{top}" width="{region_w}" height="{region_h}" fill="{fill}" stroke="#888"/>')
        out.append(f'<text x="{x0 + 8}" y="{top + 20}" font-size="16">PART{side}</text>')

    # each net as a star from its centre to its cells; cut nets drawn last so they sit on top
    for name in sorted(nets, key=lambda n: (n in cut, n)):
        pins = [c for c in nets[name] if c in pos]
        if not pins:
            continue
        cx = sum(pos[c][0] for c in pins) / len(pins)
        cy = sum(pos[c][1] for c in pins) / len(pins)
        colour, w = ('red', 2.5) if name in cut else ('#bbb', 1)
        for c in pins:
            x, y = pos[c]
            out.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x}" y2="{y}" stroke="{colour}" stroke-width="{w}"/>')
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="black"/>')

    # cells last, so lines do not hide the labels
    for name, (x, y) in pos.items():
        out.append(f'<circle cx="{x}" cy="{y}" r="6" fill="steelblue"/>')
        out.append(f'<text x="{x}" y="{y - 10}" font-size="12" text-anchor="middle">{escape(name)}</text>')

    out.append('</svg>')
    return '\n'.join(out)

def main():
    if len(sys.argv) < 3:
        sys.exit('usage: python3 run.py pass|part|draw FILE [PARTITION]')
    cmd, path = sys.argv[1], sys.argv[2]
    cells, nets, init = parse(path)
    if cmd == 'pass':
        print_result(cells, nets, fm_pass(cells, nets, set(init)))
    elif cmd == 'part':
        print_result(cells, nets, fm_full(cells, nets))
    elif cmd == 'draw':
        if len(sys.argv) < 4:
            sys.exit('usage: python3 run.py draw FILE PARTITION')
        print(draw(cells, nets, read_partition(sys.argv[3])))
    else:
        sys.exit(f'unknown command {cmd}')


if __name__ == '__main__':
    main()
