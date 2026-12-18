"""Proven S-decreasing moves, implemented constructively, and the residue they leave.

Each move takes a spanning even tree T and a step i and returns a spanning even tree
with smaller S, or None. Every result is checked (spanning tree, all leaves black under
the admissible coloring, S smaller), so a wrong move would be caught.

  F1(i): x, y active at step i, in different components of T[V_i], different colors;
         an edge e on the T-path x..y with j(e) > i whose white end is x, y or has degree
         >= 3.  T - e + xy.
  W(i):  x white active at step i with all its T-edges leaving V_i (a singleton component),
         t white active in another component with r(t) >= r(x).  Recolor x black: delete
         its T-edges, add xt, and hang each cut-off subtree on t by its (black) end.

  B(i):  x black active leaf on a white u (index > i) of degree >= 3; b1, b2 black active
         in two other components; e on the T-path b1..b2 with j(e) > i whose white end w has
         degree >= 3 (>= 4 if w = u).  T - xu - e + x b1 + x b2, with x white.
  P(i):  x black active leaf on a white u of degree 2 (other neighbor u', index > i), b black
         active in another component.  T - u u' + x b, with x white and u black.
  Z(i):  x black active leaf on a white u (index > i) whose other T-neighbors are all
         adjacent to x, one of them in V_i.  Move them to x; u becomes a black leaf on x.
  PF(i): path flip, generalizes P: an edge a a' (a white, degree 2, j(a a') > i) whose side
         containing a is a bare path ending in a leaf z of T; T - a a' + z b with b black,
         j(zb) <= i, and the colors on the path swapped.
  PO(i): pull-out: t white and y black active in different components; u a white vertex
         of degree 2 on the T-path t..y with index > i, adjacent in G to a white v with
         idx(v) < idx(u).  T - pu - uq + ty + uv (p, q the path neighbors of u), with u
         recolored black: u becomes a leaf on v.
  Z2(i): center swap at a black active x that need not be a leaf: as Z, and every other
         T-neighbor u_s of x (degree >= 3) is replaced by a black active b_s on its side.

Usage: python3 moves.py N   (prints the residue: trees with >= 3 components at some step
                             to which no move applies)

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.
Note: narrow_exchange.tex (exchange moves for Conjecture 4).
"""

import sys, collections
from common import *


def tree_ok(Tset, n):
    H = nx.Graph([tuple(e) for e in Tset])
    if H.number_of_nodes() != n or not nx.is_tree(H):
        return False
    col = coloring(Tset)
    return all(col[v] == "B" for v in H if H.degree(v) == 1)


def active(order, I, i):
    lv = I[order[i - 1]][0]
    return [u for u in order[:i] if I[u][1] >= lv]


def F1(T, G, order, I, idx, i):
    H = nx.Graph([tuple(e) for e in T])
    col = coloring(T)
    cid = {v: k for k, c in enumerate(comps(T, order, i)) for v in c}
    A = active(order, I, i)
    for x in A:
        for y in A:
            if col[x] != "W" or col[y] != "B" or cid[x] == cid[y]:
                continue
            P = nx.shortest_path(H, x, y)
            for a, b in zip(P, P[1:]):
                if max(idx[a], idx[b]) <= i:
                    continue
                w = a if col[a] == "W" else b
                if w in (x, y) or H.degree(w) >= 3:
                    return (T - {frozenset((a, b))}) | {frozenset((x, y))}
    return None


def W(T, G, order, I, idx, i):
    H = nx.Graph([tuple(e) for e in T])
    col = coloring(T)
    cs = comps(T, order, i)
    cid = {v: k for k, c in enumerate(cs) for v in c}
    A = active(order, I, i)
    for x in A:
        if col[x] != "W" or len(cs[cid[x]]) != 1:
            continue
        for t in A:
            if col[t] != "W" or cid[t] == cid[x] or I[t][1] < I[x][1]:
                continue
            H2 = H.copy()
            H2.remove_node(x)
            new = {frozenset(e) for e in H2.edges()} | {frozenset((x, t))}
            for u in H[x]:
                comp = nx.node_connected_component(H2, u)
                if t not in comp:
                    new.add(frozenset((u, t)))
            return frozenset(new)
    return None


def P(T, G, order, I, idx, i):
    """x black active leaf of T on a white u of degree 2 (other neighbor u'), with a black
    active b in another component: T - uu' + xb, with x white and u black."""
    H = nx.Graph([tuple(e) for e in T])
    col = coloring(T)
    cid = {v: k for k, c in enumerate(comps(T, order, i)) for v in c}
    A = active(order, I, i)
    for x in A:
        if col[x] != "B" or H.degree(x) != 1:
            continue
        (u,) = H[x]
        if H.degree(u) != 2 or idx[u] <= i:
            continue
        (u2,) = [w for w in H[u] if w != x]
        for b in A:
            if col[b] == "B" and cid[b] != cid[x]:
                return (T - {frozenset((u, u2))}) | {frozenset((x, b))}
    return None


def Z(T, G, order, I, idx, i):
    """x black active leaf of T on a white u (index > i); every other T-neighbor of u is
    adjacent to x, and one of them is in V_i.  Swap: x white, u black leaf on x, and all
    other edges of u moved to x."""
    H = nx.Graph([tuple(e) for e in T])
    col = coloring(T)
    A = active(order, I, i)
    for x in A:
        if col[x] != "B" or H.degree(x) != 1:
            continue
        (u,) = H[x]
        if idx[u] <= i:
            continue
        others = [w for w in H[u] if w != x]
        if all(G.has_edge(x, w) for w in others) and any(idx[w] <= i for w in others):
            return (T - {frozenset((u, w)) for w in others}) | {frozenset((x, w)) for w in others}
    return None


def B(T, G, order, I, idx, i):
    """x black active leaf of T on a white u (index > i) of degree >= 3; b1, b2 black active
    in two other components; e an edge of the T-path b1..b2 with j(e) > i whose white end w
    has degree >= 3, or >= 4 if w = u.  T - xu - e + x b1 + x b2, with x white."""
    H = nx.Graph([tuple(e) for e in T])
    col = coloring(T)
    cid = {v: k for k, c in enumerate(comps(T, order, i)) for v in c}
    A = active(order, I, i)
    for x in A:
        if col[x] != "B" or H.degree(x) != 1:
            continue
        (u,) = H[x]
        if idx[u] <= i or H.degree(u) < 3:
            continue
        bl = [b for b in A if col[b] == "B" and cid[b] != cid[x]]
        for b1 in bl:
            for b2 in bl:
                if cid[b1] >= cid[b2]:
                    continue
                P = nx.shortest_path(H, b1, b2)
                for a, c in zip(P, P[1:]):
                    if max(idx[a], idx[c]) <= i:
                        continue
                    w = a if col[a] == "W" else c
                    if H.degree(w) >= 3 + (w == u):
                        return (T - {frozenset((x, u)), frozenset((a, c))}) | {
                            frozenset((x, b1)),
                            frozenset((x, b2)),
                        }
    return None


def PF(T, G, order, I, idx, i):
    """Path flip (generalizes P): an edge a a' with a white of degree 2 such that the side of
    T - a a' containing a is a path a .. z whose vertices other than z have degree 2 and z is
    a leaf of T; b black outside the path, adjacent to z, with j(zb) <= i < j(a a').
    T - a a' + z b, with the colors on the path swapped."""
    H = nx.Graph([tuple(e) for e in T])
    col = coloring(T)
    for z in H:
        if H.degree(z) != 1:
            continue
        path = [z]
        prev, cur = None, z
        while True:
            nxt = [w for w in H[cur] if w != prev]
            if len(nxt) != 1:
                break
            prev, cur = cur, nxt[0]
            if H.degree(cur) != 2:
                break
            path.append(cur)
            a = cur
            (a2,) = [w for w in H[a] if w != path[-2]]
            if col[a] != "W" or max(idx[a], idx[a2]) <= i:
                continue
            for b in G[z]:
                if b in path or col[b] != "B" or max(idx[z], idx[b]) > i:
                    continue
                return (T - {frozenset((a, a2))}) | {frozenset((z, b))}
    return None


def Z2(T, G, order, I, idx, i):
    """Generalized center swap: x black active with a white neighbor u (index > i) whose other
    T-neighbors are all adjacent to x; every other T-neighbor u_s of x has degree >= 3 and its
    side R_s of T - x contains a black active b_s.  Move u's other edges to x, replace each
    x u_s by x b_s; x becomes white and u a black leaf on x."""
    H = nx.Graph([tuple(e) for e in T])
    col = coloring(T)
    A = active(order, I, i)
    for x in A:
        if col[x] != "B":
            continue
        H2 = H.copy()
        H2.remove_node(x)
        for u in H[x]:
            if idx[u] <= i:
                continue
            moved = [w for w in H[u] if w != x]
            if not all(G.has_edge(x, w) for w in moved):
                continue
            new = (T - {frozenset((u, w)) for w in moved}) | {frozenset((x, w)) for w in moved}
            ok = True
            for us in H[x]:
                if us == u:
                    continue
                side = nx.node_connected_component(H2, us)
                bs = [b for b in A if b in side and col[b] == "B"]
                if H.degree(us) < 3 or not bs:
                    ok = False
                    break
                new = (new - {frozenset((x, us))}) | {frozenset((x, bs[0]))}
            if ok and S_of(new, idx) < S_of(T, idx):
                return new
    return None


def PO(T, G, order, I, idx, i):
    """Pull-out: t white and y black active in different components, u a white vertex of
    degree 2 on the T-path t..y with idx(u) > i, adjacent in G to a white v with
    idx(v) < idx(u).  T - pu - uq + ty + uv, with u black (a leaf on v)."""
    H = nx.Graph([tuple(e) for e in T])
    col = coloring(T)
    cid = {v: k for k, c in enumerate(comps(T, order, i)) for v in c}
    A = active(order, I, i)
    for t in A:
        for y in A:
            if col[t] != "W" or col[y] != "B" or cid[t] == cid[y]:
                continue
            P = nx.shortest_path(H, t, y)
            for k in range(1, len(P) - 1):
                u = P[k]
                if col[u] != "W" or H.degree(u) != 2 or idx[u] <= i:
                    continue
                for v in G[u]:
                    if col[v] == "W" and idx[v] < idx[u]:
                        rem = {frozenset((P[k - 1], u)), frozenset((u, P[k + 1]))}
                        return (T - rem) | {frozenset((t, y)), frozenset((u, v))}
    return None


MOVES = {"F1": F1, "W": W, "B": B, "P": P, "Z": Z, "PF": PF, "Z2": Z2, "PO": PO}


def improve(T, G, order, I, idx):
    """First applicable move as (name, step, T2), checked; None if no move applies."""
    s = S_of(T, idx)
    for i in range(1, len(order)):
        for name, mv in MOVES.items():
            T2 = mv(T, G, order, I, idx, i)
            if T2 is not None:
                assert all(G.has_edge(*tuple(e)) for e in T2), (name, i)
                assert tree_ok(T2, len(order)), (name, i)
                assert S_of(T2, idx) < s, (name, i)
                return name, i, T2
    return None


if __name__ == "__main__":
    n = int(sys.argv[1])
    part = sys.argv[2] if len(sys.argv) > 2 else None
    st = collections.Counter()
    res = []
    for g6, G in interval_graphs(n, part):
        I, order, idx = setup(G)
        for T in set(even_trees(G)):
            if max(len(comps(T, order, i)) for i in range(1, n)) < 3:
                continue
            m = improve(T, G, order, I, idx)
            st[m[0] if m else "RESIDUE"] += 1
            if m is None:
                res.append((g6, sorted(tuple(sorted(e)) for e in T)))
    print(n, dict(st), flush=True)
    for r in res[:6]:
        print("  ", r)
