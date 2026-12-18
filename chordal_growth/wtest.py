"""(W): always-black set A(G) is independent.  (P): every edge is bichromatic in some even tree.
Chordal graphs, min degree >= 2.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 wtest.py NMAX
"""

import sys, subprocess

sys.path.insert(0, "..")
import networkx as nx
from growth import masks
from set_solver import connected_bichromatic, rado_ok


def colourings(adj, n):
    deg = [bin(a).count("1") for a in adj]
    fb = fw = 0
    for v in range(n):
        if deg[v] == 1:
            fb |= 1 << v
            fw |= adj[v]
    if fb & fw:
        return
    free = [v for v in range(n) if not ((fb | fw) >> v) & 1]
    for m in range(1 << len(free)):
        W = fw
        for i, v in enumerate(free):
            if m >> i & 1:
                W |= 1 << v
        if W and connected_bichromatic(adj, n, W) and rado_ok(adj, n, W):
            yield W


def main():
    for n in range(3, int(sys.argv[1]) + 1):
        out = subprocess.run(
            ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
        ).stdout.split()
        badW = badP = 0
        for g6 in out:
            G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
            adj, n_ = masks(G)
            Ws = list(colourings(adj, n_))
            Wu = 0
            for W in Ws:
                Wu |= W
            E = list(G.edges())
            if any(not (Wu >> u & 1) and not (Wu >> v & 1) for u, v in E):
                badW += 1
                print("W fails", g6, flush=True)
            if any(not any((W >> u & 1) != (W >> v & 1) for W in Ws) for u, v in E):
                badP += 1
                if badP <= 3:
                    print("P fails", g6, sorted(E), flush=True)
        print("n", n, "graphs", len(out), "W fails", badW, "P fails", badP, flush=True)


if __name__ == "__main__":
    main()
