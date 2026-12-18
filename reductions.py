"""Leaf deletion reduction: delete x when G-x is connected, has >= 3 vertices, passes HF,
and x has a neighbour that is forced white in G-x.  (Then any spanning even tree of G-x
extends to G by attaching x as a black leaf.)  Count the interval graphs with a pendant
vertex that pass HF but admit no such x.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (leaf deletion).

Usage: python3 reductions.py N
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks
from interval_scan import at_free
from forced_edges import hf
from propagate2 import force


def leaf_deletions(G):
    out = []
    for x in G:
        H = G.copy()
        H.remove_node(x)
        if H.number_of_nodes() < 3 or not nx.is_connected(H):
            continue
        col = force(H)
        if col is None:
            continue
        if not any(col.get(u) == "W" for u in G[x]):
            continue
        if hf(H):
            out.append(x)
    return out


if __name__ == "__main__":
    n = int(sys.argv[1])
    out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
    tot = stuck = 0
    ex = []
    with open(f"stuck_{n}.txt", "w") as f:
        for g6 in out:
            G = nx.from_graph6_bytes(g6.encode())
            a, nn = adjmasks(G)
            if not at_free(a, nn):
                continue
            if min(d for _, d in G.degree()) != 1 or not hf(G):
                continue
            tot += 1
            if not leaf_deletions(G):
                stuck += 1
                f.write(g6 + "\n")
                if len(ex) < 3:
                    ex.append((g6, sorted(G.edges())))
    print(n, "interval, pendant, passes HF:", tot, "no leaf deletion:", stuck, ex)
