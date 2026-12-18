"""As fixed_col.py, but with lexicographically extreme valid colorings in several
vertex orders (by left or right endpoint, forward or reversed).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.2 (lexicographic colorings fail).

Usage: python3 lex_col.py N
"""

import sys
import networkx as nx
from greedy_harness import good_states, interval_yes
from sweep_exh import model
from set_solver import adjmasks, connected_bichromatic, rado_ok

n = int(sys.argv[1])
tot = 0
ok = {}
ex = {}
for g6, G in interval_yes(n):
    I = model(G)
    nodes = list(G)
    a, nn = adjmasks(G)
    order = sorted(G, key=lambda v: (I[v][0], v))
    pos = {v: k for k, v in enumerate(order)}
    valid = [m for m in range(1, 1 << nn) if connected_bichromatic(a, nn, m) and rado_ok(a, nn, m)]

    def vec(m, rev, white):
        seq = order[::-1] if rev else order
        return tuple((1 if ((m >> nodes.index(v)) & 1) == white else 0) for v in seq)

    tot += 1
    for rev in (False, True):
        for white in (1, 0):
            for byr in (False, True):
                if byr:  # order by right endpoint instead
                    seq = sorted(G, key=lambda v: (I[v][1], v))
                    seq = seq[::-1] if rev else seq
                    key = lambda m: tuple(
                        (1 if ((m >> nodes.index(v)) & 1) == white else 0) for v in seq
                    )
                else:
                    key = lambda m: vec(m, rev, white)
                m = max(valid, key=key)
                fx = {nodes[i]: ("W" if (m >> i) & 1 else "B") for i in range(nn)}
                k = (
                    "right-end order" if byr else "left order",
                    "reversed" if rev else "forward",
                    "prefer white" if white else "prefer black",
                )
                good = bool(good_states(I, fx)[2][0])
                ok[k] = ok.get(k, 0) + good
                if not good:
                    ex.setdefault(k, g6)
print(n, "yes", tot)
for k, c in sorted(ok.items(), key=lambda t: -t[1]):
    print("  ", c, k, ex.get(k))
