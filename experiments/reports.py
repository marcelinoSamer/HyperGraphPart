"""Report items 1-5 for the slides, measured on the student's own run.py.

usage: experiments/.venv/bin/python experiments/reports.py N     (N = 1, 2, 3, 4 or 5)
Plots go to experiments/results/. Items 1-4 use tests/fm/visible/part40.txt.
"""
import os
import platform
import random
import statistics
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

PART40 = os.path.join(HERE, '..', 'tests', 'fm', 'visible', 'part40.txt')
OUT = os.path.join(HERE, 'results')
MACHINE = f'{platform.machine()} {platform.system()}, Python {platform.python_version()}'


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches='tight')
    print('saved', path)


def report1(seed=1):
    """Cut after every move of one pass, with the kept prefix marked."""
    cells, nets, _ = run.parse(PART40)
    part0 = run.random_start(cells, random.Random(seed))
    # fm_pass calls cut_size once before the first move and once after every move,
    # so recording those calls gives the cut after each move without changing run.py
    cuts, real_cut_size = [], run.cut_size
    run.cut_size = lambda nets, part0: cuts.append(real_cut_size(nets, part0)) or cuts[-1]
    try:
        run.fm_pass(cells, nets, part0)
    finally:
        run.cut_size = real_cut_size
    kept = cuts.index(min(cuts))  # first (shortest) prefix with the smallest cut
    print('cut after move 0..k:', cuts)
    print(f'kept prefix: {kept} moves, cut {cuts[0]} -> {cuts[kept]}')
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(range(len(cuts)), cuts, marker='.')
    ax.axvline(kept, color='red', linestyle='--', label=f'kept prefix: {kept} moves (cut {cuts[kept]})')
    ax.set(xlabel='moves made in the pass', ylabel='cut (nets)',
           title=f'One FM pass on part40.txt (random start, seed {seed})')
    ax.legend()
    save(fig, 'report1_cut_per_move.png')


def report2(seed=1):
    """Cut after each pass of one run, until it stops improving."""
    cells, nets, _ = run.parse(PART40)
    cuts, real_fm_pass = [], run.fm_pass

    def recording_pass(cells, nets, part0):
        if not cuts:
            cuts.append(run.cut_size(nets, part0))  # cut of the start, before pass 1
        result = real_fm_pass(cells, nets, part0)
        cuts.append(run.cut_size(nets, part0))
        return result

    run.fm_pass = recording_pass
    try:
        run.fm_full(cells, nets, starts=1, seed=seed)
    finally:
        run.fm_pass = real_fm_pass
    print('cut at start, then after each pass:', cuts)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(range(len(cuts)), cuts, marker='o')
    ax.set(xlabel='passes completed', ylabel='cut (nets)',
           title=f'FM passes on part40.txt until no improvement (seed {seed})')
    ax.set_xticks(range(len(cuts)))
    save(fig, 'report2_cut_per_pass.png')


def report3(runs=10):
    """At least 10 random balanced starts: best, median and worst cut, and run time."""
    cells, nets, _ = run.parse(PART40)
    cuts, times = [], []
    for seed in range(1, runs + 1):
        t = time.perf_counter()
        cuts.append(run.cut_size(nets, run.fm_full(cells, nets, starts=1, seed=seed)))
        times.append(time.perf_counter() - t)
        print(f'start {seed:2}: cut {cuts[-1]:3}  {times[-1]:.3f} s')
    print(f'best {min(cuts)}, median {statistics.median(cuts)}, worst {max(cuts)}')
    print(f'time per start: mean {statistics.mean(times):.3f} s, total {sum(times):.2f} s  ({MACHINE})')


def report4():
    """Hypergraph FM vs. a partition found on the clique-expanded graph."""
    cells, nets, _ = run.parse(PART40)
    adj = kl_clique.clique_graph(cells, nets)
    fm = run.fm_full(cells, nets)
    kl = kl_clique.kl(cells, nets)
    print('partition             cut nets (hypergraph)   cut edges (clique graph)')
    print(f'FM on hyperedges      {run.cut_size(nets, fm):>10}   {kl_clique.graph_cut(adj, fm):>24}')
    print(f'KL on clique graph    {run.cut_size(nets, kl):>10}   {kl_clique.graph_cut(adj, kl):>24}')
    big = [p for p in nets.values() if len(p) > 2]
    print(f'{len(big)} of {len(nets)} nets have more than 2 cells; a cut p-pin net costs between '
          f'p-1 and p*p/4 edges in the clique graph, but always exactly 1 in the hypergraph')


def report5(sizes=(500, 1000, 2000, 4000), maxpins=6, seed=1):
    """Time per pass on generated netlists of at least 1,000 cells."""
    times = []
    for n in sizes:
        cells, nets, _ = gen.make(n, maxpins, seed)
        part0 = run.random_start(cells, random.Random(seed))
        t = time.perf_counter()
        run.fm_pass(cells, nets, part0)
        times.append(time.perf_counter() - t)
        print(f'n = {n:5}: one pass {times[-1]:7.2f} s   time / n^2 = {times[-1] / n**2 * 1e6:.3f} us')
    print('machine:', MACHINE)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.loglog(sizes, times, marker='o', label='measured')
    ax.loglog(sizes, [times[0] * (n / sizes[0]) ** 2 for n in sizes], '--', label='n^2 reference')
    ax.set(xlabel='cells (generated netlist)', ylabel='time per pass (s)',
           title=f'FM pass time vs. size ({MACHINE})')
    ax.legend()
    save(fig, 'report5_pass_time.png')


if __name__ == '__main__':
    {'1': report1, '2': report2, '3': report3, '4': report4, '5': report5}[sys.argv[1]]()
