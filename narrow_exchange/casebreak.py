"""Breakdown of at_first.py by configuration at the first step i with 3 components.

Configuration: color of x = v_i, whether x has the largest right end among the active
vertices, the colors present among the active vertices of the two other components, and
the moves (in a fixed order) that apply at step i.

Usage: python3 casebreak.py N

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, collections
from common import *
from moves import MOVES, active

n = int(sys.argv[1])
st = collections.Counter()
ex = {}
for g6, G in interval_graphs(n):
    I, order, idx = setup(G)
    for T in set(even_trees(G)):
        i = next((i for i in range(1, n) if len(comps(T, order, i)) >= 3), None)
        if i is None:
            continue
        col = coloring(T)
        x = order[i - 1]
        A = active(order, I, i)
        others = [u for u in A if u != x]
        top = I[x][1] > max(I[u][1] for u in others)
        cs = comps(T, order, i)
        oc = "".join(sorted({col[u] for u in others}))
        sing = sum(1 for c in cs if len(c) == 1) - 1
        hits = tuple(nm for nm, mv in MOVES.items() if mv(T, G, order, I, idx, i) is not None)
        key = (col[x], "top" if top else "-", "others " + oc, "other singletons %d" % sing, hits)
        st[key] += 1
        ex.setdefault(key, (g6, i, sorted(tuple(sorted(e)) for e in T)))
for k in sorted(st):
    if k[0] == "W":
        print(k, st[k], ex[k])
