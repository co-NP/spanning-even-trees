"""Does every interval yes-instance have a spanning even tree that is a lobster
(every vertex within distance 2 of some path; equivalently, deleting the leaves twice
leaves a path or nothing)?  Exhaustive over spanning trees of G_c for valid colorings.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (spine shapes).

Usage: python3 lobster_test.py N
"""

import subprocess, sys, itertools
import networkx as nx
from set_solver import adjmasks, connected_bichromatic, rado_ok
from interval_scan import at_free


def strip(T):
    T = T.copy()
    T.remove_nodes_from([v for v in T if T.degree(v) <= 1])
    return T


def is_lobster(T):
    C = strip(strip(T))
    return C.number_of_nodes() == 0 or (nx.is_connected(C) and max(d for _, d in C.degree()) <= 2)


def even_trees(G, W):
    nodes = list(G)
    n = len(nodes)
    E = [(u, v) for u, v in G.edges() if ((u in W) != (v in W))]
    for es in itertools.combinations(E, n - 1):
        T = nx.Graph(es)
        if T.number_of_nodes() == n and nx.is_tree(T) and all(T.degree(w) >= 2 for w in W):
            yield T


n = int(sys.argv[1])
out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
yes = lob = 0
ex = None
for g6 in out:
    G = nx.from_graph6_bytes(g6.encode())
    a, nn = adjmasks(G)
    if not at_free(a, nn):
        continue
    nodes = list(G)
    found_any = found_lob = False
    for m in range(1, 1 << nn):
        if not (connected_bichromatic(a, nn, m) and rado_ok(a, nn, m)):
            continue
        W = {nodes[i] for i in range(nn) if (m >> i) & 1}
        for T in even_trees(G, W):
            found_any = True
            if is_lobster(T):
                found_lob = True
                break
        if found_lob:
            break
    if found_any:
        yes += 1
        lob += found_lob
        if not found_lob and ex is None:
            ex = (g6, sorted(G.edges()))
print(n, "interval yes-instances:", yes, "with an even lobster:", lob, ex)
