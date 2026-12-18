"""Structure of valid colorings on interval yes-instances.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (structure of valid colorings).

Usage: python3 witness_props.py N
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks, connected_bichromatic, rado_ok
from interval_scan import at_free


def valid_colorings(a, n):
    deg = [bin(x).count("1") for x in a]
    for W in range(1, 1 << n):
        ok = True
        for v in range(n):
            if deg[v] == 1 and ((W >> v) & 1):
                ok = False
                break
        if ok and connected_bichromatic(a, n, W) and rado_ok(a, n, W):
            yield W


n = int(sys.argv[1])
out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
tot = indep_ok = 0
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
    if any(all(not ((W >> v) & 1 and (a[v] & W)) for v in range(nn)) for W in Ws):
        indep_ok += 1
    elif ex is None:
        ex = (g6, sorted(G.edges()))
print(
    n,
    "interval yes-instances:",
    tot,
    "with an independent white set:",
    indep_ok,
    "first exception:",
    ex,
)
