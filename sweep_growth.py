"""Measure the largest number of states of the unrestricted sweep on random
interval models of several sizes and densities.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.3 (growth of the number of states of the unrestricted sweep).

Usage: python3 sweep_growth.py
"""

import random, sys, time
import networkx as nx
from sweep_dp import solve
from interval_construct import graph_from_model

rng = random.Random(7)
for n in (8, 10, 12, 14, 16):
    for dens in (0.6, 0.35, 0.2):
        mx = 0
        om = 0
        t = time.time()
        k = 0
        while k < 40:
            I = {}
            for v in range(n):
                a = rng.uniform(0, n * dens)
                I[v] = (a, a + rng.choice([rng.uniform(0.05, 0.4), rng.uniform(0.5, 2.5)]))
            G = graph_from_model(I)
            if not nx.is_connected(G):
                continue
            k += 1
            st = []
            solve(I, st)
            mx = max([mx] + st)
            om = max(om, max(len(c) for c in nx.find_cliques(G)))
            if time.time() - t > 240:
                break
        print(n, dens, "max states", mx, "max clique", om, "graphs", k, flush=True)
