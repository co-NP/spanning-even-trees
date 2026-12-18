"""Features of the black failures (x = v_i black, no move at steps i-1 and i).

Usage: as trace_steps.py.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import collections
from trace_steps import *  # noqa: F401,F403

st = collections.Counter()
for G, I, order, idx in models():
    n = len(G)
    for T in set(even_trees(G)):
        c = [None] + [len(comps(T, order, j)) for j in range(1, n)] + [1]
        if max(c[1:]) < 3:
            continue
        i = next(j for j in range(1, n) if c[j] >= 3)
        col = coloring(T)
        x = order[i - 1]
        if col[x] == "W":
            continue
        okm = lambda j: [k for k, mv in MOVES.items() if 1 <= j < n and mv(T, G, order, I, idx, j)]
        if okm(i) or okm(i - 1):
            continue
        H = nx.Graph([tuple(e) for e in T])
        act = [v for v in order[:i] if I[v][1] >= I[x][0]]
        cs = comps(T, order, i)
        v1 = order[i]
        st["white active at i: %s" % any(col[v] == "W" for v in act)] += 1
        st["comp sizes %s" % sorted(len(C) for C in cs)] += 1
        st["deg x %d" % H.degree(x)] += 1
        st["v_i+1 %s, nbrs in V_i: %d" % (col[v1], sum(1 for u in H[v1] if idx[u] <= i))] += 1
        st["move at i+1: " + ",".join(okm(i + 1))] += 1
for k in sorted(st):
    print(k, st[k])
