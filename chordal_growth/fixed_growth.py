"""Colour-preserving growth. For chordal G (min deg >= 2), connected S (|S|>=3, S != V)
and a feasible colouring W of G[S] (spanning even tree of G[S] with white set W),
is there S' = S + 1 or S + 2 vertices with a feasible colouring W' such that W' & S == W?
Report dead ends.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 7 (growth argument for chordal graphs); see chordal_growth/README.md.

Usage: cd chordal_growth; python3 fixed_growth.py NMAX
"""

import sys, subprocess, collections

sys.path.insert(0, "..")
import networkx as nx
from growth import masks, sub_adj, connected
from set_solver import connected_bichromatic, rado_ok


def feasible_col(adj, S, W):
    """W subset of S (global masks): does G[S] have spanning even tree with white set W?"""
    a, k = sub_adj(adj, S)
    vs = [v for v in range(len(adj)) if S >> v & 1]
    Wl = sum(1 << i for i, v in enumerate(vs) if W >> v & 1)
    if Wl == 0:
        return False
    return connected_bichromatic(a, k, Wl) and rado_ok(a, k, Wl)


def run(n, show=3):
    out = subprocess.run(
        ["geng", "-cTq", "-d2", str(n)], capture_output=True, text=True
    ).stdout.split()
    stats = collections.Counter()
    shown = 0
    for g6 in out:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode()))
        adj, n_ = masks(G)
        full = (1 << n_) - 1
        for S in range(1, full):
            if bin(S).count("1") < 3 or not connected(adj, S):
                continue
            sub = [v for v in range(n_) if S >> v & 1]
            for m in range(1, 1 << len(sub)):
                W = sum(1 << sub[i] for i in range(len(sub)) if m >> i & 1)
                if not feasible_col(adj, S, W):
                    continue
                U = [v for v in range(n_) if not S >> v & 1]
                d = None
                for v in U:
                    S1 = S | 1 << v
                    if connected(adj, S1) and (
                        feasible_col(adj, S1, W) or feasible_col(adj, S1, W | 1 << v)
                    ):
                        d = 1
                        break
                if d is None:
                    for i, v in enumerate(U):
                        for u in U[i + 1 :]:
                            S2 = S | 1 << v | 1 << u
                            if not connected(adj, S2):
                                continue
                            if any(
                                feasible_col(adj, S2, W | x)
                                for x in (0, 1 << v, 1 << u, 1 << v | 1 << u)
                            ):
                                d = 2
                                break
                        if d:
                            break
                stats[d] += 1
                if d is None and shown < show:
                    shown += 1
                    print(
                        "  dead",
                        g6,
                        "edges",
                        sorted(G.edges()),
                        "S",
                        sub,
                        "W",
                        [v for v in sub if W >> v & 1],
                        flush=True,
                    )
    return stats


if __name__ == "__main__":
    for n in range(4, int(sys.argv[1]) + 1):
        print(n, dict(run(n)), flush=True)
