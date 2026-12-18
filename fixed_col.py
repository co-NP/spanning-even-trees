"""For every interval yes-instance with n vertices, test whether fixing a
canonical valid coloring (inclusion-maximal or -minimal white set, largest or
smallest white set) still leaves a (2,2)-narrow tree.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.2 (canonical colorings fail).

Usage: python3 fixed_col.py N
"""

import sys
import networkx as nx
from greedy_harness import good_states, interval_yes
from sweep_exh import model
from set_solver import adjmasks, connected_bichromatic, rado_ok

n = int(sys.argv[1])
tot = 0
c_all = c_maxl = c_maxm = c_minm = c_minl = 0
ex = None
for g6, G in interval_yes(n):
    I = model(G)
    nodes = list(G)
    a, nn = adjmasks(G)
    valid = [m for m in range(1, 1 << nn) if connected_bichromatic(a, nn, m) and rado_ok(a, nn, m)]
    narrow = {}
    for m in valid:
        fx = {nodes[i]: ("W" if (m >> i) & 1 else "B") for i in range(nn)}
        narrow[m] = bool(good_states(I, fx)[2][0])
    tot += 1
    maxl = [m for m in valid if not any(m2 != m and m2 & m == m for m2 in valid)]
    minl = [m for m in valid if not any(m2 != m and m2 & m == m2 for m2 in valid)]
    big = max(bin(m).count("1") for m in valid)
    small = min(bin(m).count("1") for m in valid)
    c_all += all(narrow.values())
    c_maxl += all(narrow[m] for m in maxl)
    c_minl += all(narrow[m] for m in minl)
    c_maxm += any(narrow[m] for m in valid if bin(m).count("1") == big)
    c_minm += any(narrow[m] for m in valid if bin(m).count("1") == small)
    if not all(narrow[m] for m in maxl) and ex is None:
        ex = g6
print(
    n,
    "yes",
    tot,
    "| every valid colouring narrow:",
    c_all,
    "| all incl-maximal W narrow:",
    c_maxl,
    "| all incl-minimal W narrow:",
    c_minl,
    "| some max-|W| narrow:",
    c_maxm,
    "| some min-|W| narrow:",
    c_minm,
    "| ex",
    ex,
)
