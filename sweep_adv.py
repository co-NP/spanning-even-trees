"""Compare the (2,2)-restricted sweep with FE on random models built from a few
long intervals and tight groups of short ones.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.3, Conjecture 4 (models with a few long intervals and groups of short ones).

Usage: python3 sweep_adv.py SEED TRIALS
"""

import random, sys
import networkx as nx
from sweep_dp import solve
from interval_construct import graph_from_model
from forced_edges import hf
from set_solver import adjmasks, rado_feasible

rng = random.Random(int(sys.argv[1]))
T = int(sys.argv[2])
tot = dis = 0
while tot < T:
    n = rng.randint(9, 15)
    L = rng.randint(1, 4)
    I = {}
    span = rng.uniform(4, 10)
    for v in range(L):  # long intervals
        a = rng.uniform(0, span * 0.4)
        I[v] = (a, a + rng.uniform(span * 0.4, span))
    for v in range(L, n):  # short intervals, sometimes in tight groups
        if rng.random() < 0.5 and v > L:
            b = I[v - 1][0] + rng.uniform(-0.1, 0.1)
        else:
            b = rng.uniform(0, span)
        I[v] = (b, b + rng.uniform(0.01, 0.6))
    G = graph_from_model(I)
    if not nx.is_connected(G):
        continue
    tot += 1
    d = solve(I, K=2, U=2)
    h = hf(G)
    if d != h:
        a, nn = adjmasks(nx.convert_node_labels_to_integers(G))
        e = bool(rado_feasible(a, nn))
        dis += 1
        print("DISAGREE dp", d, "hf", h, "exact", e, I, flush=True)
print("graphs", tot, "disagreements", dis, flush=True)
