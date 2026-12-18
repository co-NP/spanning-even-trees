"""Which parts of H3 are needed on interval graphs? Uses the saved no-instances and
re-scans yes-instances only for soundness (the tests are necessary conditions, so they
never reject a yes-instance).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.1 (which parts of FC are needed on interval graphs).

Usage: python3 interval_variants.py NMAX   (reads interval_no_*.txt)
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks
from propagate2 import force
from h2 import h2
from h3 import h3
from interval_scan import at_free


def forcing_only(G):
    return force(G) is not None


for n in range(4, int(sys.argv[1]) + 1):
    nos = open(f"interval_no_{n}.txt").read().split()
    miss = {"forcing only": 0, "forcing+connectivity (H2)": 0, "H3": 0}
    for g6 in nos:
        G = nx.from_graph6_bytes(g6.encode())
        if forcing_only(G):
            miss["forcing only"] += 1
        if h2(G):
            miss["forcing+connectivity (H2)"] += 1
        if h3(G):
            miss["H3"] += 1
    print(n, "no-instances:", len(nos), "accepted wrongly:", miss)
