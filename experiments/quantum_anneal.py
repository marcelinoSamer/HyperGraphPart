"""Bipartitioning as a QUBO (the input format of a quantum annealer), solved with a local
simulated annealer. No quantum hardware is used: dwave-samplers runs on the CPU, but the
same model could be sent unchanged to a D-Wave QPU.

usage: experiments/.venv/bin/python experiments/quantum_anneal.py FILE [BETA] [READS] [SEED]
       experiments/.venv/bin/python experiments/quantum_anneal.py FILE --beta-sweep

One binary variable per cell: x = 1 means PART0. Energy to minimise:

    E(x) = k(x)                                  exact number of cut nets
         + P    * (sum(x) - L - s)^2             wall: 0 anywhere inside floor(0.4n)..ceil(0.6n)
         + beta * ((sum(x)/n - 0.5) / 0.1)^2     bowl: 0 at 50/50, beta at 40/60

s is a small integer stored in a few extra "slack" bits, ranging over 0..U-L, so the wall is
flat inside the window and costs at least P outside it. P > (most nets on one cell), so leaving
the window never pays. beta < 1 makes 50/50 a tie-breaker that never costs a cut.

A net with p cells is cut unless all of them are on one side: 1 - prod(x) - prod(1 - x).
That has degree p, but a QUBO allows degree 2, so dimod.make_quadratic rewrites it by adding
helper variables (each stands for a product of two others), held in place by a penalty
"strength". Too weak and a helper can cheat, so the lowest energy is no longer the true cut
(strength 1-4 failed a brute-force check on random 6-cell netlists; 6 passed all 1,500
splits). Too strong and annealing fails: the provably safe value for part40 (56) gave best
cut 22 instead of 5. Default 6. Results are always scored with run.cut_size, so a cheating
helper can only make a result worse, never report a better cut than the real one.
"""
import itertools
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import dimod
from dwave.samplers import SimulatedAnnealingSampler
import run


def cut_polynomial(nets):
    """Sum over nets of 1 - prod(x) - prod(1 - x), expanded into {term: coefficient}.
    prod(1 - x) = sum over subsets S of (-1)^|S| prod(x in S); the empty-set term cancels the 1."""
    poly = {}
    for pins in nets.values():
        if len(pins) < 2:
            continue  # a one-cell net can never be cut
        for size in range(1, len(pins) + 1):
            for term in itertools.combinations(pins, size):
                poly[term] = poly.get(term, 0) - (-1) ** size
        full = tuple(pins)
        poly[full] = poly.get(full, 0) - 1  # the - prod(x) part
    return {t: c for t, c in poly.items() if c}


def add_square(bqm, coeffs, const, weight):
    """Add weight * (sum(c * v) + const)^2 to bqm, where coeffs = {variable: c}."""
    items = list(coeffs.items())
    for v, c in items:
        bqm.add_linear(v, weight * (c * c + 2 * c * const))  # x^2 = x for binary x
    for (u, a), (v, b) in itertools.combinations(items, 2):
        bqm.add_quadratic(u, v, weight * 2 * a * b)
    bqm.offset += weight * const * const


def slack_coeffs(r):
    """Coefficients 1, 2, 4, ... with the last one cut short, so the bits sum to exactly 0..r."""
    coeffs, total = [], 0
    while total < r:
        c = min(2 ** len(coeffs), r - total)
        coeffs.append(c)
        total += c
    return coeffs


def build_qubo(cells, nets, beta, wall, strength=6.0):
    # strength: penalty that keeps each helper equal to the product it stands for
    bqm = dimod.make_quadratic(cut_polynomial(nets), strength, dimod.BINARY)
    for c in cells:
        bqm.add_variable(c)  # cells that are on no net still need a variable
    n = len(cells)
    lo, hi = run.balance_bounds(cells)
    coeffs = {c: 1 for c in cells}
    coeffs.update({('slack', i): -c for i, c in enumerate(slack_coeffs(hi - lo))})
    add_square(bqm, coeffs, -lo, wall)
    add_square(bqm, {c: 1 for c in cells}, -n / 2, beta / (0.1 * n) ** 2)
    return bqm


def solve(cells, nets, beta=0.5, reads=200, seed=1, sweeps=10000, strength=6.0):
    """Return (part0, stats). Raises the wall and tries again if no sample is balanced."""
    lo, hi = run.balance_bounds(cells)
    degree = {c: 0 for c in cells}
    for pins in nets.values():
        if len(pins) > 1:
            for c in pins:
                degree[c] += 1
    wall = max(degree.values()) + 1
    t = time.perf_counter()
    for _ in range(5):
        bqm = build_qubo(cells, nets, beta, wall, strength)
        sampleset = SimulatedAnnealingSampler().sample(bqm, num_reads=reads, num_sweeps=sweeps, seed=seed)
        best = None
        legal = 0
        for sample in sampleset.samples():
            part0 = {c for c in cells if sample[c] == 1}
            if lo <= len(part0) <= hi:
                legal += 1
                cut = run.cut_size(nets, part0)
                if best is None or cut < best[0]:
                    best = (cut, part0)
        if best:
            n_slack = sum(1 for v in bqm.variables if isinstance(v, tuple))
            return best[1], {'variables': len(bqm.variables), 'cells': len(cells), 'slack': n_slack,
                             'helpers': len(bqm.variables) - len(cells) - n_slack,
                             'couplings': len(bqm.quadratic), 'legal_reads': legal, 'reads': reads,
                             'wall': wall, 'seconds': time.perf_counter() - t}
        wall *= 2
    raise RuntimeError('no balanced sample, even with a 16x wall')


if __name__ == '__main__':
    cells, nets, _ = run.parse(sys.argv[1])
    if '--beta-sweep' in sys.argv:
        print(f'{"beta":>6} {"PART0":>6} {"cut":>5}')
        for beta in (0, 0.25, 0.5, 1, 2, 4, 8, 16):
            part0, _ = solve(cells, nets, beta)
            print(f'{beta:>6} {len(part0):>6} {run.cut_size(nets, part0):>5}')
    else:
        beta = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
        reads = int(sys.argv[3]) if len(sys.argv) > 3 else 200
        seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        part0, stats = solve(cells, nets, beta, reads, seed)
        print('# ' + ', '.join(f'{k} {v:.2f}' if isinstance(v, float) else f'{k} {v}' for k, v in stats.items()))
        run.print_result(cells, nets, part0)
