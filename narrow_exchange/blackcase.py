"""First step i with 3 components and v_i black: which moves apply at step i?

Configuration: tree degree d of x = v_i, degree of its neighbor when d = 1, the colors of
the active vertices of the other components, and the moves of moves.py that apply at i.

Usage: python3 blackcase.py N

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
        if col[x] != "B":
            continue
        H = nx.Graph([tuple(e) for e in T])
        A = active(order, I, i)
        oc = "".join(sorted({col[u] for u in A if u != x}))
        d = H.degree(x)
        du = H.degree(next(iter(H[x]))) if d == 1 else None
        hits = tuple(nm for nm, mv in MOVES.items() if mv(T, G, order, I, idx, i) is not None)
        key = ("d=%d" % d, "deg u=%s" % du, "others " + oc, hits)
        st[key] += 1
        ex.setdefault(key, (g6, i, sorted(tuple(sorted(e)) for e in T)))
for k in sorted(st):
    print(k, st[k], ex[k] if not k[3] else "")
