"""Compare the (2,2)-restricted sweep with the forced-edge test FE on larger
random interval models; the exact solver is used only on disagreements.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.3, Conjecture 4 (random models with 12 to 30 vertices).

Usage: python3 sweep_big.py SEED NMIN NMAX TRIALS
"""

import random, sys
import networkx as nx
from sweep_dp import solve
from interval_construct import graph_from_model
from forced_edges import hf
from set_solver import adjmasks, rado_feasible

rng = random.Random(int(sys.argv[1]))
lo, hi, T = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
tot = dis = 0
yes = 0
while tot < T:
    n = rng.randint(lo, hi)
    dens = rng.choice([0.15, 0.25, 0.4, 0.6])
    I = {}
    for v in range(n):
        a = rng.uniform(0, n * dens)
        I[v] = (
            a,
            a
            + rng.choice([rng.uniform(0.02, 0.3), rng.uniform(0.02, 0.3), rng.uniform(0.4, 3.0)]),
        )
    G = graph_from_model(I)
    if not nx.is_connected(G):
        continue
    tot += 1
    d = solve(I, K=2, U=2)
    h = hf(G)
    yes += h
    if d != h:
        a, nn = adjmasks(nx.convert_node_labels_to_integers(G))
        e = bool(rado_feasible(a, nn)) if nn <= 18 else None
        dis += 1
        print("DISAGREE dp", d, "hf", h, "exact", e, I, flush=True)
print("graphs", tot, "HF yes", yes, "disagreements", dis, flush=True)
