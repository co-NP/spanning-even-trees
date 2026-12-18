"""Growth property for chordal graphs with min degree >= 2.
For every connected S (|S|>=3, S != V) such that G[S] has a spanning even tree,
find the smallest d such that some S' > S with |S'| = |S| + d has one too.
Reports the distribution of d (None = dead end).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 growth.py NMAX
"""

import sys, subprocess, collections

sys.path.insert(0, "..")
import networkx as nx
from set_solver import rado_feasible


def masks(G):
    n = G.number_of_nodes()
    adj = [0] * n
    for u, v in G.edges():
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj, n


def sub_adj(adj, S):
    vs = [v for v in range(len(adj)) if S >> v & 1]
    idx = {v: i for i, v in enumerate(vs)}
    a = [0] * len(vs)
    for v in vs:
        m = adj[v] & S
        while m:
            b = m & -m
            u = b.bit_length() - 1
            m ^= b
            a[idx[v]] |= 1 << idx[u]
    return a, len(vs)


def connected(adj, S):
    start = S & -S
    seen = start
    fr = start
    while fr:
        nb = 0
        m = fr
        while m:
            b = m & -m
            m ^= b
            nb |= adj[b.bit_length() - 1]
        fr = nb & S & ~seen
        seen |= fr
    return seen == S


def run(n):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    dist = collections.Counter()
    dead = []
    for g6 in out:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        adj, n_ = masks(G)
        full = (1 << n_) - 1
        feas = {}
        for S in range(1, full + 1):
            if bin(S).count("1") >= 3 and connected(adj, S):
                a, k = sub_adj(adj, S)
                feas[S] = rado_feasible(a, k)
        for S, ok in feas.items():
            if not ok or S == full:
                continue
            best = None
            for T, ok2 in feas.items():
                if ok2 and T & S == S and T != S:
                    d = bin(T).count("1") - bin(S).count("1")
                    if best is None or d < best:
                        best = d
            dist[best] += 1
            if best is None:
                dead.append((g6, S))
    return dist, dead


if __name__ == "__main__":
    for n in range(4, int(sys.argv[1]) + 1):
        dist, dead = run(n)
        print(n, dict(dist), "dead examples:", dead[:3], flush=True)
