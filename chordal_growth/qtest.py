"""Two-constraint strengthenings of (P): for every pair (or triple) of edges, is
there one valid coloring meeting all constraints? These fail on the diamond.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 qtest.py NMAX
"""

import sys, subprocess, itertools

sys.path.insert(0, "..")
import networkx as nx
from growth import masks
from wtest import colourings


def bic(W, e):
    return (W >> e[0] & 1) != (W >> e[1] & 1)


def wend(W, e):
    return bool((W >> e[0] & 1) or (W >> e[1] & 1))


tests = {
    "R1 e,f bichromatic": lambda W, e, f, g: bic(W, e) and bic(W, f),
    "Q  e bic, f white end": lambda W, e, f, g: bic(W, e) and wend(W, f),
    "Q2 e,f white end": lambda W, e, f, g: wend(W, e) and wend(W, f),
    "Q3 e bic, f,g white end": lambda W, e, f, g: bic(W, e) and wend(W, f) and wend(W, g),
}
for n in range(3, int(sys.argv[1]) + 1):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    fails = {k: 0 for k in tests}
    ex = {}
    for g6 in out:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        adj, n_ = masks(G)
        Ws = list(colourings(adj, n_))
        E = list(G.edges())
        for k, t in tests.items():
            three = k.startswith("Q3")
            bad = False
            for e in E:
                for f in E:
                    for g in (E if three else [None]):
                        if not any(t(W, e, f, g) for W in Ws):
                            bad = True
                            ex.setdefault(k, (g6, e, f, g))
                            break
                    if bad:
                        break
                if bad:
                    break
            fails[k] += bad
    print("n", n, fails, {k: v for k, v in ex.items()}, flush=True)
