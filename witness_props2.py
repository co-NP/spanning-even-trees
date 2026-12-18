"""For every interval yes-instance with n vertices, test whether some valid
coloring adds only white vertices that are not adjacent to other white vertices
to the forced white set.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (structure of valid colorings).

Usage: python3 witness_props2.py N [GENG_FLAGS]
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks
from interval_scan import at_free
from propagate2 import force
from witness_props import valid_colorings

n = int(sys.argv[1])
flags = sys.argv[2] if len(sys.argv) > 2 else "-cTq"
out = subprocess.run(["geng", flags, str(n)], capture_output=True, text=True).stdout.split()
tot = ok = 0
ex = None
for g6 in out:
    G = nx.from_graph6_bytes(g6.encode())
    a, nn = adjmasks(G)
    if not at_free(a, nn):
        continue
    Ws = list(valid_colorings(a, nn))
    if not Ws:
        continue
    tot += 1
    col = force(G)
    nodes = list(G.nodes())
    Wf = sum(1 << i for i, v in enumerate(nodes) if col.get(v) == "W")
    good = False
    for W in Ws:
        X = W & ~Wf
        if all(not ((X >> v) & 1 and (a[v] & W)) for v in range(nn)):
            good = True
            break
    ok += good
    if not good and ex is None:
        ex = (g6, sorted(G.edges()), "forced:", col)
print(n, "interval yes:", tot, "with extra whites isolated among whites:", ok, ex)
