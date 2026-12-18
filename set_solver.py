"""Exact solvers for Spanning Even Tree on small graphs.

rado_feasible(adj, n): decides existence by trying all white sets W and using
the Rado-type criterion (Lemma: given the coloring, a spanning even tree exists
iff G_c is connected and every S subset of W has |N_B(S)| >= |S| + comp(S)).
brute_feasible(...): enumerates spanning trees directly (validation only).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 4 (exact solver, validated on all 995 connected graphs with 2-7 vertices).

Usage: python3 set_solver.py   (runs the validation against brute force)
"""

import itertools, sys
import networkx as nx


def adjmasks(G):
    """Return (adj, n): adj[i] is the bitmask of neighbors of the i-th vertex of G."""
    idx = {v: i for i, v in enumerate(G.nodes())}
    n = len(idx)
    adj = [0] * n
    for u, v in G.edges():
        adj[idx[u]] |= 1 << idx[v]
        adj[idx[v]] |= 1 << idx[u]
    return adj, n


def connected_bichromatic(adj, n, W):
    """Is G_c connected? G_c keeps only edges between W (bitmask) and its complement."""
    # connectivity of G_c: edges between W and B only
    seen = 1
    stack = [0]
    full = (1 << n) - 1
    while stack:
        v = stack.pop()
        nb = adj[v] & (~W & full if (W >> v) & 1 else W)
        new = nb & ~seen
        seen |= new
        while new:
            b = new & -new
            stack.append(b.bit_length() - 1)
            new ^= b
    return seen == full


def rado_ok(adj, n, W):
    """Rado condition (eq:rado) for the coloring with white set W, by brute force over S."""
    full = (1 << n) - 1
    B = full & ~W
    ws = [i for i in range(n) if (W >> i) & 1]
    nbB = {w: adj[w] & B for w in ws}
    if any(bin(nbB[w]).count("1") < 2 for w in ws):
        return False
    k = len(ws)
    for m in range(1, 1 << k):
        S = [ws[i] for i in range(k) if (m >> i) & 1]
        # components of hypergraph {nbB[w]} on union
        comps = []
        for w in S:
            cur = nbB[w]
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


def rado_feasible(adj, n, want_witness=False):
    """Exact test: try every white set W that agrees with rule R1 (Lemma 2 for each)."""
    if n == 1:
        return True
    deg = [bin(a).count("1") for a in adj]
    forced_black = 0
    forced_white = 0
    for v in range(n):
        if deg[v] == 1:
            forced_black |= 1 << v
            forced_white |= adj[v]
    if forced_black & forced_white:
        return False
    free = [v for v in range(n) if not ((forced_black | forced_white) >> v) & 1]
    for m in range(1 << len(free)):
        W = forced_white
        for i, v in enumerate(free):
            if (m >> i) & 1:
                W |= 1 << v
        if W == 0:
            continue
        if not connected_bichromatic(adj, n, W):
            continue
        if rado_ok(adj, n, W):
            return W if want_witness else True
    return False


def is_even_tree(T):
    """Are all leaves of the tree T at even distance from one fixed leaf?"""
    leaves = [v for v in T if T.degree(v) == 1]
    if len(T) == 1:
        return True
    d = nx.single_source_shortest_path_length(T, leaves[0])
    return all(d[l] % 2 == 0 for l in leaves)


def brute_feasible(G):
    """Validation only: try every set of n-1 edges of G."""
    n = G.number_of_nodes()
    E = list(G.edges())
    for es in itertools.combinations(E, n - 1):
        T = nx.Graph(es)
        if T.number_of_nodes() == n and nx.is_tree(T) and is_even_tree(T):
            return True
    return False


if __name__ == "__main__":
    # validation on all connected graphs with up to 7 vertices
    import subprocess

    for n in range(2, 8):
        out = subprocess.run(
            ["geng", "-cq", str(n)], capture_output=True, text=True
        ).stdout.split()
        bad = 0
        for g6 in out:
            G = nx.from_graph6_bytes(g6.encode())
            a, nn = adjmasks(G)
            if bool(rado_feasible(a, nn)) != brute_feasible(G):
                bad += 1
        print(n, len(out), "mismatches:", bad)
