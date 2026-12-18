"""Print the connected sets S (n = 7, 8) whose spanning even tree cannot be
grown by one vertex.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 show2.py
"""

import sys, subprocess

sys.path.insert(0, "..")
import networkx as nx
from growth import masks, sub_adj, connected
from set_solver import rado_feasible

for n in (7, 8):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    for g6 in out:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        adj, n_ = masks(G)
        full = (1 << n_) - 1

        def f(S):
            a, k = sub_adj(adj, S)
            return rado_feasible(a, k)

        for S in range(1, full):
            if bin(S).count("1") < 3 or not connected(adj, S) or not f(S):
                continue
            ok1 = any(
                connected(adj, S | 1 << v) and f(S | 1 << v) for v in range(n_) if not S >> v & 1
            )
            if not ok1:
                Sv = [v for v in range(n_) if S >> v & 1]
                U = [v for v in range(n_) if not S >> v & 1]
                print(g6, "edges", sorted(G.edges()), "S", Sv, "U", U, "deg", dict(G.degree()))
