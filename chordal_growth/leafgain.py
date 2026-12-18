"""For each bad tree T (no white in S, no E, no R), the nearest even tree T2 of (G-x)+pendant(v), v white,
with more leaves: number of edges swapped, and a description of the swap.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 leafgain.py N
"""

import sys, subprocess, itertools, collections

sys.path.insert(0, "..")
import networkx as nx
from gapcheck import leaf_cliques
from gapexchange import even_trees
from extremal import good

st = collections.Counter()
shown = 0
n = int(sys.argv[1])
out = subprocess.run(
    ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
).stdout.split()
for g6 in out:
    G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
    if G.number_of_edges() == n * (n - 1) // 2:
        continue
    for v in G:
        for C, P in leaf_cliques(G):
            if v in P or len(P) != 1:
                continue
            (x,) = P
            S = set(C) - P
            H = G.subgraph(set(G) - P)
            if min(d for _, d in H.degree()) < 2 or v in S:
                continue
            Hp = nx.Graph(H)
            Hp.add_edge(v, "p")
            trees = [(T, c) for T, c in even_trees(Hp) if c[v] == "W"]
            for T, col in trees:
                if good(T, col, S):
                    continue
                L = sum(T.degree(u) == 1 for u in T)
                ET = {frozenset(e) for e in T.edges()}
                best = None
                for T2, c2 in trees:
                    if sum(T2.degree(u) == 1 for u in T2) > L:
                        d = len(ET - {frozenset(e) for e in T2.edges()})
                        if best is None or d < best[0]:
                            best = (d, T2, c2)
                d, T2, c2 = best
                st[d] += 1
                if shown < 3:
                    shown += 1
                    print(g6, "edges", sorted(G.edges()), "v", v, "x", x, "S", sorted(S))
                    print(
                        "  T W",
                        sorted([u for u in col if col[u] == "W"], key=str),
                        "drop",
                        [tuple(e) for e in ET - {frozenset(e) for e in T2.edges()}],
                        "add",
                        [tuple(e) for e in {frozenset(e) for e in T2.edges()} - ET],
                        "newW",
                        sorted([u for u in c2 if c2[u] == "W"], key=str),
                    )
print(dict(st))
