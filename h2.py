"""H2: forcing consistent AND G minus edges joining two vertices with the same forced colour is connected.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 3, Lemma 6 (FC test without condition N2).

Usage: python3 h2.py NMAX
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks, rado_feasible
from propagate2 import force


def h2(G):
    """Forcing consistent and condition N1 (connectivity after removing monochromatic edges)."""
    col = force(G)
    if col is None:
        return False
    H = G.copy()
    H.remove_edges_from(
        [(u, v) for u, v in G.edges() if u in col and v in col and col[u] == col[v]]
    )
    return nx.is_connected(H)


if __name__ == "__main__":
    for n in range(3, int(sys.argv[1]) + 1):
        out = subprocess.run(
            ["geng", "-cTq", str(n)], capture_output=True, text=True
        ).stdout.split()
        fp = []
        fn = 0
        for g6 in out:
            G = nx.from_graph6_bytes(g6.encode())
            a, nn = adjmasks(G)
            ex = bool(rado_feasible(a, nn))
            h = h2(G)
            if h and not ex:
                fp.append(g6)
            if ex and not h:
                fn += 1
        print(
            n,
            len(out),
            "H2 says yes wrongly:",
            len(fp),
            "H2 says no wrongly:",
            fn,
            fp[:5],
            flush=True,
        )
