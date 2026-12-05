"""Compare FM (run.py), KL on the clique graph and Mt-KaHyPar: cut and run time vs. size.

usage: experiments/.venv/bin/python experiments/compare.py [--big]
Writes experiments/results/compare.csv and compare.png.
--big adds 10k (KL and Mt-KaHyPar), 100k and 1M cells (Mt-KaHyPar only; FM would take hours).
"""
import csv
import os
import platform
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import run
import gen
import kl_clique
import kahypar_run

OUT = os.path.join(HERE, 'results')
MACHINE = f'{platform.machine()} {platform.system()}, Python {platform.python_version()}'


def instances(big):
    for name in ('part12', 'part40'):
        cells, nets, _ = run.parse(os.path.join(HERE, '..', 'tests', 'fm', 'visible', name + '.txt'))
        yield name, cells, nets, None
    for n in (200, 1000, 2000):
        cells, nets, planted = gen.make(n, 6, seed=1)
        yield f'gen{n}', cells, nets, planted
    if big:
        for n in (10_000, 100_000, 1_000_000):
            cells, nets, planted = gen.make(n, 6, seed=1)
            yield f'gen{n}', cells, nets, planted


def timed(f):
    t = time.perf_counter()
    part0 = f()
    return part0, time.perf_counter() - t


def main():
    big = '--big' in sys.argv
    rows = []
    print(f'{"instance":>12} {"cells":>8} {"planted":>8} {"algorithm":>11} {"starts":>6} {"cut":>7} {"seconds":>9}')
    for name, cells, nets, planted in instances(big):
        n = len(cells)
        starts = 10 if n <= 200 else 1  # keep FM and KL under a few minutes on bigger inputs
        algos = []
        if n <= 2000:  # FM recomputes every gain at every move: about 20 s per pass at 4,000 cells
            algos.append(('FM', starts, lambda: run.fm_full(cells, nets, starts=starts)))
        if n <= 10_000:
            algos.append(('KL-clique', starts, lambda: kl_clique.kl(cells, nets, starts=starts)))
        algos.append(('Mt-KaHyPar', 1, lambda: kahypar_run.mtk_partition(cells, nets)))
        lo, hi = run.balance_bounds(cells)
        for algo, s, f in algos:
            part0, secs = timed(f)
            assert lo <= len(part0) <= hi, f'{algo} broke the balance on {name}'
            cut = run.cut_size(nets, part0)
            rows.append([name, n, planted if planted is not None else '', algo, s, cut, f'{secs:.3f}'])
            print(f'{name:>12} {n:>8} {str(planted or ""):>8} {algo:>11} {s:>6} {cut:>7} {secs:>9.3f}', flush=True)

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'compare.csv'), 'w', newline='') as f:
        csv.writer(f).writerows([['instance', 'cells', 'planted_cut', 'algorithm', 'starts', 'cut', 'seconds']] + rows)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
    for algo in ('FM', 'KL-clique', 'Mt-KaHyPar'):
        pts = [(r[1], r[5], float(r[6])) for r in rows if r[3] == algo]
        ax1.loglog([p[0] for p in pts], [max(p[1], 1) for p in pts], marker='o', label=algo)
        ax2.loglog([p[0] for p in pts], [max(p[2], 1e-4) for p in pts], marker='o', label=algo)
    ax1.set(xlabel='cells', ylabel='cut (nets)', title='Cut vs. netlist size')
    ax2.set(xlabel='cells', ylabel='run time (s)', title=f'Run time vs. size ({MACHINE})')
    ax1.legend()
    ax2.legend()
    fig.suptitle('part12, part40 and generated netlists (experiments/gen.py, seed 1, up to 6 pins)')
    path = os.path.join(OUT, 'compare.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    print('saved', path, 'and compare.csv')


if __name__ == '__main__':
    main()
