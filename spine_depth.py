"""Spine shape with off-spine depth at most D (SAT encoding with depth layers).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (off-spine depth needed).

Usage: python3 spine_depth.py   (reads spine2_*.txt; needs python-sat)
"""

import sys, ast, itertools
import networkx as nx
from pysat.solvers import Glucose4
from spine_shape import reduce_pendants
from interval_construct import graph_from_model


def roles_sat_depth(G0, spine, col, S, D):
    P = set(spine)
    off = [x for x in G0 if x not in P]
    var = {}

    def v(key):
        if key not in var:
            var[key] = len(var) + 1
        return var[key]

    cl = []
    for x in off:
        # depth layer: exactly one of d=1..D
        ds = [v(("d", x, d)) for d in range(1, D + 1)]
        cl.append(ds)
        for a, b in itertools.combinations(ds, 2):
            cl.append([-a, -b])
        lits = [v(("par", x, y)) for y in G0[x]]
        cl.append(lits)
        for a, b in itertools.combinations(lits, 2):
            cl.append([-a, -b])
        wx = v(("w", x))
        if x in S:
            cl.append([wx])
        for y in G0[x]:
            p = v(("par", x, y))
            if y in P:
                cl.append([-p, wx] if col[y] == "B" else [-p, -wx])
                cl.append([-p, v(("d", x, 1))])
            else:
                wy = v(("w", y))
                cl.append([-p, wx, wy])
                cl.append([-p, -wx, -wy])
                cl.append([-p, -v(("d", x, 1))])
                for d in range(2, D + 1):  # depth(x) = d  =>  depth(y) = d-1
                    cl.append([-p, -v(("d", x, d)), v(("d", y, d - 1))])
        if x not in S:
            kids = [v(("par", z, x)) for z in G0[x] if z not in P]
            cl.append([-wx] + kids)
    for idx, p in enumerate(spine):
        if not (idx == 0 or idx == len(spine) - 1):
            continue
        kids = [v(("par", z, p)) for z in G0[p] if z not in P]
        if len(spine) == 1:
            need = (1 if p in S else 2) if col[p] == "W" else 1
        else:
            need = 1 if (col[p] == "W" and p not in S) else 0
        if need >= 1:
            if not kids:
                return False
            cl.append(kids)
        if need >= 2:
            for z in kids:
                cl.append([-z] + [k for k in kids if k != z])
    with Glucose4(bootstrap_with=cl) as s:
        return s.solve()


def exists(G, I, D):
    if any(d == len(G) - 1 for _, d in G.degree()) and len(G) >= 3:
        return True
    G = reduce_pendants(G)
    L = {x for x in G if G.degree(x) == 1}
    S = {next(iter(G[p])) for p in L}
    G0 = G.subgraph([x for x in G if x not in L]).copy()
    r = {x: I[x][1] for x in G0}
    found = False

    def dfs(path):
        nonlocal found
        if found:
            return
        for start in ("B", "W"):
            other = "W" if start == "B" else "B"
            col = {p: (start if i % 2 == 0 else other) for i, p in enumerate(path)}
            if any(col[p] == "B" for p in path if p in S):
                continue
            if roles_sat_depth(G0, path, col, S, D):
                found = True
                return
        for u in G0[path[-1]]:
            if r[u] > r[path[-1]] and u not in path:
                dfs(path + [u])

    for x in sorted(G0, key=lambda x: r[x]):
        dfs([x])
        if found:
            break
    return found


if __name__ == "__main__":
    import glob

    for f in sorted(glob.glob("spine2_*.txt")):
        for line in open(f):
            if not line.startswith("EXC"):
                continue
            body = line[4:]
            i = body.index("] {")
            I = ast.literal_eval(body[i + 2 :].strip())
            G = graph_from_model(I)
            print(
                len(I),
                "depth<=2:",
                exists(G, I, 2),
                "depth<=3:",
                exists(G, I, 3),
                "depth<=5:",
                exists(G, I, 5),
            )
