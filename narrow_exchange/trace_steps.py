"""Trace-back test: if no move applies at the first step i with 3 components, does one
apply at the step s where the younger of the two older components started?

Usage: python3 trace_steps.py SEED N TRIALS      (random models)
       python3 trace_steps.py all N [RES/MOD]     (one model per graph)

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, random, collections
from common import *
from moves import MOVES

sys.path.insert(0, "..")
from interval_construct import graph_from_model


def rand_model(rng, n):
    I = {}
    if rng.random() < 0.5:
        L = rng.randint(2, n)
        for v in range(n):
            a = rng.randint(0, L)
            I[v] = (a, a + rng.choice([0, 0, 1, 1, 2, 3]))
    else:
        for v in range(n):
            a = rng.uniform(0, n * 0.5)
            I[v] = (a, a + rng.choice([rng.uniform(0.05, 0.6), rng.uniform(0.6, 3)]))
    return I


def models():
    if sys.argv[1] == "all":
        n = int(sys.argv[2])
        for g6, G in interval_graphs(n, sys.argv[3] if len(sys.argv) > 3 else None):
            I, order, idx = setup(G)
            yield G, I, order, idx
    else:
        rng = random.Random(int(sys.argv[1]))
        n, trials = int(sys.argv[2]), int(sys.argv[3])
        done = 0
        while done < trials:
            I = rand_model(rng, n)
            G = graph_from_model(I)
            if not nx.is_connected(G):
                continue
            done += 1
            order = sorted(G, key=lambda v: (I[v][0], v))
            yield G, I, order, {v: k + 1 for k, v in enumerate(order)}


if __name__ == "__main__":
    st = collections.Counter()
    ex = []
    for G, I, order, idx in models():
        n = len(G)
        for T in set(even_trees(G)):
            c = [None] + [len(comps(T, order, j)) for j in range(1, n)]
            if max(c[1:]) < 3:
                continue
            i = next(j for j in range(1, n) if c[j] >= 3)
            s = max(j for j in range(1, i) if c[j] == 2 and c[j - 1] == 1)
            ok = lambda j: [k for k, mv in MOVES.items() if mv(T, G, order, I, idx, j)]
            st["trees"] += 1
            col = coloring(T)
            xc = "white" if col[order[i - 1]] == "W" or col[order[i - 1]] == 1 else "black"
            mi, mp = ok(i), ok(i - 1)
            if mi:
                st[xc + " at i"] += 1
            elif mp:
                st[xc + " at i-1 only"] += 1
            else:
                st[xc + " NEITHER"] += 1
                if len(ex) < 5:
                    some = [j for j in range(1, n) if ok(j)]
                    ex.append((I, sorted(tuple(sorted(e)) for e in T), i, s, some))
    print(dict(st), flush=True)
    for e in ex:
        print("  ", e)
