"""For the C1-step failures of gapcheck.py, test the exchange: is there a leaf clique (v not in P={x},
G-P min deg >= 2) and an even spanning tree T of (G-x)+pendant(v) with S all black such that the T-path
between two vertices of S contains a white vertex of T-degree >= 3?  (Then x white on s1,s2 and drop an
edge at that white vertex.)

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 gapexchange.py NMAX
"""

import sys, subprocess, itertools, collections

sys.path.insert(0, "..")
import networkx as nx
from gapcheck import leaf_cliques


def even_trees(H):
    V = list(H)
    n = len(V)
    E = list(H.edges())
    idx = {v: i for i, v in enumerate(V)}
    for comb in itertools.combinations(E, n - 1):
        par = list(range(n))

        def f(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a

        ok = True
        for a, b in comb:
            ra, rb = f(idx[a]), f(idx[b])
            if ra == rb:
                ok = False
                break
            par[ra] = rb
        if not ok:
            continue
        T = nx.Graph(comb)
        col = nx.bipartite.color(T)
        leaves = [u for u in T if T.degree(u) == 1]
        c = col[leaves[0]]
        if all(col[u] == c for u in leaves):
            yield T, {u: ("B" if col[u] == c else "W") for u in T}


def main():
    global st
    st = collections.Counter()
    for n in range(4, int(sys.argv[1]) + 1):
        out = subprocess.run(
            ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
        ).stdout.split()
        for g6 in out:
            G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
            if G.number_of_edges() == n * (n - 1) // 2:
                continue
            LC = list(leaf_cliques(G))
            for v in G:
                cands = []
                easy = False
                for C, P in LC:
                    if v in P:
                        continue
                    S = set(C) - P
                    H = G.subgraph(set(G) - P)
                    if min(d for _, d in H.degree()) < 2:
                        continue
                    if len(P) >= 2 or v in S:
                        easy = True
                        break
                    cands.append((S, H))
                if easy:
                    continue
                res = "NO"
                for S, H in cands:
                    Hp = nx.Graph(H)
                    Hp.add_edge(v, "p")
                    for T, col in even_trees(Hp):
                        if any(col[s] == "W" for s in S):
                            res = "white in S"
                            break
                        for s1, s2 in itertools.combinations(S, 2):
                            path = nx.shortest_path(T, s1, s2)
                            if any(col[u] == "W" and T.degree(u) >= 3 for u in path):
                                res = "exchange"
                                break
                        if res != "NO":
                            break
                    if res != "NO":
                        break
                if not cands:
                    res = "no candidate leaf clique"
                st[res] += 1
                if res == "NO" or res == "no candidate leaf clique":
                    if st[res] <= 2:
                        print("  ", res, g6, v, sorted(G.edges()), flush=True)
        print(n, dict(st), flush=True)


if __name__ == "__main__":
    main()
