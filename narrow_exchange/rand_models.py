"""The moves on random interval models (many models per graph, ties included).

For random connected interval models with n vertices, every spanning even tree with
>= 3 components at some step is checked: does a move apply at some step (ANY), at the
first step with >= 3 components (FIRST), at the last such step (LAST)?
Also checks that the S-minimal trees have <= 2 components and that the trees minimizing
D among them are (2,2)-narrow.

Usage: python3 rand_models.py SEED N TRIALS

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, random, collections
from common import *
from moves import MOVES

sys.path.insert(0, "..")
from interval_construct import graph_from_model

rng = random.Random(int(sys.argv[1]))
n, trials = int(sys.argv[2]), int(sys.argv[3])
st = collections.Counter()
ex = {}
done = 0
while done < trials:
    if rng.random() < 0.5:  # integer endpoints: many ties
        L = rng.randint(2, n)
        I = {}
        for v in range(n):
            a = rng.randint(0, L)
            I[v] = (a, a + rng.choice([0, 0, 1, 1, 2, 3]))
    else:
        I = {}
        for v in range(n):
            a = rng.uniform(0, n * 0.5)
            I[v] = (a, a + rng.choice([rng.uniform(0.05, 0.6), rng.uniform(0.6, 3)]))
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
    smin = [T for T in trees if S[T] == s0]
    if any(max(len(comps(T, order, j)) for j in range(1, n)) >= 3 for T in smin):
        st["S-min with 3 comps"] += 1
        ex.setdefault("S-min", I)
    D = {T: D_of(T, order, I, coloring(T)) for T in smin}
    if any(
        profile(T, order, I)[0] > 2 or profile(T, order, I)[1] > 2
        for T in smin
        if D[T] == min(D.values())
    ):
        st["(S,D)-min not (2,2)"] += 1
        ex.setdefault("SD", I)
    for T in trees:
        c = [len(comps(T, order, j)) for j in range(1, n)]
        if max(c) < 3:
            continue
        st["trees with 3 comps"] += 1
        big = [j + 1 for j in range(n - 1) if c[j] >= 3]
        ok = {j: any(mv(T, G, order, I, idx, j) for mv in MOVES.values()) for j in range(1, n)}
        if not any(ok.values()):
            st["no move ANY"] += 1
            ex.setdefault("ANY", (I, sorted(tuple(sorted(e)) for e in T)))
        if not ok[big[0]]:
            st["no move FIRST"] += 1
            ex.setdefault("FIRST", (I, sorted(tuple(sorted(e)) for e in T)))
        if not ok[big[-1]]:
            st["no move LAST"] += 1
            ex.setdefault("LAST", (I, sorted(tuple(sorted(e)) for e in T)))
print("models", done, dict(st), flush=True)
for k, v in ex.items():
    print("  ", k, v)
