"""Which choice of step makes the moves of moves.py apply at that step?

For every tree with >= 3 components at some step, try the rules: first / last step with
>= 3 components, first / last step with the maximum number of components. Count the trees
for which no move applies at the chosen step.

Usage: python3 steprule.py N

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys
from common import *
from moves import MOVES

n = int(sys.argv[1])
fail = {"first>=3": 0, "last>=3": 0, "first max": 0, "last max": 0}
ex = {}
tot = 0
for g6, G in interval_graphs(n):
    I, order, idx = setup(G)
    for T in set(even_trees(G)):
        c = [len(comps(T, order, j)) for j in range(1, n)]
        if max(c) < 3:
            continue
        tot += 1
        big = [j + 1 for j in range(n - 1) if c[j] >= 3]
        mx = [j + 1 for j in range(n - 1) if c[j] == max(c)]
        for rule, i in (
            ("first>=3", big[0]),
            ("last>=3", big[-1]),
            ("first max", mx[0]),
            ("last max", mx[-1]),
        ):
            if not any(mv(T, G, order, I, idx, i) for mv in MOVES.values()):
                fail[rule] += 1
                ex.setdefault(rule, (g6, i, sorted(tuple(sorted(e)) for e in T)))
print(n, "trees with >= 3 components:", tot, "no move at the chosen step:", fail)
for k, v in ex.items():
    print("  ", k, v)
