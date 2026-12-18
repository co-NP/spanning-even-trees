"""v can be a leaf of a spanning even tree of G (attached to u) iff the graph
obtained from G - v by attaching a new pendant vertex to u has a spanning even tree.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 4, discussion after Conjecture 1 (simplicial vertices as leaves).

Usage: python3 leaf_test.py N
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks, rado_feasible


def can_be_leaf(G, v):
    for u in G[v]:
        H = G.copy()
        H.remove_node(v)
        H.add_edge(u, "p")
        if nx.is_connected(H):
            a, n = adjmasks(H)
            if rado_feasible(a, n):
                return True
    return False


n = int(sys.argv[1])
out = subprocess.run(
    ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
).stdout.split()
fail_any = fail_simp = 0
ex = None
for g6 in out:
    G = nx.from_graph6_bytes(g6.encode())
    for v in G:
        simp = all(G.has_edge(x, y) for x in G[v] for y in G[v] if x != y)
        if not can_be_leaf(G, v):
            fail_any += 1
            if simp:
                fail_simp += 1
                ex = ex or (g6, v)
print(n, len(out), "vertices that cannot be leaves:", fail_any, "simplicial ones:", fail_simp, ex)
