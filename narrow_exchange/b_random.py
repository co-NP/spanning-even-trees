"""Claim (B) on random interval models: for every S-minimal spanning even tree with >= 3
unsatisfied white vertices at some step, at the first such step i: are the three
unsatisfied white vertices in one component of T[V_i], and does the move DW of dmoves.py
apply with w among them?

Usage: python3 b_random.py SEED N TRIALS

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, random, collections
from common import *
from dmoves import DW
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
    S = {T: S_of(T, idx) for T in trees}
    s0 = min(S.values())
    for T in (T for T in trees if S[T] == s0):
        col = coloring(T)
        u = [len(unsat(T, order, I, j, col)) for j in range(1, n)]
        if max(u) < 3:
            continue
        st["S-min trees with 3 unsat"] += 1
        i = 1 + next(j for j in range(n - 1) if u[j] >= 3)
        U3 = unsat(T, order, I, i, col)
        cid = {v: k for k, C in enumerate(comps(T, order, i)) for v in C}
        one = len({cid[v] for v in U3}) == 1
        st[
            "  |U3|=%d, x = v_i unsat %s, one component %s" % (len(U3), order[i - 1] in U3, one)
        ] += 1
        if not DW(T, G, order, I, idx, U3):
            st["  NO DW at first step"] += 1
            print("no DW:", I, sorted(tuple(sorted(e)) for e in T), i, flush=True)
    print("model", done, dict(st), flush=True)
