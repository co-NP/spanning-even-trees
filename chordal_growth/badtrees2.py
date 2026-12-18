"""Bad trees after moves E (exchange) and R (rotate a leaf of S). Classify what remains.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 badtrees2.py NMAX
"""

import sys, subprocess, itertools, collections

sys.path.insert(0, "..")
import networkx as nx
from gapcheck import leaf_cliques
from gapexchange import even_trees

st = collections.Counter()
shown = 0
for n in range(5, int(sys.argv[1]) + 1):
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
                for T, col in even_trees(Hp):
                    if any(col[s] == "W" for s in S):
                        continue
                    if any(
                        col[u] == "W" and T.degree(u) >= 3
                        for s1, s2 in itertools.combinations(S, 2)
                        for u in nx.shortest_path(T, s1, s2)
                    ):
                        continue
                    if any(T.degree(s) == 1 for s in S):
                        st["R applies"] += 1
                        continue
                    st["left"] += 1
                    if shown < 4:
                        shown += 1
                        print(
                            "  ",
                            g6,
                            "edges",
                            sorted(G.edges()),
                            "v",
                            v,
                            "x",
                            x,
                            "S",
                            sorted(S),
                            "T",
                            sorted(T.edges(), key=str),
                            "W",
                            sorted([u for u in col if col[u] == "W"], key=str),
                            flush=True,
                        )
    print(n, dict(st), flush=True)
