"""Exhaustive scan of connected chordal graphs with 3..N vertices. Every
no-instance is classified as a tree, a block graph, a split graph or other,
and no-instances without pendant vertices are listed.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 4, Table 1 (no-instances of connected chordal graphs).

Usage: python3 chordal_scan.py N
"""

import subprocess, sys, collections
import networkx as nx
from set_solver import adjmasks, rado_feasible


def is_block_graph(G):
    return all(
        len(b) <= 2 or all(G.has_edge(u, v) for u in b for v in b if u < v)
        for b in map(sorted, nx.biconnected_components(G))
    )


def is_split(G):
    # degree-sequence test of Hammer and Simeone
    d = sorted((x for _, x in G.degree()), reverse=True)
    m = max([i for i in range(len(d)) if d[i] >= i] + [0]) + 1
    return sum(d[:m]) == m * (m - 1) + sum(d[m:])


N = int(sys.argv[1])
for n in range(3, N + 1):
    out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
    stats = collections.Counter()
    nopend_no = []
    for g6 in out:
        G = nx.from_graph6_bytes(g6.encode())
        a, nn = adjmasks(G)
        ok = rado_feasible(a, nn)
        if ok:
            continue
        stats["no"] += 1
        pend = sum(1 for _, x in G.degree() if x == 1)
        if nx.is_tree(G):
            stats["no_tree"] += 1
        elif is_block_graph(G):
            stats["no_block"] += 1
        elif is_split(G):
            stats["no_split"] += 1
        else:
            stats["no_other"] += 1
        if pend == 0:
            nopend_no.append(g6)
    print(
        n,
        "chordal:",
        len(out),
        dict(stats),
        "no-instances without pendant:",
        len(nopend_no),
        nopend_no[:5],
        flush=True,
    )
