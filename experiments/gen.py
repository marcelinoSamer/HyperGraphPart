"""Generate a netlist with a hidden good bisection.

usage: python3 experiments/gen.py N MAXPINS SEED [CROSS] > file.txt

The cells are split into two hidden halves. Each net takes 2..MAXPINS cells from one
half, except a fraction CROSS (default 0.05) of nets, which take them from all cells.
Names are shuffled, so they say nothing about the halves. The first line is a comment
with the cut of the hidden split: a good partitioner should get close to it or below it.
"""
import random
import sys


def make(n, maxpins, seed, cross=0.05):
    """Return (cells, nets, planted_cut) in the same form as run.parse."""
    rng = random.Random(seed)
    cells = [f'c{i}' for i in range(n)]
    rng.shuffle(cells)
    halves = [cells[:n // 2], cells[n // 2:]]
    half0 = set(halves[0])
    nets = {}
    for j in range(int(1.5 * n)):
        pool = cells if rng.random() < cross else halves[rng.random() < 0.5]
        nets[f'n{j}'] = rng.sample(pool, rng.randint(2, maxpins))
    planted_cut = sum(1 for pins in nets.values() if len({c in half0 for c in pins}) == 2)
    return sorted(cells), nets, planted_cut


if __name__ == '__main__':
    n, maxpins, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    cross = float(sys.argv[4]) if len(sys.argv) > 4 else 0.05
    cells, nets, planted_cut = make(n, maxpins, seed, cross)
    print(f'# generated: n={n} maxpins={maxpins} seed={seed} cross={cross} planted cut={planted_cut}')
    print('.cells', *cells)
    for name, pins in nets.items():
        print('.net', name, *pins)
