"""Test the annotated forced-edge test against the exact solver on random
annotations (credit vertices and annotated edges) of interval graphs.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (random annotated instances).

Usage: python3 annotated_rand.py N PER_GRAPH
"""

import sys, random
import networkx as nx
from annotated import exact, hf_ann, interval_graphs

n = int(sys.argv[1])
per = int(sys.argv[2])
rng = random.Random(n)
tot = bad = rej = 0
ex = []
for g6, G in interval_graphs(n):
    E = list(G.edges())
    V = list(G)
    for _ in range(per):
        C = tuple(v for v in V if rng.random() < rng.choice([0.1, 0.25, 0.4]))
        P = tuple(e for e in E if rng.random() < rng.choice([0.0, 0.1, 0.25]))
        e, h = exact(G, C, P), hf_ann(G, C, P)
        tot += 1
        if h and not e:
            bad += 1
            if len(ex) < 3:
                ex.append((g6, C, P))
        if e and not h:
            rej += 1
print(n, "random annotated:", tot, "wrong accepts:", bad, "wrong rejects:", rej, ex, flush=True)
