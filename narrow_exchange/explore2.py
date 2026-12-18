"""Locality of S-improvements at the first step with 3 components.

For each tree T with 3 components at its first such step i, look for an S-improving
spanning even tree T2 whose color differs from T at most at v_i and whose changed edges
all meet N_T[v_i] (v_i and its old tree neighbors). Count the trees without one, split
by the color of v_i and by whether v_i is the active vertex with the largest right end.

Usage: python3 explore2.py N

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
        lv = I[vi][0]
        act = [u for u in order[:first] if I[u][1] >= lv]
        top = max(I[u][1] for u in act if u != vi)
        H = nx.Graph([tuple(e) for e in T])
        near = {vi} | set(H[vi])
        ok = False
        for T2 in trees:
            if S[T2] >= S[T]:
                continue
            if any(cols[T][v] != cols[T2][v] for v in G if v != vi):
                continue
            if all(e & near for e in T ^ T2):
                ok = True
                break
        key = (
            "v_i " + cols[T][vi],
            "v_i top" if I[vi][1] > top else "v_i not top",
            "local" if ok else "NOT local",
        )
        st[key] += 1
        ex.setdefault(key, (g6, first, sorted(tuple(sorted(e)) for e in T)))
for k in sorted(st):
    print(k, st[k], ex[k])
