# Experiments

Everything here is outside the graded `run.py`. It may use external packages (cited below).
The scripts import `run.py` and call its functions directly, so every FM number is from the
submitted partitioner. Results (plots, CSV) go to `experiments/results/`, which is not committed.

## Setup (once)

```
python3 -m venv experiments/.venv
experiments/.venv/bin/pip install mtkahypar matplotlib dimod dwave-samplers
```

`gen.py` and `kl_clique.py` need only the standard library and also run with plain `python3`.

## Scripts

| Script | What it does | Run |
|---|---|---|
| `gen.py` | Netlist generator with a hidden good split (prints its cut as a comment) | `python3 experiments/gen.py 1000 6 1 > g1000.txt` |
| `kl_clique.py` | Alternative 1: Kernighan–Lin on the clique-expanded graph | `python3 experiments/kl_clique.py tests/fm/visible/part40.txt` |
| `kahypar_run.py` | Alternative 2: Mt-KaHyPar (multilevel), same balance rule and cut | `experiments/.venv/bin/python experiments/kahypar_run.py tests/fm/visible/part40.txt` |
| `quantum_anneal.py` | Alternative 3: QUBO model (quantum-annealer format) with the exact hyperedge cut, a balance wall and a 50/50 tie-breaker, solved by a local simulated annealer (no quantum hardware) | `PYTHONHASHSEED=0 experiments/.venv/bin/python experiments/quantum_anneal.py tests/fm/visible/part40.txt` (add `--beta-sweep` to see the knob) |
| `reports.py N` | Report items 1–5 for the slides (1–4 on `part40.txt`) | `experiments/.venv/bin/python experiments/reports.py 1` (… `5`) |
| `compare.py` | FM vs. KL vs. Mt-KaHyPar: cut and time against size, table + plot | `experiments/.venv/bin/python experiments/compare.py` (add `--big` for 10k/100k/1M cells, about 2 min) |

## How the alternatives work

**KL on the clique graph** (`kl_clique.py`). Each net becomes an edge of weight 1 between every
pair of its cells. KL starts from an exact half/half split and swaps *pairs* of cells, one from
each side, picking the pair with the largest drop in graph cut, `D[a] + D[b] - 2·w(a,b)`, where
`D[v]` is (edges to the other side) − (edges to its own side). Swapped cells are locked; after all
cells are locked the best prefix of swaps is kept, like FM. Passes repeat until one does not help.
The final partition is scored with the hypergraph cut (cut nets), like FM.

**Mt-KaHyPar** (`kahypar_run.py`). A multilevel hypergraph partitioner: it repeatedly merges
strongly connected cells to make a much smaller hypergraph (coarsening), partitions that small
one, then undoes the merges level by level, improving the partition at each level with local
moves (label propagation, FM) and flow-based refinement. Here it runs with 1 thread and a fixed
seed, each side capped at `ceil(0.6n)` cells, and the cut objective; the result is checked with
`run.balance_bounds` and `run.cut_size`.

**QUBO / quantum annealing** (`quantum_anneal.py`). One binary variable per cell. Energy =
exact cut (each net's degree-p cut polynomial, made quadratic with helper variables by
`dimod.make_quadratic`) + a wall that is 0 inside the balance window and at least P outside
(slack bits) + β·((|PART0|/n − 0.5)/0.1)², which is 0 at 50/50 and β at 40/60. The helper
penalty strength is a trade-off: too weak and the model is wrong, too strong and annealing
fails (see the script's docstring). Set `PYTHONHASHSEED=0` for repeatable runs, because the
helper construction depends on Python's hash order.

## References

(Check every entry against the paper itself before putting it on a slide.)

- B. W. Kernighan and S. Lin, "An efficient heuristic procedure for partitioning graphs,"
  *Bell System Technical Journal*, 49(2):291–307, 1970.
- C. M. Fiduccia and R. M. Mattheyses, "A linear-time heuristic for improving network
  partitions," *Proc. 19th Design Automation Conference (DAC)*, pp. 175–181, 1982.
- L. Gottesbüren, T. Heuer, P. Sanders and S. Schlag, "Scalable Shared-Memory Hypergraph
  Partitioning," *Proc. ALENEX*, 2021. Software: https://github.com/kahypar/mt-kahypar
- A. Lucas, "Ising formulations of many NP problems," *Frontiers in Physics*, 2:5, 2014.
- G. Karypis, R. Aggarwal, V. Kumar and S. Shekhar, "Multilevel hypergraph partitioning:
  applications in VLSI domain," *IEEE Trans. VLSI Systems*, 7(1):69–79, 1999 (hMETIS).
