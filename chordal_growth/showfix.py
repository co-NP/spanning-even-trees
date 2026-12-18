"""Print, for small bad trees, the nearest spanning even tree of the larger
graph and the edges that change.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 showfix.py
"""

import sys, subprocess, itertools

sys.path.insert(0, "..")
import networkx as nx
from gapcheck import leaf_cliques
from gapexchange import even_trees

cnt = 0
for n in (5, 6):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    for g6 in out:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        if G.number_of_edges() == n * (n - 1) // 2:
            continue
        for v in G:
            Gp = nx.Graph(G)
            Gp.add_edge(v, "p")
            full = [(T, c) for T, c in even_trees(Gp) if c[v] == "W"]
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
                for T, col in even_trees(Hp):
                    if any(col[s] == "W" for s in S):
                        continue
                    if any(
                        col[u] == "W" and T.degree(u) >= 3
                        for s1, s2 in itertools.combinations(S, 2)
                        for u in nx.shortest_path(T, s1, s2)
                    ):
                        continue
                    ET = {frozenset(e) for e in T.edges()}
                    for T2, c2 in full:
                        E2 = {frozenset(e) for e in T2.edges()}
                        if len(ET - E2) == 1:
                            rec = [u for u in col if c2[u] != col[u]]
                            print(g6, "edges", sorted(G.edges()), "v", v, "x", x, "S", sorted(S))
                            print(
                                "   T  W=",
                                sorted(u for u in col if col[u] == "W" and u != "p"),
                                "drop",
                                [tuple(e) for e in ET - E2],
                                "add",
                                [tuple(e) for e in E2 - ET],
                                "recolour",
                                rec,
                                "x colour",
                                c2[x],
                            )
                            cnt += 1
                            break
                    if cnt >= 6:
                        sys.exit()
