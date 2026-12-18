"""Forcing rules + global check on the forced coloring; compare with the exact solver.
Hypothesis H1: after forcing, colour every unforced vertex black and test the
coloring exactly (connectivity of G_c and the Rado condition).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 3, Lemma 5 (forcing rules); force() is used by most other scripts.

Usage: python3 propagate2.py NMAX
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks, rado_feasible, connected_bichromatic, rado_ok


def force(G):
    """Forced coloring (Lemma 5): dict vertex -> 'W'/'B', or None if inconsistent."""
    col = {}

    def setc(v, c):
        if v in col:
            return col[v] == c
        col[v] = c
        return True

    for v in G:
        # rule R1: a pendant vertex is black and its neighbor white
        if G.degree(v) == 1:
            if not setc(v, "B") or not setc(next(iter(G[v])), "W"):
                return None
    bridges = list(nx.bridges(G))
    while True:
        before = dict(col)
        for v in G:
            nonw = [u for u in G[v] if col.get(u) != "W"]
            nonb = [u for u in G[v] if col.get(u) != "B"]
            c = col.get(v)
            # rule R4 for an uncolored vertex, then R2 (white) and R3 (black)
            if c is None:
                if not nonb and not setc(v, "W"):
                    return None
                if len(nonw) < 2 and not setc(v, "B"):
                    return None
                continue
            if c == "W":
                if len(nonw) < 2:
                    return None
                if len(nonw) == 2:
                    for u in nonw:
                        if not setc(u, "B"):
                            return None
            else:
                if not nonb:
                    return None
                if len(nonb) == 1 and not setc(nonb[0], "W"):
                    return None
        # rule R5: the ends of a bridge get different colors
        for u, v in bridges:
            if u in col and not setc(v, "W" if col[u] == "B" else "B"):
                return None
            if v in col and not setc(u, "W" if col[v] == "B" else "B"):
                return None
        if col == before:
            return col


def h1(G):
    """Color every unforced vertex black and test that coloring exactly."""
    col = force(G)
    if col is None:
        return False
    nodes = list(G.nodes())
    a, n = adjmasks(G)
    W = 0
    for i, v in enumerate(nodes):
        if col.get(v) == "W":
            W |= 1 << i
    return W != 0 and connected_bichromatic(a, n, W) and rado_ok(a, n, W)


def force_then_exact(G):
    """exact search over colorings that agree with the forced colors"""
    col = force(G)
    if col is None:
        return False, 0
    nodes = list(G.nodes())
    a, n = adjmasks(G)
    W0 = sum(1 << i for i, v in enumerate(nodes) if col.get(v) == "W")
    free = [i for i, v in enumerate(nodes) if v not in col]
    for m in range(1 << len(free)):
        W = W0 | sum(1 << free[j] for j in range(len(free)) if (m >> j) & 1)
        if W and connected_bichromatic(a, n, W) and rado_ok(a, n, W):
            return True, len(free)
    return False, len(free)


if __name__ == "__main__":
    for n in range(3, int(sys.argv[1]) + 1):
        out = subprocess.run(
            ["geng", "-cTq", str(n)], capture_output=True, text=True
        ).stdout.split()
        e1 = []
        for g6 in out:
            G = nx.from_graph6_bytes(g6.encode())
            a, nn = adjmasks(G)
            ex = bool(rado_feasible(a, nn))
            if h1(G) != ex:
                e1.append((g6, ex))
        print(n, len(out), "H1 errors:", len(e1), e1[:4], flush=True)
