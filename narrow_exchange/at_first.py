"""Do the moves of moves.py already apply at the first step with 3 components?

For every spanning even tree T with 3 components at some step, let i be the first such
step (so v_i is a singleton component of T[V_i]). Report which move applies at step i,
and the trees where none does.

Usage: python3 at_first.py N

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, collections
from common import *
from moves import MOVES, tree_ok

n = int(sys.argv[1])
st = collections.Counter()
res = []
for g6, G in interval_graphs(n):
    I, order, idx = setup(G)
    for T in set(even_trees(G)):
        first = next((i for i in range(1, n) if len(comps(T, order, i)) >= 3), None)
        if first is None:
            continue
        hit = None
        for name, mv in MOVES.items():
            T2 = mv(T, G, order, I, idx, first)
            if T2 is not None:
                assert tree_ok(T2, n) and S_of(T2, idx) < S_of(T, idx)
                hit = name
                break
        st[hit or "RESIDUE"] += 1
        if hit is None:
            res.append((g6, first, sorted(tuple(sorted(e)) for e in T)))
print(n, dict(st), flush=True)
for r in res[:8]:
    print("  ", r)
