"""HF: forcing is consistent, and the edges that every spanning even tree must contain
form a forest. Forced edges: bridges; both edges at a white vertex with exactly two
non-white neighbours; the edge at a black vertex with exactly one non-black neighbour.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.1, Lemma 8: the forced-edge test FE (called HF in the code).

Usage: python3 forced_edges.py NMAX
"""

import sys
import networkx as nx
from propagate2 import force


def forced_edges(G, col):
    """Edges that every spanning even tree contains (Lemma 8), for the forced coloring col."""
    F = set(frozenset(e) for e in nx.bridges(G))
    for v, c in col.items():
        if c == "W":
            cand = [u for u in G[v] if col.get(u) != "W"]
            if len(cand) == 2:
                F |= {frozenset((v, u)) for u in cand}
        else:
            cand = [u for u in G[v] if col.get(u) != "B"]
            if len(cand) == 1:
                F.add(frozenset((v, cand[0])))
    return F


def hf(G):
    """Forced-edge test FE: forcing is consistent and the forced edges form a forest."""
    col = force(G)
    if col is None:
        return False
    F = nx.Graph([tuple(e) for e in forced_edges(G, col)])
    return F.number_of_edges() == 0 or nx.is_forest(F)


if __name__ == "__main__":
    for n in range(4, int(sys.argv[1]) + 1):
        nos = open(f"interval_no_{n}.txt").read().split()
        wrong = [g for g in nos if hf(nx.from_graph6_bytes(g.encode()))]
        print(n, "interval no-instances:", len(nos), "HF accepts wrongly:", len(wrong), wrong[:3])
