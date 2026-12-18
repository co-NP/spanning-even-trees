"""Exhaustive H3 scan of connected chordal graphs on n vertices, part res/mod of geng.
Records EVERY graph where H3 accepts but no spanning even tree exists, with the
forced colouring and the verdict of H4.  Usage: python h3_scan_all.py n res mod

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 4, Table 1 and the table of the four FC failures with 11 vertices.

Usage: python3 h3_scan_all.py N RES MOD   (writes h3scan/N_RES_MOD.json)
"""

import subprocess, sys, json
import networkx as nx
from set_solver import adjmasks, rado_feasible
from h3 import h3
from h4 import h4
from propagate2 import force

n, res, mod = map(int, sys.argv[1:4])
p = subprocess.Popen(["geng", "-cTq", str(n), f"{res}/{mod}"], stdout=subprocess.PIPE, text=True)
cnt = 0
out = []
for line in p.stdout:
    g6 = line.strip()
    G = nx.from_graph6_bytes(g6.encode())
    cnt += 1
    if not h3(G):
        continue
    a, nn = adjmasks(G)
    if rado_feasible(a, nn):
        continue
    out.append(
        {
            "g6": g6,
            "edges": sorted(G.edges()),
            "forced": {str(k): v for k, v in sorted(force(G).items())},
            "h4": h4(G),
        }
    )
json.dump(
    {"n": n, "part": f"{res}/{mod}", "graphs": cnt, "h3_false_yes": out},
    open(f"h3scan/{n}_{res}_{mod}.json", "w"),
)
print(res, cnt, len(out), flush=True)
