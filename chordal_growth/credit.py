"""(C1): chordal H, min deg >= 2, any vertex v: H + pendant at v has a spanning even tree.
(C2): same with pendants at two distinct vertices v, w (to see where credit statements stop).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 credit.py NMAX
"""

import sys, subprocess, collections

sys.path.insert(0, "..")
import networkx as nx
from growth import masks
from set_solver import rado_feasible

for n in range(3, int(sys.argv[1]) + 1):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    f1 = f2 = 0
    ex1 = ex2 = None
    for g6 in out:
        H = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        for v in list(H):
            G = H.copy()
            G.add_edge(v, "p")
            G = nx.convert_node_labels_to_integers(G)
            a, k = masks(G)
            if not rado_feasible(a, k):
                f1 += 1
                ex1 = ex1 or (g6, v)
        V = list(H)
        for i, v in enumerate(V):
            for w in V[i + 1 :]:
                G = H.copy()
                G.add_edge(v, "p")
                G.add_edge(w, "q")
                G = nx.convert_node_labels_to_integers(G)
                a, k = masks(G)
                if not rado_feasible(a, k):
                    f2 += 1
                    ex2 = ex2 or (g6, v, w, H.has_edge(v, w))
    print("n", n, "C1 fails", f1, ex1, "| C2 fails", f2, ex2, flush=True)
