"""For connected chordal graphs with minimum degree at least 2, test whether every
vertex can be white, and whether every vertex can be black, in some spanning
even tree.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 4, discussion after Conjecture 1 (every vertex can be black).

Usage: python3 strengthen.py N
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks, connected_bichromatic, rado_ok


def feasible_with(adj, n, fw, fb):
    deg = [bin(a).count("1") for a in adj]
    for v in range(n):
        if deg[v] == 1:
            fb |= 1 << v
            fw |= adj[v]
    if fb & fw:
        return False
    free = [v for v in range(n) if not ((fb | fw) >> v) & 1]
    for m in range(1 << len(free)):
        W = fw
        for i, v in enumerate(free):
            if (m >> i) & 1:
                W |= 1 << v
        if W and connected_bichromatic(adj, n, W) and rado_ok(adj, n, W):
            return True
    return False


n = int(sys.argv[1])
out = subprocess.run(
    ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
).stdout.split()
fail_white = fail_black = fail_leaf_edge = 0
ex = {}
for g6 in out:
    G = nx.from_graph6_bytes(g6.encode())
    a, nn = adjmasks(G)
    for v in range(nn):
        if not feasible_with(a, nn, 1 << v, 0):
            fail_white += 1
            ex.setdefault("white", (g6, v))
        if not feasible_with(a, nn, 0, 1 << v):
            fail_black += 1
            ex.setdefault("black", (g6, v))
print(n, len(out), "fail(v white):", fail_white, "fail(v black):", fail_black, ex)
