"""Add R4: delete a connected set X (|X| = 2) that can be hung on G-X using only vertices
whose colour is forced in G-X: a proper colouring of X and a forest on X whose components
each get exactly one attachment edge to a forced vertex of the other colour, every white
vertex of X with tree degree >= 2.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (deletion rule D3).

Usage: python3 catalog2.py N
"""

import sys, itertools
import networkx as nx
from forced_edges import hf
from propagate2 import force
from catalog import applicable


def hangs(G, X, col):
    X = list(X)
    for cX in itertools.product("BW", repeat=len(X)):
        c = dict(zip(X, cX))
        ein = [
            (u, v) for u, v in itertools.combinations(X, 2) if G.has_edge(u, v) and c[u] != c[v]
        ]
        for k in range(len(ein) + 1):
            for F in itertools.combinations(ein, k):
                T = nx.Graph()
                T.add_nodes_from(X)
                T.add_edges_from(F)
                if not nx.is_forest(T):
                    continue
                deg = dict(T.degree())
                ok = True
                for comp in nx.connected_components(T):
                    best = False
                    for x in comp:
                        for y in G[x]:
                            if y in c or col.get(y) is None or col[y] == c[x]:
                                continue
                            d2 = dict(deg)
                            d2[x] += 1
                            if all(d2[z] >= 2 for z in comp if c[z] == "W"):
                                best = True
                                break
                        if best:
                            break
                    if not best:
                        ok = False
                        break
                if ok:
                    return True
    return False


def applicable2(G):
    for X in itertools.combinations(G, 2):
        if not G.has_edge(*X):
            continue
        H = G.copy()
        H.remove_nodes_from(X)
        if H.number_of_nodes() < 3 or not nx.is_connected(H):
            continue
        col = force(H)
        if col is None:
            continue
        if hangs(G, X, col) and hf(H):
            return X
    return None


n = int(sys.argv[1])
rest = []
for g6 in open(f"stuck2_{n}.txt").read().split():
    G = nx.from_graph6_bytes(g6.encode())
    if applicable2(G) is None:
        rest.append(g6)
open(f"stuck3_{n}.txt", "w").write("\n".join(rest) + "\n")
print(n, "left after R4:", len(rest))
for g6 in rest[:6]:
    G = nx.from_graph6_bytes(g6.encode())
    print("   ", g6, sorted(G.edges()))
