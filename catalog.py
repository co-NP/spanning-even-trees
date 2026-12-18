"""Catalogue of deletions, each with a one-line lifting proof:
 R1 (leaf):  x has a neighbour forced white in G-x;
 R2 (dom):   N[u] subset of N[x] for some u != x;
 R3 (twin):  x has >= 2 false twins.
A deletion is applicable when G-x is connected, has >= 3 vertices and passes HF.
Count interval graphs with a pendant vertex that pass HF and have no applicable deletion.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (deletion rules D1, D2 for a minimal counterexample).

Usage: python3 catalog.py N   (writes stuck2_N.txt)
"""

import subprocess, sys, collections
import networkx as nx
from set_solver import adjmasks
from interval_scan import at_free
from forced_edges import hf
from propagate2 import force

USE_R3 = False


def lift_reason(G, x, colH):
    if any(colH.get(u) == "W" for u in G[x]):
        return "R1"
    Nx = set(G[x]) | {x}
    for u in G[x]:
        if set(G[u]) | {u} <= Nx:
            return "R2"
    tw = [y for y in G if y != x and not G.has_edge(x, y) and set(G[y]) == set(G[x])]
    if len(tw) >= 2 and USE_R3:
        return "R3"
    return None


def applicable(G):
    res = []
    for x in G:
        H = G.copy()
        H.remove_node(x)
        if H.number_of_nodes() < 3 or not nx.is_connected(H):
            continue
        col = force(H)
        if col is None:
            continue
        r = lift_reason(G, x, col)
        if r and hf(H):
            res.append((x, r))
    return res


if __name__ == "__main__":
    n = int(sys.argv[1])
    out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
    tot = 0
    stuck = []
    for g6 in out:
        G = nx.from_graph6_bytes(g6.encode())
        a, nn = adjmasks(G)
        if not at_free(a, nn) or not hf(G):
            continue
        tot += 1
        if not applicable(G):
            stuck.append(g6)
    open(f"stuck2_{n}.txt", "w").write("\n".join(stuck) + "\n")
    print(n, "interval graphs passing HF:", tot, "without applicable deletion:", len(stuck))
    for g6 in stuck[:6]:
        G = nx.from_graph6_bytes(g6.encode())
        print("   ", g6, sorted(G.edges()), "deg", sorted(d for _, d in G.degree()))
