"""For trees with 3 components at the first such step i and no move at step i: at which
steps j do moves apply, and how many components does T have there?

Usage: python3 where.py N

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, collections
from common import *
from moves import MOVES

n = int(sys.argv[1])
st = collections.Counter()
ex = {}
for g6, G in interval_graphs(n):
    I, order, idx = setup(G)
    for T in set(even_trees(G)):
        c = [len(comps(T, order, j)) for j in range(1, n)]
        i = next((j + 1 for j in range(n - 1) if c[j] >= 3), None)
        if i is None:
            continue
        if any(mv(T, G, order, I, idx, i) for mv in MOVES.values()):
            continue
        js = [j for j in range(1, n) if any(mv(T, G, order, I, idx, j) for mv in MOVES.values())]
        key = ("moves at j-i in", tuple(j - i for j in js), "c_j", tuple(c[j - 1] for j in js))
        st[key] += 1
        ex.setdefault(key, (g6, i, sorted(tuple(sorted(e)) for e in T)))
for k in sorted(st, key=lambda k: -st[k])[:12]:
    print(st[k], k, ex[k])
