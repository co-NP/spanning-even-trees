"""(I): chordal H, min deg >= 2, X independent set: H + one pendant at each x in X is feasible?

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 credit_ind.py NMAX
"""

import sys, subprocess, itertools

sys.path.insert(0, "..")
import networkx as nx
from growth import masks
from set_solver import rado_feasible


def indep_sets(H):
    V = list(H)
    for r in range(1, len(V) + 1):
        for X in itertools.combinations(V, r):
            if all(not H.has_edge(a, b) for a, b in itertools.combinations(X, 2)):
                yield X


for n in range(3, int(sys.argv[1]) + 1):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    fails = 0
    ex = None
    tot = 0
    for g6 in out:
        H = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        for X in indep_sets(H):
            G = H.copy()
            for x in X:
                G.add_edge(x, ("p", x))
            G = nx.convert_node_labels_to_integers(G)
            a, k = masks(G)
            tot += 1
            if not rado_feasible(a, k):
                fails += 1
                ex = ex or (g6, X, sorted(H.edges()))
    print("n", n, "instances", tot, "fails", fails, ex, flush=True)
