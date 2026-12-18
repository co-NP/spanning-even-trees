"""H4: H3 with failed-literal probing. Forcing is run with extra fixed colours;
if fixing v to one colour makes H3 fail, v gets the other colour; repeat.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 3 and 4: the probing test FCP (called H4 in the code).

Usage: python3 h4.py GRAPH6 [GRAPH6 ...]
"""

import sys
import networkx as nx
from propagate2 import force
from h3 import rado_forced


def force_with(G, fixed):
    """forcing with pre-set colours: emulate by attaching gadgets is messy, so re-implement."""
    col = dict(fixed)

    def setc(v, c):
        if v in col:
            return col[v] == c
        col[v] = c
        return True

    for v in G:
        # same rules R1-R5 as propagate2.force, starting from the fixed colors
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
        for u, v in bridges:
            if u in col and not setc(v, "W" if col[u] == "B" else "B"):
                return None
            if v in col and not setc(u, "W" if col[v] == "B" else "B"):
                return None
        if col == before:
            return col


def check(G, col):
    """Conditions N1 and N2 for a partial coloring col (False if col is None)."""
    if col is None:
        return False
    H = G.copy()
    H.remove_edges_from(
        [(u, v) for u, v in G.edges() if u in col and v in col and col[u] == col[v]]
    )
    return nx.is_connected(H) and rado_forced(G, col)


def h4(G):
    """Probing test FCP: fix a vertex whose other color fails FC, repeat until no change."""
    fixed = {}
    col = force_with(G, fixed)
    if not check(G, col):
        return False
    while True:
        progress = False
        for v in G:
            if v in col:
                continue
            okW = check(G, force_with(G, {**col, v: "W"}))
            okB = check(G, force_with(G, {**col, v: "B"}))
            if not okW and not okB:
                return False
            if okW != okB:
                col = force_with(G, {**col, v: "W" if okW else "B"})
                if not check(G, col):
                    return False
                progress = True
                break
        if not progress:
            return True


if __name__ == "__main__":
    for g6 in sys.argv[1:]:
        print(g6, "H4:", h4(nx.from_graph6_bytes(g6.encode())))
