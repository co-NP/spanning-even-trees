"""For every interval yes-instance with n vertices, perturb tied left endpoints
in random orders and check that the (2,2)-restricted sweep still accepts.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.3, Conjecture 4 (random orders of coinciding left endpoints).

Usage: python3 tie_test.py N TRIALS
"""

import sys, random, subprocess
import networkx as nx
from sweep_dp import solve
from sweep_exh import model
from set_solver import adjmasks, rado_feasible
from interval_scan import at_free

n = int(sys.argv[1])
trials = int(sys.argv[2])
rng = random.Random(n)
out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
yes = lost = 0
ex = []
for g6 in out:
    G = nx.from_graph6_bytes(g6.encode())
    a, nn = adjmasks(G)
    if not at_free(a, nn) or not rado_feasible(a, nn):
        continue
    I0 = model(G)
    yes += 1
    for t in range(trials):
        # random tie order: perturb left endpoints by tiny distinct amounts below the next integer
        I = {v: (I0[v][0] + rng.random() * 1e-3, I0[v][1] + 0.5) for v in G}
        if not solve(I, K=2, U=2):
            lost += 1
            ex.append((g6, I0))
            break
print(n, "yes", yes, "lost under some tie order:", lost, ex[:3], flush=True)
