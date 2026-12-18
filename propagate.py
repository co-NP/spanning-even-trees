"""Local forcing rules for Spanning Even Tree; compare with the exact solver.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 3 (first version of the forcing rules; superseded by propagate2.py).

Usage: python3 propagate.py NMAX
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks, rado_feasible


def propagate(G):
    col = {}

    def setc(v, c):
        if v in col:
            return col[v] == c
        col[v] = c
        return True

    for v in G:
        if G.degree(v) == 1:
            if not setc(v, "B") or not setc(next(iter(G[v])), "W"):
                return False
    bridges = list(nx.bridges(G))
    changed = True
    while changed:
        changed = False
        before = dict(col)
        for v, c in list(col.items()):
            cand = [u for u in G[v] if col.get(u) != c]  # possible tree neighbours
            if c == "W":
                if len(cand) < 2:
                    return False
                if len(cand) == 2:
                    for u in cand:
                        if not setc(u, "B"):
                            return False
            else:
                if len(cand) < 1:
                    return False
                if len(cand) == 1 and not setc(cand[0], "W"):
                    return False
        for u, v in bridges:  # a bridge lies in every spanning tree
            if u in col and not setc(v, "W" if col[u] == "B" else "B"):
                return False
            if v in col and not setc(u, "W" if col[v] == "B" else "B"):
                return False
        changed = col != before
    return True


if __name__ == "__main__":
    for n in range(3, int(sys.argv[1]) + 1):
        out = subprocess.run(
            ["geng", "-cTq", str(n)], capture_output=True, text=True
        ).stdout.split()
        wrong = []
        for g6 in out:
            G = nx.from_graph6_bytes(g6.encode())
            a, nn = adjmasks(G)
            ex = bool(rado_feasible(a, nn))
            pr = propagate(G)
            assert not (ex and not pr), g6  # propagation never rejects a yes-instance
            if pr and not ex:
                wrong.append(g6)
        print(
            n, len(out), "propagation says yes, answer is no:", len(wrong), wrong[:4], flush=True
        )
