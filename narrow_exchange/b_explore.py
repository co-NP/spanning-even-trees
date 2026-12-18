"""Claim (B): S-minimal trees with >= 3 unsatisfied white vertices at some step.

For each such tree T: the smallest exchange |E(T) - E(U)| to a tree U with S(U) = S(T) and
D(U) < D(T), and features of the first step i with >= 3 unsatisfied white vertices.

Usage: python3 b_explore.py N [RES/MOD]      (one model per graph)

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, collections
from common import *

n = int(sys.argv[1])
st = collections.Counter()
ex = []
for g6, G in interval_graphs(n, sys.argv[2] if len(sys.argv) > 2 else None):
    I, order, idx = setup(G)
    trees = list(set(even_trees(G)))
    if not trees:
        continue
    S = {T: S_of(T, idx) for T in trees}
    s0 = min(S.values())
    smin = [T for T in trees if S[T] == s0]
    col = {T: coloring(T) for T in smin}
    D = {T: D_of(T, order, I, col[T]) for T in smin}
    st["graphs"] += 1
    for T in smin:
        u = [len(unsat(T, order, I, j, col[T])) for j in range(1, n)]
        if max(u) < 3:
            continue
        st["S-min trees with 3 unsat"] += 1
        i = 1 + next(j for j in range(n - 1) if u[j] >= 3)
        x = order[i - 1]
        U3 = unsat(T, order, I, i, col[T])
        st[
            "first step: v_i %s, v_i unsat %s, comps %d"
            % (col[T][x], x in U3, len(comps(T, order, i)))
        ] += 1
        better = [len(T - U) for U in smin if D[U] < D[T]]
        k = min(better) if better else None
        st["smallest D-exchange %s" % k] += 1
        if len(ex) < 4 and k is not None and k >= 2:
            U = min((U for U in smin if D[U] < D[T]), key=lambda U: len(T - U))
            ex.append(
                (
                    g6,
                    I,
                    sorted(tuple(sorted(e)) for e in T),
                    i,
                    "rm",
                    sorted(tuple(sorted(e)) for e in T - U),
                    "add",
                    sorted(tuple(sorted(e)) for e in U - T),
                )
            )
print(n, flush=True)
for k in sorted(st):
    print(" ", k, st[k])
for e in ex:
    print("  ", e)
