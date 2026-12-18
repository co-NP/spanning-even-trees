"""Re-test stored residue trees (from out/moves8_*.txt) against the current moves.

Usage: python3 residue_check.py FILE [FILE ...]

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, ast, collections
from common import *
from moves import improve

st = collections.Counter()
left = []
for f in sys.argv[1:]:
    for line in open(f):
        line = line.strip()
        if not line.startswith("("):
            continue
        g6, Tl = ast.literal_eval(line)
        G = nx.from_graph6_bytes(g6.encode())
        I, order, idx = setup(G)
        T = frozenset(frozenset(e) for e in Tl)
        m = improve(T, G, order, I, idx)
        st[m[0] if m else "RESIDUE"] += 1
        if m is None:
            left.append((g6, Tl))
print(dict(st))
for r in left[:5]:
    print("  ", r)
