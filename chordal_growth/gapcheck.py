"""For chordal G (min deg >= 2), vertex v: is there a 'leaf clique' C (maximal clique with
simplicial vertices P, S = C - P nonempty) with v not in P, G - P connected with min deg >= 2, and
(|P| >= 2 or v in S or some even tree of (G-P)+pendant(v) has a white vertex in S)?
Also: does some leaf clique have G - P of min deg >= 2 (needed for (F) via C1)?

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 gapcheck.py NMAX
"""

import sys, subprocess, collections

sys.path.insert(0, "..")
import networkx as nx
from growth import masks
from wtest import colourings


def leaf_cliques(G):
    simp = [x for x in G if all(G.has_edge(a, b) for a in G[x] for b in G[x] if a < b)]
    seen = set()
    for x in simp:
        C = frozenset(G[x]) | {x}
        if C in seen:
            continue
        seen.add(C)
        P = {y for y in C if y in simp and set(G[y]) | {y} == set(C)}
        yield C, P


def main():
    st = collections.Counter()
    ex = {}
    for n in range(4, int(sys.argv[1]) + 1):
        out = subprocess.run(
            ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
        ).stdout.split()
        for g6 in out:
            G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
            if G.number_of_edges() == n * (n - 1) // 2:
                continue
            LC = list(leaf_cliques(G))
            okF = False
            for C, P in LC:
                H = G.subgraph(set(G) - P)
                if min(d for _, d in H.degree()) >= 2:
                    okF = True
            st[
                "F: some leaf clique keeps deg>=2" if okF else "F: NO leaf clique keeps deg>=2"
            ] += 1
            if not okF:
                ex.setdefault("F", g6)
            for v in G:
                good = False
                reason = None
                for C, P in LC:
                    if v in P:
                        continue
                    S = set(C) - P
                    H = G.subgraph(set(G) - P)
                    if min(d for _, d in H.degree()) < 2:
                        continue
                    if len(P) >= 2 or v in S:
                        good = True
                        reason = "easy"
                        break
                    Hl = nx.convert_node_labels_to_integers(H, label_attribute="o")
                    inv = {d["o"]: i for i, d in Hl.nodes(data=True)}
                    k = Hl.number_of_nodes()
                    Hl.add_edge(inv[v], k)
                    adj, kk = masks(Hl)
                    Sm = sum(1 << inv[s] for s in S)
                    if any(W & Sm for W in colourings(adj, kk)):
                        good = True
                        reason = "tree"
                        break
                st["C1 step: " + (reason if good else "NO good leaf clique")] += 1
                if not good:
                    ex.setdefault("C1", (g6, v, sorted(G.edges())))
        print(n, dict(st), flush=True)
    print(ex)


if __name__ == "__main__":
    main()
