"""Is always-black detected locally? For each vertex v: v in A(G) (exact) vs
'forcing with v white, then H3 check (N1 + N2) fails' (local).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 local_ab.py NMAX
"""

import sys, subprocess, collections

sys.path.insert(0, "..")
import networkx as nx
from growth import masks
from wtest import colourings
from h4 import force_with, check

st = collections.Counter()
ex = []
for n in range(4, int(sys.argv[1]) + 1):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    for g6 in out:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        adj, n_ = masks(G)
        Wu = 0
        for W in colourings(adj, n_):
            Wu |= W
        for v in G:
            exact_ab = not (Wu >> v & 1)
            local_ab = not check(G, force_with(G, {v: "W"}))
            st[(exact_ab, local_ab)] += 1
            if exact_ab != local_ab and len(ex) < 3:
                ex.append((g6, v, exact_ab, local_ab, sorted(G.edges())))
    print(
        n,
        {
            ("AB" if a else "notAB") + "/" + ("localNo" if b else "localOK"): c
            for (a, b), c in st.items()
        },
        flush=True,
    )
for e in ex:
    print(e)
