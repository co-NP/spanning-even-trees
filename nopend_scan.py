"""Check that every connected chordal graph with n vertices and minimum degree
at least 2 has a spanning even tree; print any counterexample.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 4, Table 1 and Conjecture 1 (minimum degree at least 2).

Usage: python3 nopend_scan.py N
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks, rado_feasible

n = int(sys.argv[1])
p = subprocess.Popen(["geng", "-cTq", "-d2", str(n)], stdout=subprocess.PIPE, text=True)
cnt = bad = 0
for line in p.stdout:
    G = nx.from_graph6_bytes(line.strip().encode())
    a, nn = adjmasks(G)
    cnt += 1
    if not rado_feasible(a, nn):
        bad += 1
        print("COUNTEREXAMPLE", line.strip(), flush=True)
print(n, "chordal, min degree >= 2:", cnt, "no-instances:", bad)
