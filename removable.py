"""For each stuck graph G (interval, pendant, passes HF, no leaf deletion), find the smallest
X such that G-X is connected, passes HF, and every valid colouring of G-X extends to a valid
colouring of G.  Report the shape of X.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (smallest removable sets).

Usage: python3 removable.py N   (reads stuck_N.txt)
"""

import sys, itertools, collections
import networkx as nx
from set_solver import adjmasks, connected_bichromatic, rado_ok
from forced_edges import hf


def valid_masks(G, nodes):
    idx = {v: i for i, v in enumerate(nodes)}
    a = [0] * len(nodes)
    for u, v in G.edges():
        a[idx[u]] |= 1 << idx[v]
        a[idx[v]] |= 1 << idx[u]
    n = len(nodes)
    return a, [m for m in range(1, 1 << n) if connected_bichromatic(a, n, m) and rado_ok(a, n, m)]


def removable(G, X):
    H = G.copy()
    H.remove_nodes_from(X)
    if H.number_of_nodes() < 3 or not nx.is_connected(H) or not hf(H):
        return False
    hn = list(H)
    _, VH = valid_masks(H, hn)
    gn = hn + list(X)
    aG, _ = [None], None
    idx = {v: i for i, v in enumerate(gn)}
    a = [0] * len(gn)
    for u, v in G.edges():
        a[idx[u]] |= 1 << idx[v]
        a[idx[v]] |= 1 << idx[u]
    k = len(hn)
    for m in VH:
        if not any(
            connected_bichromatic(a, len(gn), m | (e << k)) and rado_ok(a, len(gn), m | (e << k))
            for e in range(1 << len(X))
        ):
            return False
    return True


def shape(G, X):
    L = {v for v in G if G.degree(v) == 1}
    return tuple(sorted((G.degree(x), x in L, sum(1 for y in G[x] if y in L)) for x in X))


n = int(sys.argv[1])
cnt = collections.Counter()
none = []
for g6 in open(f"stuck_{n}.txt").read().split():
    G = nx.from_graph6_bytes(g6.encode())
    best = None
    for k in (1, 2, 3):
        for X in itertools.combinations(G, k):
            if removable(G, X):
                best = X
                break
        if best:
            break
    if best:
        cnt[(len(best), shape(G, best))] += 1
    else:
        none.append(g6)
print(
    n, "stuck:", sum(cnt.values()) + len(none), "no removable X with |X|<=3:", len(none), none[:5]
)
for s, c in cnt.most_common(12):
    print("   ", c, s)
