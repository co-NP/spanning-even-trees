"""Check whether every K-swap local minimum of S (sum over tree edges of the
later sweep index) has at most two prefix components, on all interval graphs
with n vertices.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.2 (k-swap local minima of S).

Usage: python3 local_min_k.py N K
"""

import sys, subprocess
import networkx as nx
from sweep_exh import model
from local_min import even_trees, maxcomps
from set_solver import adjmasks
from interval_scan import at_free

n = int(sys.argv[1])
K = int(sys.argv[2])
yes = bad = 0
ex = None
out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
for g6 in out:
    G = nx.from_graph6_bytes(g6.encode())
    a, nn = adjmasks(G)
    if not at_free(a, nn):
        continue
    I = model(G)
    order = sorted(G, key=lambda v: (I[v][0], v))
    idx = {v: k for k, v in enumerate(order)}
    trees = list(set(even_trees(G)))
    if not trees:
        continue
    yes += 1
    S = {T: sum(max(idx[u] for u in e) for e in T) for T in trees}
    for T in trees:
        if any(S[T2] < S[T] and len(T - T2) <= K for T2 in trees):
            continue
        if maxcomps(T, order, I) >= 3:
            bad += 1
            ex = ex or (g6, sorted(tuple(sorted(e)) for e in T))
            break
print(
    n,
    "K =",
    K,
    "yes",
    yes,
    "graphs with a K-local minimum having >= 3 prefix components:",
    bad,
    ex,
    flush=True,
)
