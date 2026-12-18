"""Moves for claim (B): keep S (or lower it) and lower D.

DW(w, w', t): w white.  Delete all tree edges at w and recolor w black.  Attach w as a leaf
to a white w' != w adjacent to w.  Let t be a white vertex, t != w; the side of T - w that
contains t keeps no edge, and every other side R_u (u a tree neighbor of w) is attached by
the edge u t, which must be an edge of G.  Checked: spanning even tree, S' <= S, D' < D.

Usage: python3 dmoves.py N [RES/MOD]   (S-minimal trees with >= 3 unsatisfied whites: does
DW apply, and does it apply with w among the unsatisfied whites of the first such step?)

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, collections
from common import *
from moves import tree_ok


def DW(T, G, order, I, idx, ws=None):
    """All results of DW with w in ws (default: all white vertices), as (w, w', t, T')."""
    H = nx.Graph([tuple(e) for e in T])
    col = coloring(T)
    s0 = S_of(T, idx)
    d0 = D_of(T, order, I, col)
    whites = [v for v in H if col[v] == "W"]
    out = []
    for w in ws if ws is not None else whites:
        Hw = H.copy()
        Hw.remove_node(w)
        side = {}
        for u in H[w]:
            for v in nx.node_connected_component(Hw, u):
                side[v] = u
        for t in whites:
            if t == w:
                continue
            others = [u for u in H[w] if u != side[t]]
            if not all(G.has_edge(u, t) for u in others):
                continue
            for w2 in whites:
                if w2 == w or not G.has_edge(w, w2):
                    continue
                T2 = (T - {frozenset((w, u)) for u in H[w]}) | {frozenset((u, t)) for u in others}
                T2 = T2 | {frozenset((w, w2))}
                if not tree_ok(T2, len(order)):
                    continue
                c2 = coloring(T2)
                if c2[w] != "B":
                    continue
                if S_of(T2, idx) <= s0 and D_of(T2, order, I, c2) < d0:
                    out.append((w, w2, t, T2))
    return out


if __name__ == "__main__":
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
        for T in (T for T in trees if S[T] == s0):
            col = coloring(T)
            u = [len(unsat(T, order, I, j, col)) for j in range(1, n)]
            if max(u) < 3:
                continue
            st["S-min trees with 3 unsat"] += 1
            i = 1 + next(j for j in range(n - 1) if u[j] >= 3)
            U3 = unsat(T, order, I, i, col)
            r = DW(T, G, order, I, idx, U3)
            if r:
                st["DW with w unsat at first step"] += 1
                st["  w is v_i: %s" % any(w == order[i - 1] for w, _, _, _ in r)] += 1
            elif DW(T, G, order, I, idx):
                st["DW only with other w"] += 1
            else:
                st["NO DW"] += 1
                if len(ex) < 4:
                    ex.append((g6, I, sorted(tuple(sorted(e)) for e in T), i))
    print(n, dict(st), flush=True)
    for e in ex:
        print("  ", e)
