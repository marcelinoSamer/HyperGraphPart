"""Kernighan-Lin (1970) on the clique expansion of the netlist.

usage: python3 experiments/kl_clique.py FILE [STARTS] [SEED]

Every net becomes a weight-1 edge between each pair of its cells, and KL bisects that
graph by swapping pairs of cells (so the two sides always differ by at most one cell).
The result is then scored the course's way: the number of nets with cells on both sides.
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import run


def clique_graph(cells, nets):
    """adj[a][b] = number of nets that contain both a and b."""
    adj = {c: {} for c in cells}
    for pins in nets.values():
        for i, a in enumerate(pins):
            for b in pins[i + 1:]:
                adj[a][b] = adj[a].get(b, 0) + 1
                adj[b][a] = adj[b].get(a, 0) + 1
    return adj


def graph_cut(adj, part0):
    """Total weight of graph edges with one end on each side."""
    return sum(w for a in part0 for b, w in adj[a].items() if b not in part0)


def kl_pass(adj, part0, part1):
    """One KL pass: swap the best pair, lock it, repeat; then keep the best prefix of swaps.
    Changes part0 and part1 in place and returns how much the graph cut went down."""
    # D[v] = (edge weight to the other side) - (edge weight to its own side)
    D = {v: sum(w if (b in part0) != (v in part0) else -w for b, w in adj[v].items()) for v in adj}
    free0, free1 = set(part0), set(part1)
    swaps, total, best_total, best_k = [], 0, 0, 0
    while free0 and free1:
        a_list = sorted(free0, key=lambda v: -D[v])
        b_list = sorted(free1, key=lambda v: -D[v])
        best = None
        for a in a_list:
            # a swap gains D[a] + D[b] - 2*w(a,b) <= D[a] + D[b], so stop once that cannot win
            if best and D[a] + D[b_list[0]] <= best[0]:
                break
            for b in b_list:
                if best and D[a] + D[b] <= best[0]:
                    break
                gain = D[a] + D[b] - 2 * adj[a].get(b, 0)
                if best is None or gain > best[0]:
                    best = (gain, a, b)
        gain, a, b = best
        free0.remove(a)
        free1.remove(b)
        # only neighbours of a and b change their D
        for v, w in adj[a].items():
            if v in free0:
                D[v] += 2 * w
            elif v in free1:
                D[v] -= 2 * w
        for v, w in adj[b].items():
            if v in free0:
                D[v] -= 2 * w
            elif v in free1:
                D[v] += 2 * w
        swaps.append((a, b))
        total += gain
        if total > best_total:
            best_total, best_k = total, len(swaps)
    for a, b in swaps[:best_k]:
        part0.remove(a)
        part0.add(b)
        part1.remove(b)
        part1.add(a)
    return best_total


def kl(cells, nets, starts=10, seed=3304):
    """Best of several random starts, each run until a pass no longer helps. Returns PART0."""
    adj = clique_graph(cells, nets)
    rng = random.Random(seed)
    best = None
    for _ in range(starts):
        order = rng.sample(cells, len(cells))
        part0, part1 = set(order[:len(cells) // 2]), set(order[len(cells) // 2:])
        while kl_pass(adj, part0, part1) > 0:
            pass
        g = graph_cut(adj, part0)
        if best is None or g < best[0]:
            best = (g, part0)
    return best[1]


if __name__ == '__main__':
    cells, nets, _ = run.parse(sys.argv[1])
    starts = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 3304
    part0 = kl(cells, nets, starts, seed)
    print('# graph cut (clique edges):', graph_cut(clique_graph(cells, nets), part0))
    run.print_result(cells, nets, part0)
