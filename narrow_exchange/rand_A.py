"""Statements (A) and (B) on random interval models with more vertices.

For random connected interval models with N vertices: do all spanning even trees that
minimize S have at most 2 components at every step (A), and are the trees that minimize
D among them (2,2)-narrow (B)?

Usage: python3 rand_A.py SEED N TRIALS

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, random, collections
from common import *
from trace_steps import rand_model

sys.path.insert(0, "..")
from interval_construct import graph_from_model

rng = random.Random(int(sys.argv[1]))
n, trials = int(sys.argv[2]), int(sys.argv[3])
st = collections.Counter()
done = 0
while done < trials:
    I = rand_model(rng, n)
    G = graph_from_model(I)
    if not nx.is_connected(G):
        continue
    order = sorted(G, key=lambda v: (I[v][0], v))
    idx = {v: k + 1 for k, v in enumerate(order)}
    trees = list(set(even_trees(G)))
    if not trees:
        continue
    done += 1
    st["trees"] += len(trees)
    S = {T: S_of(T, idx) for T in trees}
    s0 = min(S.values())
    smin = [T for T in trees if S[T] == s0]
    if any(max(len(comps(T, order, j)) for j in range(1, n)) >= 3 for T in smin):
        st["A FAILS"] += 1
        print("A fails:", I, flush=True)
    D = {T: D_of(T, order, I, coloring(T)) for T in smin}
    d0 = min(D.values())
    if any(max(profile(T, order, I)[:2]) > 2 for T in smin if D[T] == d0):
        st["B FAILS"] += 1
        print("B fails:", I, flush=True)
    print("model", done, "trees", len(trees), dict(st), flush=True)
print("models", done, dict(st), flush=True)
