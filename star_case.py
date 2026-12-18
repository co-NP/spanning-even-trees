"""Print the S-minimum spanning even trees and the spanning stars of two small
interval graphs, to compare their values of S.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.2 (example where single swaps get stuck at a star).

Usage: python3 star_case.py
"""

import networkx as nx
from sweep_exh import model
from local_min import even_trees, maxcomps

for g in ["DT{", "ECfw"]:
    G = nx.from_graph6_bytes(g.encode())
    I = model(G)
    order = sorted(G, key=lambda v: (I[v][0], v))
    idx = {v: k for k, v in enumerate(order)}
    trees = list(even_trees(G))
    S = {T: sum(max(idx[u] for u in e) for e in T) for T in trees}
    best = min(S.values())
    print(g, "edges", sorted(G.edges()), "order", order, "intervals", {v: I[v] for v in order})
    for T in trees:
        if S[T] == best:
            Tg = nx.Graph([tuple(e) for e in T])
            col = nx.bipartite.color(Tg)
            L = [v for v in Tg if Tg.degree(v) == 1]
            c0 = col[L[0]]
            print(
                "  min S =",
                best,
                sorted(tuple(sorted(e)) for e in T),
                "whites",
                sorted(v for v in Tg if col[v] != c0),
                "maxcomps",
                maxcomps(T, order, I),
            )
    star = [
        T for T in trees if max(nx.Graph([tuple(e) for e in T]).degree(v) for v in G) == len(G) - 1
    ]
    for T in star:
        print("  star S =", S[T])
