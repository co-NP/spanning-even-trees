"""Completeness of the moves on random interval models with more vertices.

For random connected interval models with N vertices, every spanning even tree with >= 3
components at some step is tested: does some move apply at some step?  Every tree a move
returns is checked (edges of G, spanning even tree, smaller S).  Trees with no move are
printed, with the minimum S over all spanning even trees of the graph.

Usage: python3 rand_complete.py SEED N TRIALS

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, random, collections
from common import *
from moves import MOVES, tree_ok
from trace_steps import rand_model

sys.path.insert(0, "..")
from interval_construct import graph_from_model

rng = random.Random(int(sys.argv[1]))
n, trials = int(sys.argv[2]), int(sys.argv[3])
st = collections.Counter()
done = 0
while done < trials:
    I = rand_model(rng, n)
    G = graph_from_model(I)
    if not nx.is_connected(G):
        continue
    order = sorted(G, key=lambda v: (I[v][0], v))
    idx = {v: k + 1 for k, v in enumerate(order)}
    trees = list(set(even_trees(G)))
    if not trees:
        continue
    done += 1
    smin = min(S_of(T, idx) for T in trees)
    for T in trees:
        if max(len(comps(T, order, j)) for j in range(1, n)) < 3:
            continue
        st["trees with 3 comps"] += 1
        s = S_of(T, idx)
        found = None
        for j in range(1, n):
            for name, mv in MOVES.items():
                T2 = mv(T, G, order, I, idx, j)
                if T2 is None:
                    continue
                assert all(G.has_edge(*tuple(e)) for e in T2), name
                assert tree_ok(T2, n) and S_of(T2, idx) < s, name
                found = found or name
            if found:
                break
        st[found or "NO MOVE"] += 1
        if not found:
            print(
                "no move:",
                I,
                sorted(tuple(sorted(e)) for e in T),
                "S",
                s,
                "min S",
                smin,
                flush=True,
            )
    print("model", done, dict(st), flush=True)
print("models", done, dict(st), flush=True)
