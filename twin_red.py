"""Reduction: delete one vertex of a class of >= 3 pairwise non-adjacent vertices with the
same neighbourhood (false twins).  Check (i) SET(G-x) => SET(G), (ii) HF(G) => HF(G-x)
on all connected interval graphs, and coverage of the graphs left by leaf deletion.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (false-twin deletion).

Usage: python3 twin_red.py N
"""

import subprocess, sys, collections
import networkx as nx
from set_solver import adjmasks, rado_feasible
from interval_scan import at_free
from forced_edges import hf


def ftwin_classes(G):
    cl = collections.defaultdict(list)
    for v in G:
        cl[frozenset(G[v])].append(v)
    return [c for c in cl.values() if len(c) >= 3]


def set_ok(G):
    a, n = adjmasks(nx.convert_node_labels_to_integers(G))
    return bool(rado_feasible(a, n))


n = int(sys.argv[1])
out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
bad_i = bad_ii = app = 0
for g6 in out:
    G = nx.from_graph6_bytes(g6.encode())
    a, nn = adjmasks(G)
    if not at_free(a, nn):
        continue
    for c in ftwin_classes(G):
        x = c[0]
        H = G.copy()
        H.remove_node(x)
        app += 1
        sG, sH = set_ok(G), set_ok(H)
        if sH and not sG:
            bad_i += 1
        if hf(G) and not hf(H):
            bad_ii += 1
stuck = open(f"stuck_{n}.txt").read().split()
cov = sum(1 for g in stuck if ftwin_classes(nx.from_graph6_bytes(g.encode())))
print(
    n,
    "applications:",
    app,
    "(i) fails:",
    bad_i,
    "(ii) fails:",
    bad_ii,
    "| stuck graphs:",
    len(stuck),
    "covered by twin deletion:",
    cov,
)
