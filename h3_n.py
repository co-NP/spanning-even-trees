"""Run FC (H3) on all graphs produced by geng with the given flags and n,
compare with the exact solver, and print the first three graphs where FC is wrong.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 4, Table 1 (FC errors).

Usage: python3 h3_n.py N GENG_FLAGS     e.g. python3 h3_n.py 11 -cTq
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks, rado_feasible
from h3 import h3

n = int(sys.argv[1])
flags = sys.argv[2]
p = subprocess.Popen(
    ["geng", flags, str(n)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True
)
cnt = 0
fp = []
for line in p.stdout:
    G = nx.from_graph6_bytes(line.strip().encode())
    a, nn = adjmasks(G)
    cnt += 1
    ex = bool(rado_feasible(a, nn))
    h = h3(G)
    assert not (ex and not h), line
    if h and not ex:
        fp.append(line.strip())
        if len(fp) <= 3:
            print("H3 wrong:", line.strip(), sorted(G.edges()), flush=True)
print(n, flags, "graphs:", cnt, "H3 says yes wrongly:", len(fp), flush=True)
