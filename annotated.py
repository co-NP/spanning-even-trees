"""Annotated instances (G, C, P).  C: credit vertices (white, tree degree >= 1 suffices).
P: set of edges {a,b}: not both black; a white member needs tree degree >= 1 only.
Every other white vertex needs tree degree >= 2; black vertices need a white tree neighbour.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (annotated instances).

Usage: python3 annotated.py N MAXP
"""

import itertools, sys, random, subprocess
import networkx as nx
from set_solver import connected_bichromatic


def masks(G):
    nodes = list(G)
    idx = {v: i for i, v in enumerate(nodes)}
    a = [0] * len(nodes)
    for u, v in G.edges():
        a[idx[u]] |= 1 << idx[v]
        a[idx[v]] |= 1 << idx[u]
    return nodes, idx, a


def rado_sub(a, n, W, W2):
    """forest with two edges at every w in W2 exists (edges to black vertices)."""
    B = ((1 << n) - 1) & ~W
    nb = {w: a[w] & B for w in W2}
    if any(bin(nb[w]).count("1") < 2 for w in W2):
        return False
    k = len(W2)
    for m in range(1, 1 << k):
        comps = []
        S = [W2[i] for i in range(k) if (m >> i) & 1]
        for w in S:
            cur = nb[w]
            rest = []
            for c in comps:
                if c & cur:
                    cur |= c
                else:
                    rest.append(c)
            rest.append(cur)
            comps = rest
        NS = 0
        for c in comps:
            NS |= c
        if bin(NS).count("1") - len(comps) < len(S):
            return False
    return True


def exact(G, C, P):
    nodes, idx, a = masks(G)
    n = len(nodes)
    if n == 1:
        return False
    Cm = sum(1 << idx[c] for c in C)
    Pm = [(idx[x], idx[y]) for x, y in P]
    pairmem = 0
    for x, y in Pm:
        pairmem |= (1 << x) | (1 << y)
    for W in range(1 << n):
        if W & Cm != Cm:
            continue
        if any(not ((W >> x) & 1 or (W >> y) & 1) for x, y in Pm):
            continue
        if W == 0 or W == (1 << n) - 1:
            continue
        if not connected_bichromatic(a, n, W):
            continue
        W2 = [i for i in range(n) if (W >> i) & 1 and not ((Cm | pairmem) >> i) & 1]
        if rado_sub(a, n, W, W2):
            return True
    return False


def need(v, C, pm):
    return 1 if (v in C or v in pm) else 2


def force_ann(G, C, P):
    pm = {x for e in P for x in e}
    col = {}

    def setc(v, c):
        if v in col:
            return col[v] == c
        col[v] = c
        return True

    for c in C:
        if not setc(c, "W"):
            return None
    bridges = list(nx.bridges(G))
    while True:
        before = dict(col)
        for v in G:
            nonw = [u for u in G[v] if col.get(u) != "W"]
            nonb = [u for u in G[v] if col.get(u) != "B"]
            c = col.get(v)
            k = need(v, C, pm)
            if c is None:
                if not nonb and not setc(v, "W"):
                    return None
                if len(nonw) < k and not setc(v, "B"):
                    return None
                continue
            if c == "W":
                if len(nonw) < k:
                    return None
                if len(nonw) == k:
                    for u in nonw:
                        if not setc(u, "B"):
                            return None
            else:
                if not nonb:
                    return None
                if len(nonb) == 1 and not setc(nonb[0], "W"):
                    return None
        for x, y in P:
            if col.get(x) == "B" and not setc(y, "W"):
                return None
            if col.get(y) == "B" and not setc(x, "W"):
                return None
        for u, v in bridges:
            if u in col and not setc(v, "W" if col[u] == "B" else "B"):
                return None
            if v in col and not setc(u, "W" if col[v] == "B" else "B"):
                return None
        if col == before:
            return col


def hf_ann(G, C, P):
    col = force_ann(G, C, P)
    if col is None:
        return False
    pm = {x for e in P for x in e}
    F = set(frozenset(e) for e in nx.bridges(G))
    for v, c in col.items():
        if c == "W":
            cand = [u for u in G[v] if col.get(u) != "W"]
            if len(cand) == need(v, C, pm):
                F |= {frozenset((v, u)) for u in cand}
        else:
            cand = [u for u in G[v] if col.get(u) != "B"]
            if len(cand) == 1:
                F.add(frozenset((v, cand[0])))
    T = nx.Graph([tuple(e) for e in F])
    if not (T.number_of_edges() == 0 or nx.is_forest(T)):
        return False
    H = nx.Graph()
    H.add_nodes_from(G)
    H.add_edges_from(
        (u, v) for u, v in G.edges() if not (u in col and v in col and col[u] == col[v])
    )
    return nx.is_connected(H)


def interval_graphs(n):
    from interval_scan import at_free
    from set_solver import adjmasks

    out = subprocess.run(
        ["geng", "-cq", str(n), "-T"], capture_output=True, text=True
    ).stdout.split()
    for g6 in out:
        G = nx.from_graph6_bytes(g6.encode())
        a, nn = adjmasks(G)
        if at_free(a, nn):
            yield g6, G


if __name__ == "__main__":
    n = int(sys.argv[1])
    maxP = int(sys.argv[2])
    tot = err_acc = err_rej = 0
    ex = []
    for g6, G in interval_graphs(n):
        E = list(G.edges())
        for kc in range(0, n + 1):
            for C in itertools.combinations(G, kc):
                for kp in range(0, maxP + 1):
                    for P in itertools.combinations(E, kp):
                        e, h = exact(G, C, P), hf_ann(G, C, P)
                        tot += 1
                        if h and not e:
                            err_acc += 1
                            if len(ex) < 4:
                                ex.append((g6, sorted(G.edges()), C, P))
                        if e and not h:
                            err_rej += 1
    print(
        n,
        "annotated instances:",
        tot,
        "HF accepts wrongly:",
        err_acc,
        "HF rejects wrongly:",
        err_rej,
        ex,
    )
