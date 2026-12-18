"""Irreducible annotated interval instances that pass HF_ann.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (annotated instances).

Usage: python3 ann_reduce.py N MAXP
"""

import sys, itertools, collections
import networkx as nx
from annotated import exact, hf_ann, force_ann, interval_graphs


def reductions(G, C, P):
    pm = {x for e in P for x in e}
    free = [v for v in G if v not in C and v not in pm]
    out = []

    def ok(H, C2, P2):
        return H.number_of_nodes() >= 3 and nx.is_connected(H) and hf_ann(H, C2, P2)

    for l in free:  # A
        if G.degree(l) == 1:
            s = next(iter(G[l]))
            H = G.copy()
            H.remove_node(l)
            C2 = tuple(set(C) | {s})
            if ok(H, C2, P):
                out.append(("A", l))
    for x, y in itertools.combinations(free, 2):  # T
        if not G.has_edge(x, y) and set(G[x]) == set(G[y]) and len(G[x]) == 2:
            a, b = G[x]
            if G.has_edge(a, b):
                H = G.copy()
                H.remove_nodes_from([x, y])
                if ok(H, C, tuple(set(P) | {(a, b)})):
                    out.append(("T", x, y))
    for x in free:  # D1, D2
        H = G.copy()
        H.remove_node(x)
        if H.number_of_nodes() < 3 or not nx.is_connected(H):
            continue
        col = force_ann(H, C, P)
        if col is None:
            continue
        r = None
        if any(col.get(u) == "W" for u in G[x]):
            r = "D1"
        elif any(set(G[u]) | {u} <= set(G[x]) | {x} for u in G[x]):
            r = "D2"
        if r and hf_ann(H, C, P):
            out.append((r, x))
    return out


if __name__ == "__main__":
    n = int(sys.argv[1])
    maxP = int(sys.argv[2])
    tot = irr = 0
    kinds = collections.Counter()
    ex = []
    for g6, G in interval_graphs(n):
        E = list(G.edges())
        for kc in range(n + 1):
            for C in itertools.combinations(G, kc):
                for kp in range(maxP + 1):
                    for P in itertools.combinations(E, kp):
                        if not hf_ann(G, C, P):
                            continue
                        tot += 1
                        if not reductions(G, C, P):
                            irr += 1
                            kinds[(min(d for _, d in G.degree()), len(C), len(P))] += 1
                            if len(ex) < 8:
                                ex.append((g6, sorted(G.edges()), C, P))
    print(n, "annotated instances passing HF:", tot, "irreducible:", irr)
    print("   (min degree, |C|, |P|) counts:", sorted(kinds.items())[:20])
    for e in ex:
        print("   ", e)
