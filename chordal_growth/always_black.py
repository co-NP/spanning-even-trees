"""Classify the always-black vertices of connected chordal graphs with minimum
degree at least 2 by simpliciality and degree.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 always_black.py NMAX
"""

import sys, subprocess, collections

sys.path.insert(0, "..")
import networkx as nx
from growth import masks
from wtest import colourings

stats = collections.Counter()
ex = {}
for n in range(3, int(sys.argv[1]) + 1):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    for g6 in out:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        adj, n_ = masks(G)
        Wu = 0
        for W in colourings(adj, n_):
            Wu |= W
        for v in G:
            if not Wu >> v & 1:
                nb = list(G[v])
                simp = all(G.has_edge(a, b) for i, a in enumerate(nb) for b in nb[i + 1 :])
                key = (
                    "simplicial" if simp else "NONsimplicial",
                    "deg2" if len(nb) == 2 else "deg>2",
                )
                stats[key] += 1
                ex.setdefault(key, (g6, v, sorted(G.edges())))
    print(n, dict(stats), flush=True)
for k, v in ex.items():
    print(k, v)
