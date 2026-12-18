"""Black case of the trace-back test: when x = v_i (first step with 3 components) is black
and no move applies at steps i-1 and i, at which steps relative to i, and to the step t
where the number of components first drops below 3 again, does a move apply?

Usage: as trace_steps.py.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import collections
from trace_steps import *  # noqa: F401,F403  (models, MOVES, helpers)

st = collections.Counter()
ex = []
for G, I, order, idx in models():
    n = len(G)
    for T in set(even_trees(G)):
        c = [None] + [len(comps(T, order, j)) for j in range(1, n)] + [1]
        if max(c[1:]) < 3:
            continue
        i = next(j for j in range(1, n) if c[j] >= 3)
        col = coloring(T)
        if col[order[i - 1]] == "W":
            continue
        ok = lambda j: 1 <= j < n and any(mv(T, G, order, I, idx, j) for mv in MOVES.values())
        if ok(i) or ok(i - 1):
            continue
        t = next(j for j in range(i + 1, n + 1) if c[j] < 3)
        st["black bad"] += 1
        st["at t (merge)" if ok(t) else "not at t"] += 1
        st["at i+1" if ok(i + 1) else "not at i+1"] += 1
        if not ok(t) and len(ex) < 4:
            ex.append(
                (I, sorted(tuple(sorted(e)) for e in T), i, t, [j for j in range(1, n) if ok(j)])
            )
print(dict(st), flush=True)
for e in ex:
    print("  ", e)
