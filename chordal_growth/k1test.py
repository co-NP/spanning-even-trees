"""Class K1: H chordal, min deg >= 2, plus one pendant p at a vertex v.
Test (W): always-black vertices pairwise nonadjacent; (A*): always-black vertex is simplicial or the pendant.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 k1test.py NMAX
"""

import sys, subprocess, collections

sys.path.insert(0, "..")
import networkx as nx
from growth import masks
from wtest import colourings

for n in range(3, int(sys.argv[1]) + 1):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    st = collections.Counter()
    ex = {}
    for g6 in out:
        H = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        for v in list(H):
            G = H.copy()
            G.add_edge(v, n)  # pendant is vertex n
            adj, k = masks(G)
            Wu = 0
            any_ = False
            for W in colourings(adj, k):
                Wu |= W
                any_ = True
            if not any_:
                st["infeasible"] += 1
                continue
            A = [u for u in G if not Wu >> u & 1]
            if any(G.has_edge(a, b) for a in A for b in A if a < b):
                st["W fails"] += 1
                ex.setdefault("W", (g6, v, A))
            for a in A:
                if a == n:
                    continue
                nb = list(G[a])
                if not all(G.has_edge(x, y) for i, x in enumerate(nb) for y in nb[i + 1 :]):
                    st["A* fails"] += 1
                    ex.setdefault("A", (g6, v, a))
                    break
    print("n", n, dict(st), ex, flush=True)
