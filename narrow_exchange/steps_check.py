"""Steps i-1, i, i+1: for every spanning even tree with >= 3 components at some step, with
i the first such step, does a move apply at step i-1, i or i+1?  Also checks that when
v_i is white a move applies at step i or i-1 (Theorem in the note), and records, for the
trees with no move at steps i-1 and i, whether a white vertex is active at step i.

Usage: python3 steps_check.py N [RES/MOD]      (one model per graph)

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, collections
from common import *
from moves import MOVES

n = int(sys.argv[1])
st = collections.Counter()
for g6, G in interval_graphs(n, sys.argv[2] if len(sys.argv) > 2 else None):
    I, order, idx = setup(G)
    for T in set(even_trees(G)):
        c = [None] + [len(comps(T, order, j)) for j in range(1, n)]
        if max(c[1:]) < 3:
            continue
        i = next(j for j in range(1, n) if c[j] >= 3)
        ok = lambda j: 1 <= j < n and any(mv(T, G, order, I, idx, j) for mv in MOVES.values())
        col = coloring(T)
        x = order[i - 1]
        st["trees"] += 1
        if ok(i) or ok(i - 1):
            st["move at i-1 or i"] += 1
            continue
        if col[x] == "W":
            st["WHITE x FAILS"] += 1
        act = [v for v in order[:i] if I[v][1] >= I[x][0]]
        st["no move at i-1, i; white active at i: %s" % any(col[v] == "W" for v in act)] += 1
        st["  ... move at i+1: %s" % ok(i + 1)] += 1
print(n, dict(st), flush=True)
