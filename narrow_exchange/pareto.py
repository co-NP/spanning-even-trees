"""Are the Pareto-minimal component profiles narrow?

For a spanning even tree T let c(T) = (c_1, ..., c_{n-1}), c_i the number of components
of T[V_i]. Check whether every tree whose profile is Pareto-minimal (no tree has a
profile that is <= everywhere and < somewhere) has at most 2 components at every step.
Also check the trees that minimize S and those that minimize D among them.

Usage: python3 pareto.py N

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys
from common import *

n = int(sys.argv[1])
yes = bad_p = bad_s = bad_sd = 0
ex = {}
for g6, G in interval_graphs(n):
    I, order, idx = setup(G)
    trees = list(set(even_trees(G)))
    if not trees:
        continue
    yes += 1
    prof = {T: tuple(len(comps(T, order, i)) for i in range(1, n)) for T in trees}
    P = set(prof.values())
    mins = [p for p in P if not any(q != p and all(a <= b for a, b in zip(q, p)) for q in P)]
    if any(max(p) >= 3 for p in mins):
        bad_p += 1
        ex.setdefault("pareto", g6)
    S = {T: S_of(T, idx) for T in trees}
    s0 = min(S.values())
    smin = [T for T in trees if S[T] == s0]
    if any(max(prof[T]) >= 3 for T in smin):
        bad_s += 1
    D = {T: D_of(T, order, I, coloring(T)) for T in smin}
    d0 = min(D.values())
    if any(
        profile(T, order, I) != (max(prof[T]), 0) and max(profile(T, order, I)) > 2
        for T in smin
        if D[T] == d0
    ):
        bad_sd += 1
        ex.setdefault("SD", g6)
print(
    n,
    "yes",
    yes,
    "Pareto-minimal profile with 3 comps:",
    bad_p,
    "| S-min with 3 comps:",
    bad_s,
    "| (S,D)-min not (2,2):",
    bad_sd,
    ex,
    flush=True,
)
