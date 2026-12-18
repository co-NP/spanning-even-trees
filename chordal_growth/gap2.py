"""Count the chordal graphs with minimum degree at least 2 in which no leaf
clique keeps minimum degree 2 after deleting P, split by 2-connectivity
(Lemma 23: such graphs have a cut vertex).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 gap2.py NMAX
"""

import sys, subprocess, collections

sys.path.insert(0, "..")
import networkx as nx
from gapcheck import leaf_cliques

st = collections.Counter()
for n in range(4, int(sys.argv[1]) + 1):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    for g6 in out:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        if G.number_of_edges() == n * (n - 1) // 2:
            continue
        ok = any(
            min(d for _, d in G.subgraph(set(G) - P).degree()) >= 2 for C, P in leaf_cliques(G)
        )
        if not ok:
            st["2-connected" if nx.is_biconnected(G) else "has cut vertex"] += 1
    print(n, dict(st), flush=True)
