"""Generalised spine shape: a monotone spine (right endpoints increasing, consecutive vertices
adjacent), coloured alternately, and every other vertex of G0 = G - pendants at distance 1 or 2
from the spine in the tree.  Colours: proper; supports white; a white vertex that is not a
support has at least two tree neighbours.  Role feasibility is decided with a SAT solver.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (spine shapes, SAT version).

Usage: python3 spine_shape2.py SEED NMAX TRIALS   (needs python-sat)
"""

import random, sys, itertools
import networkx as nx
from pysat.solvers import Glucose4
from set_solver import adjmasks, rado_feasible
from interval_construct import graph_from_model
from spine_shape import reduce_pendants


def roles_sat(G0, spine, col, S):
    P = set(spine)
    off = [x for x in G0 if x not in P]
    var = {}

    def v(key):
        if key not in var:
            var[key] = len(var) + 1
        return var[key]

    cl = []
    for x in off:
        opts = [y for y in G0[x]]
        if not opts:
            return False
        lits = [v(("par", x, y)) for y in opts]
        cl.append(lits)
        for a, b in itertools.combinations(lits, 2):
            cl.append([-a, -b])
        wx = v(("w", x))
        if x in S:
            cl.append([wx])
        for y in opts:
            p = v(("par", x, y))
            if y in P:
                cl.append([-p, wx] if col[y] == "B" else [-p, -wx])
            else:
                wy = v(("w", y))
                cl.append([-p, wx, wy])
                cl.append([-p, -wx, -wy])
                # y must be at depth 1: its parent is a spine vertex
                cl.append([-p] + [v(("par", y, s)) for s in G0[y] if s in P])
        if x not in S:
            kids = [v(("par", z, x)) for z in G0[x] if z not in P]
            cl.append([-wx] + kids)
    for idx, p in enumerate(spine):
        endpoint = idx == 0 or idx == len(spine) - 1
        if not endpoint:
            continue
        need = 0
        if len(spine) == 1:
            need = 2 if col[p] == "W" else 1
            if p in S and col[p] == "W":
                need = 1
        elif col[p] == "W" and p not in S:
            need = 1
        kids = [v(("par", z, p)) for z in G0[p] if z not in P]
        if need >= 1:
            cl.append(kids) if kids else cl.append([])
        if need >= 2:
            for z in kids:
                cl.append([-z] + [k for k in kids if k != z])
    if any(len(c) == 0 for c in cl):
        return False
    with Glucose4(bootstrap_with=cl) as s:
        return s.solve()


def exists(G, I):
    if any(d == len(G) - 1 for _, d in G.degree()) and len(G) >= 3:
        return True
    G = reduce_pendants(G)
    L = {x for x in G if G.degree(x) == 1}
    if len(G) <= 2:
        return False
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
            if roles_sat(G0, path, col, S):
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
    rng = random.Random(int(sys.argv[1]))
    nmax = int(sys.argv[2])
    trials = int(sys.argv[3])
    yes = ok = 0
    while yes < trials:
        n = rng.randint(5, nmax)
        I = {}
        for x in range(n):
            a = rng.uniform(0, n * 0.6)
            ln = rng.choice(
                [rng.uniform(0.02, 0.3), rng.uniform(0.02, 0.3), rng.uniform(0.5, 3.0)]
            )
            I[x] = (a, a + ln)
        G = graph_from_model(I)
        if not nx.is_connected(G):
            continue
        a, nn = adjmasks(nx.convert_node_labels_to_integers(G))
        if not rado_feasible(a, nn):
            continue
        yes += 1
        if exists(G, I):
            ok += 1
        else:
            print(
                "EXC",
                sorted(G.edges()),
                {x: (round(I[x][0], 2), round(I[x][1], 2)) for x in I},
                flush=True,
            )
    print("yes-instances:", yes, "with generalised spine-shaped even tree:", ok)
