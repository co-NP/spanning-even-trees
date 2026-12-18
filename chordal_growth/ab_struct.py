"""Structure of always-black vertices: degree 2 with a twin, or degree larger
than 2 inside a crowded clique.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 ab_struct.py NMAX
"""

import sys, subprocess, collections

sys.path.insert(0, "..")
import networkx as nx
from growth import masks
from wtest import colourings

st = collections.Counter()
ex = {}
for n in range(4, int(sys.argv[1]) + 1):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    for g6 in out:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        adj, n_ = masks(G)
        Wu = 0
        for W in colourings(adj, n_):
            Wu |= W
        for y in G:
            if Wu >> y & 1:
                continue
            Ny = set(G[y])
            if len(Ny) == 2:
                twin = any(set(G[u]) == Ny for u in G if u != y)
                key = "deg2, twin" if twin else "deg2, NO twin"
            else:
                # other vertex whose neighborhood is inside N(y)?
                tw = [u for u in G if u != y and not G.has_edge(u, y) and set(G[u]) <= Ny]
                key = "deg>2, has u with N(u) in N(y)" if tw else "deg>2, none"
            st[key] += 1
            ex.setdefault(key, (g6, y, sorted(G.edges())))
    print(n, dict(st), flush=True)
for k, v in ex.items():
    print(k, v)
