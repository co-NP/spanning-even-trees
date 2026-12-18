"""Case (b1): x = v_i black, some white vertex active at step i, no swap (F1) at steps
i-1 and i. Which moves apply at step i, and what does the tree look like there?

Usage: as trace_steps.py.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import collections
from trace_steps import *  # noqa: F401,F403
from moves import F1

st = collections.Counter()
ex = []
for G, I, order, idx in models():
    n = len(G)
    for T in set(even_trees(G)):
        c = [None] + [len(comps(T, order, j)) for j in range(1, n)] + [1]
        if max(c[1:]) < 3:
            continue
        i = next(j for j in range(1, n) if c[j] >= 3)
        col = coloring(T)
        x = order[i - 1]
        act = [v for v in order[:i] if I[v][1] >= I[x][0]]
        if col[x] == "W" or not any(col[v] == "W" for v in act):
            continue
        st["b1"] += 1
        if F1(T, G, order, I, idx, i) or (i > 1 and F1(T, G, order, I, idx, i - 1)):
            continue
        ms = [k for k, mv in MOVES.items() if mv(T, G, order, I, idx, i)]
        H = nx.Graph([tuple(e) for e in T])
        st["no F1; moves at i: " + ",".join(ms)] += 1
        st["no F1; deg x %d" % H.degree(x)] += 1
        cs = comps(T, order, i)
        cid = {v: k for k, C in enumerate(cs) for v in C}
        A = [v for v in act]
        leaves = [
            y
            for y in A
            if col[y] == "B"
            and H.degree(y) == 1
            and H.degree(next(iter(H[y]))) == 2
            and idx[next(iter(H[y]))] > i
        ]
        kinds = sorted(
            set(
                ("x" if y == x else "singleton" if len(cs[cid[y]]) == 1 else "big") for y in leaves
            )
        )
        st["P leaves: " + ",".join(kinds)] += 1
        wq = [v for v in A if col[v] == "W"]
        st["comps with white active: %d" % len({cid[v] for v in wq})] += 1
        st["sizes " + str(sorted(len(C) for C in cs))] += 1
        if len(ex) < 4:
            ex.append((I, sorted(tuple(sorted(e)) for e in T), i, ms))
for k in sorted(st):
    print(k, st[k])
for e in ex:
    print("  ", e)
