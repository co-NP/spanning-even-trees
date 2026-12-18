"""On random interval models, count the yes-instances that are lost when the
sweep is restricted to at most K components and U unsatisfied white vertices.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.3, Conjecture 4 (random test of the caps).

Usage: python3 sweep_caps.py SEED NMAX TRIALS
"""

import random, sys
import networkx as nx
from sweep_dp import solve, rand_model
from interval_construct import graph_from_model

rng = random.Random(int(sys.argv[1]))
nmax = int(sys.argv[2])
T = int(sys.argv[3])
caps = [(1, None), (2, None), (3, None), (None, 1), (None, 2), (None, 3), (2, 2), (3, 3)]
fail = {c: 0 for c in caps}
yes = 0
worst = {}
while yes < T:
    n = rng.randint(4, nmax)
    I = rand_model(rng, n)
    G = graph_from_model(I)
    if not nx.is_connected(G) or not solve(I):
        continue
    yes += 1
    for c in caps:
        if not solve(I, K=c[0], U=c[1]):
            fail[c] += 1
            worst.setdefault(c, I)
print("yes-instances", yes)
[print("  cap (K,U) =", c, "lost:", fail[c]) for c in caps]
