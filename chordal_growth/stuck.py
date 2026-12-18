"""Count feasible S in chordal min-degree-2 graphs where the simple moves fail:
M1: some z outside S is adjacent to a vertex that is white in some even tree of G[S];
M2: some boundary z outside S has a neighbor outside S (attach z white + black leaf).
If both fail, S is 'stuck'. Print stuck examples.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 stuck.py NMAX
"""

import sys, subprocess

sys.path.insert(0, "..")
import networkx as nx
from growth import masks, sub_adj, connected
from set_solver import connected_bichromatic, rado_ok


def white_union(adj, n):
    """union over all valid colourings (W) of W; None if infeasible"""
    full = (1 << n) - 1
    deg = [bin(a).count("1") for a in adj]
    fb = fw = 0
    for v in range(n):
        if deg[v] == 1:
            fb |= 1 << v
            fw |= adj[v]
    if fb & fw:
        return None
    free = [v for v in range(n) if not ((fb | fw) >> v) & 1]
    U = 0
    found = False
    for m in range(1 << len(free)):
        W = fw
        for i, v in enumerate(free):
            if m >> i & 1:
                W |= 1 << v
        if W == 0 or not connected_bichromatic(adj, n, W) or not rado_ok(adj, n, W):
            continue
        found = True
        U |= W
    return U if found else None


N = int(sys.argv[1])
total = stuck = 0
for n in range(4, N + 1):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    cnt = 0
    for g6 in out:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        adj, n_ = masks(G)
        full = (1 << n_) - 1
        for S in range(1, full):
            if bin(S).count("1") < 3 or not connected(adj, S):
                continue
            a, k = sub_adj(adj, S)
            Wu = white_union(a, k)
            if Wu is None:
                continue
            vs = [v for v in range(n_) if S >> v & 1]
            Wmask = sum(1 << vs[i] for i in range(k) if Wu >> i & 1)
            total += 1
            U = full & ~S
            m1 = any((adj[z] & Wmask) for z in range(n_) if U >> z & 1)
            m2 = any((adj[z] & S) and (adj[z] & U) for z in range(n_) if U >> z & 1)
            if not m1 and not m2:
                cnt += 1
                if cnt <= 3:
                    print(
                        n,
                        g6,
                        "S",
                        vs,
                        "U",
                        [v for v in range(n_) if U >> v & 1],
                        "edges",
                        sorted(G.edges()),
                        flush=True,
                    )
    stuck += cnt
    print("n", n, "stuck", cnt, flush=True)
print("total feasible S", total, "stuck", stuck)
