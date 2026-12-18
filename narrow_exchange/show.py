"""Print an interval graph, its model, a tree, and all S-improvements of that tree.

Usage: python3 show.py GRAPH6 "EDGE LIST" [MAXDIFF]

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, ast
from common import *

g6, Tl = sys.argv[1], ast.literal_eval(sys.argv[2])
maxd = int(sys.argv[3]) if len(sys.argv) > 3 else 2
G = nx.from_graph6_bytes(g6.encode())
I, order, idx = setup(G)
T = frozenset(frozenset(e) for e in Tl)
col = coloring(T)
print("order:", [(v, I[v], col[v]) for v in order])
print("G edges:", sorted(G.edges()))
print("T:", Tl, "S =", S_of(T, idx), "profile", profile(T, order, I))
for i in range(1, len(order)):
    print("  step", i, "comps", comps(T, order, i), "unsat", unsat(T, order, I, i, col))
trees = set(even_trees(G))
for T2 in sorted(trees, key=lambda t: (len(T - t), S_of(t, idx))):
    if S_of(T2, idx) < S_of(T, idx) and len(T - T2) <= maxd:
        c2 = coloring(T2)
        print(
            "  better S=%d diff=%d" % (S_of(T2, idx), len(T - T2)),
            "remove",
            sorted(tuple(sorted(e)) for e in T - T2),
            "add",
            sorted(tuple(sorted(e)) for e in T2 - T),
            "recolor",
            [v for v in G if c2[v] != col[v]],
        )
