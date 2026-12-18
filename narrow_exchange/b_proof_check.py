"""Check of the proof for claim (B) in the note: at the first step i with three unsatisfied
white vertices a, c, x (indices increasing, x = v_i) of an S-minimal tree, if they lie in
one component of T[V_i], the recoloring move with
    w = x, t = w' = a vertex of {a, c} with r(t) >= r(x),   if one exists,
    w = c, t = x, w' = a,                                      otherwise,
gives a spanning even tree with S' <= S and D' < D.  Also counts the trees in which the
three vertices are not in one component.

Usage: python3 b_proof_check.py N [RES/MOD]      (one model per graph)

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, collections
from common import *
from moves import tree_ok


def recolor(T, G, w, t, w2):
    """The move: w black leaf on w2; every tree neighbor of w not on the side of t moves to t."""
    H = nx.Graph([tuple(e) for e in T])
    Hw = H.copy()
    Hw.remove_node(w)
    keep = next(u for u in H[w] if t in nx.node_connected_component(Hw, u))
    moved = [u for u in H[w] if u != keep]
    assert all(G.has_edge(u, t) for u in moved) and G.has_edge(w, w2)
    T2 = (T - {frozenset((w, u)) for u in H[w]}) | {frozenset((u, t)) for u in moved}
    return T2 | {frozenset((w, w2))}


n = int(sys.argv[1])
st = collections.Counter()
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
        i = 1 + next(j for j in range(n - 1) if u[j] >= 3)
        a, c, x = sorted(unsat(T, order, I, i, col), key=lambda v: idx[v])
        assert x == order[i - 1]
        cid = {v: k for k, C in enumerate(comps(T, order, i)) for v in C}
        if not cid[a] == cid[c] == cid[x]:
            st["not in one component"] += 1
            continue
        big = [v for v in (a, c) if I[v][1] >= I[x][1]]
        w, t, w2 = (x, big[0], big[0]) if big else (c, x, a)
        T2 = recolor(T, G, w, t, w2)
        c2 = coloring(T2)
        ok = (
            tree_ok(T2, n)
            and c2[w] == "B"
            and S_of(T2, idx) <= s0
            and D_of(T2, order, I, c2) < D_of(T, order, I, col)
        )
        st["one component, proof move works: %s" % ok] += 1
print(n, dict(st), flush=True)
