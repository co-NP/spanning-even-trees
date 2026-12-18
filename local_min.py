"""Enumerate all spanning even trees; S(T) = sum over edges of the sweep index of the later end.
Check whether every single-swap local minimum of S has <= 2 components in every prefix.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.3 and 8.2 (single-swap local minima of S).

Usage: python3 local_min.py N
"""

import sys, subprocess, itertools
import networkx as nx
from sweep_exh import model
from set_solver import adjmasks, connected_bichromatic, rado_ok
from interval_scan import at_free


def even_trees(G):
    nodes = list(G)
    a, n = adjmasks(G)
    for m in range(1, 1 << n):
        if not (connected_bichromatic(a, n, m) and rado_ok(a, n, m)):
            continue
        W = {nodes[i] for i in range(n) if (m >> i) & 1}
        H = nx.Graph([(u, v) for u, v in G.edges() if (u in W) != (v in W)])
        E = list(H.edges())
        for es in itertools.combinations(E, n - 1):
            p = {v: v for v in nodes}

            def find(x):
                while p[x] != x:
                    p[x] = p[p[x]]
                    x = p[x]
                return x

            ok = True
            for u, v in es:
                a_, b_ = find(u), find(v)
                if a_ == b_:
                    ok = False
                    break
                p[a_] = b_
            if not ok:
                continue
            deg = {}
            for u, v in es:
                deg[u] = deg.get(u, 0) + 1
                deg[v] = deg.get(v, 0) + 1
            if all(deg.get(w, 0) >= 2 for w in W):
                yield frozenset(frozenset(e) for e in es)


def maxcomps(Tset, order, I):
    worst = 0
    for i in range(1, len(order)):
        Vi = set(order[:i])
        F = nx.Graph()
        F.add_nodes_from(Vi)
        F.add_edges_from(tuple(e) for e in Tset if e <= Vi)
        worst = max(worst, nx.number_connected_components(F))
    return worst


if __name__ == "__main__":
    n = int(sys.argv[1])
    bad = yes = 0
    ex = []
    out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
    for g6 in out:
        G = nx.from_graph6_bytes(g6.encode())
        a, nn = adjmasks(G)
        if not at_free(a, nn):
            continue
        I = model(G)
        order = sorted(G, key=lambda v: (I[v][0], v))
        idx = {v: k for k, v in enumerate(order)}
        trees = set(even_trees(G))
        if not trees:
            continue
        yes += 1
        S = {T: sum(max(idx[u] for u in e) for e in T) for T in trees}
        for T in trees:
            better = False
            for e in T:
                for f in G.edges():
                    f = frozenset(f)
                    if f in T:
                        continue
                    T2 = (T - {e}) | {f}
                    if T2 in trees and S[T2] < S[T]:
                        better = True
                        break
                if better:
                    break
            if not better and maxcomps(T, order, I) >= 3:
                bad += 1
                ex.append((g6, sorted(tuple(sorted(e)) for e in T)))
                break
    print(
        n,
        "yes",
        yes,
        "graphs with a swap-local-minimum having >= 3 prefix components:",
        bad,
        ex[:2],
        flush=True,
    )
