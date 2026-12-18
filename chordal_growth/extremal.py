"""In the |P| = {x} case: among even trees of (G-x)+pendant(v) with v white, does an extremal choice
always avoid bad trees (S all black, no exchange, no S-leaf)? Criteria: max #white, max #leaves,
max total degree of whites in S-neighbourhood ... a criterion 'works' for an instance if EVERY tree
attaining its optimum is good (white in S, exchange, or move R).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 extremal.py NMAX [NMIN]
"""

import sys, subprocess, itertools, collections

sys.path.insert(0, "..")
import networkx as nx
from gapcheck import leaf_cliques
from gapexchange import even_trees


def good(T, col, S, v=None):
    if any(col[s] == "W" for s in S):
        return True
    if any(
        col[u] == "W" and T.degree(u) >= 3
        for s1, s2 in itertools.combinations(S, 2)
        for u in nx.shortest_path(T, s1, s2)
    ):
        return True
    # move R: a leaf s of S whose neighbour w is not v (w then has degree 2, else E applies)
    return any(T.degree(s) == 1 and next(iter(T[s])) != v for s in S)


crit = {
    "max #white": lambda T, col, S: sum(c == "W" for c in col.values()),
    "max #leaves": lambda T, col, S: sum(T.degree(u) == 1 for u in T),
    "min #white": lambda T, col, S: -sum(c == "W" for c in col.values()),
    "min sum deg of S": lambda T, col, S: -sum(T.degree(s) for s in S),
}
st = {k: collections.Counter() for k in crit}


def main():
    for n in range(int(sys.argv[2]) if len(sys.argv) > 2 else 5, int(sys.argv[1]) + 1):
        out = subprocess.run(
            ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
        ).stdout.split()
        for g6 in out:
            G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
            if G.number_of_edges() == n * (n - 1) // 2:
                continue
            for v in G:
                for C, P in leaf_cliques(G):
                    if v in P or len(P) != 1:
                        continue
                    (x,) = P
                    S = set(C) - P
                    H = G.subgraph(set(G) - P)
                    if min(d for _, d in H.degree()) < 2 or v in S:
                        continue
                    Hp = nx.Graph(H)
                    Hp.add_edge(v, "p")
                    trees = [(T, c) for T, c in even_trees(Hp)]
                    if all(good(T, c, S, v) for T, c in trees):
                        continue
                    for k, f in crit.items():
                        vals = [f(T, c, S) for T, c in trees]
                        m = max(vals)
                        ok = all(good(T, c, S, v) for (T, c), val in zip(trees, vals) if val == m)
                        st[k]["ok" if ok else "FAIL"] += 1
        print(n, {k: dict(v) for k, v in st.items()}, flush=True)


if __name__ == "__main__":
    main()
