"""Classify leaf-gaining moves for bad trees: minimal swap, and whether the new tree is 'good'
(S-leaf / white in S / exchange) and which vertex became a leaf.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 leafgain2.py N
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
                if good(T, col, S, v):
                    continue
                ET = {frozenset(e) for e in T.edges()}
                # one-edge swaps keeping colours: does some swap make an S vertex a leaf (slide)?
                slide = False
                for T2, c2 in trees:
                    E2 = {frozenset(e) for e in T2.edges()}
                    if len(ET - E2) == 1 and c2 == col and good(T2, c2, S, v):
                        slide = True
                        break
                if slide:
                    st["slide to S-leaf"] += 1
                    continue
                st["other"] += 1
                if shown < 3:
                    shown += 1
                    print(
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
                    )
print(dict(st))
