"""Bipartition a netlist with Mt-KaHyPar, using the course's balance rule and cut metric.

usage: experiments/.venv/bin/python experiments/kahypar_run.py FILE [SEED]
Prints the same CUT / PART0 / PART1 format as run.py.

Mt-KaHyPar is multilevel: it coarsens the hypergraph by merging strongly connected
cells, partitions the small hypergraph, then un-coarsens it level by level and
refines the partition at each level (label propagation, FM and flow-based moves).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import mtkahypar
import run

_mtk = mtkahypar.initialize(1)  # one thread, so runs are repeatable with a fixed seed


def mtk_partition(cells, nets, seed=0):
    """Return PART0 as a set of cell names."""
    mtkahypar.set_seed(seed)
    ctx = _mtk.context_from_preset(mtkahypar.PresetType.DEFAULT)
    ctx.set_partitioning_parameters(2, 0.2, mtkahypar.Objective.CUT)
    lo, hi = run.balance_bounds(cells)
    # each side holds at most ceil(0.6n), so the other side holds at least floor(0.4n)
    ctx.set_individual_target_block_weights([hi, hi])
    ctx.logging = False

    index = {c: i for i, c in enumerate(cells)}
    edges = [[index[c] for c in pins] for pins in nets.values() if len(pins) > 1]
    phg = _mtk.create_hypergraph(ctx, len(cells), len(edges), edges).partition(ctx)

    part0 = {c for c in cells if phg.block_id(index[c]) == 0}
    # check the result with run.py's own rules instead of trusting the library
    assert lo <= len(part0) <= hi, 'Mt-KaHyPar result breaks the balance rule'
    assert phg.cut() == run.cut_size(nets, part0), 'Mt-KaHyPar cut disagrees with run.cut_size'
    return part0


if __name__ == '__main__':
    cells, nets, _ = run.parse(sys.argv[1])
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    run.print_result(cells, nets, mtk_partition(cells, nets, seed))
