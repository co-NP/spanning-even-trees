"""Bad trees: in the |P| = {x} case, even trees T of (G-x)+pendant(v) with S all black and no
white vertex of degree >= 3 on S-paths. For each, the minimum number of T-edges that a spanning
even tree T* of G+pendant(v) (v white) must drop, and whether colours change.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 badtrees.py NMAX
"""

import sys, subprocess, itertools, collections

sys.path.insert(0, "..")
import networkx as nx
from gapcheck import leaf_cliques
from gapexchange import even_trees

st = collections.Counter()
shown = 0
for n in range(4, int(sys.argv[1]) + 1):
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
                    best = None
                    for T2, c2 in full:
                        d = len(ET - {frozenset(e) for e in T2.edges()})
                        rec = sum(c2[u] != col[u] for u in col)
                        if best is None or (d, rec) < best:
                            best = (d, rec)
                    st[best] += 1
                    if best[0] >= 2 and shown < 2:
                        shown += 1
                        print(
                            "  ",
                            g6,
                            "v",
                            v,
                            "x",
                            x,
                            "S",
                            S,
                            "T",
                            sorted(T.edges(), key=str),
                            "best",
                            best,
                            flush=True,
                        )
    print(n, "(edges dropped, recoloured):count", dict(st), flush=True)
