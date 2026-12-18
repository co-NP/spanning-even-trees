"""Trees with 3 components at their first such step i: how can S be lowered?

For every spanning even tree T of every interval graph with n vertices (one model
per graph), take the first step i at which T[V_i] has 3 components (then v_i is a
singleton component). Record the color of v_i and the smallest number of edges
that an S-improving spanning even tree must change, and which vertices change color.

Usage: python3 explore1.py N

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, collections
from common import *

n = int(sys.argv[1])
st = collections.Counter()
ex = {}
for g6, G in interval_graphs(n):
    I, order, idx = setup(G)
    trees = list(set(even_trees(G)))
    if not trees:
        continue
    S = {T: S_of(T, idx) for T in trees}
    cols = {T: coloring(T) for T in trees}
    for T in trees:
        first = next((i for i in range(1, n) if len(comps(T, order, i)) >= 3), None)
        if first is None:
            continue
        vi = order[first - 1]
        better = [T2 for T2 in trees if S[T2] < S[T]]
        k = min(len(T - T2) for T2 in better)
        best = [T2 for T2 in better if len(T - T2) == k]
        # does some minimal improvement recolor only v_i (or nothing)?
        recol = [frozenset(v for v in G if cols[T][v] != cols[T2][v]) for T2 in best]
        only_vi = any(r <= {vi} for r in recol)
        key = ("v_i " + cols[T][vi], "k=%d" % k, "recolor<=v_i" if only_vi else "recolor other")
        st[key] += 1
        ex.setdefault(key, (g6, first, sorted(tuple(sorted(e)) for e in T)))
for k in sorted(st):
    print(k, st[k], ex[k])
