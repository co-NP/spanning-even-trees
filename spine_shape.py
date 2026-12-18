"""Hypothesis: every interval yes-instance has a spanning even tree of 'spine shape'.

After removing duplicate pendants: L = pendants, S = their supports (white, one credit),
G0 = G - L.  A spine is a path p1..pk in G0 with increasing right endpoints that dominates G0,
coloured alternately (two choices).  Off-spine vertices of G0 take one of three roles:
  absorbed  : black leaf on a white spine neighbour        (not a support)
  centre    : white, joined to one black spine neighbour, with >= 1 child (>= 0 if support)
  child     : black, joined to one adjacent centre           (not a support)
Feasibility of the roles is decided by brute force over centre sets (small n).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (spine shapes).

Usage: python3 spine_shape.py SEED NMAX TRIALS
"""

import random, sys, itertools
from functools import lru_cache
import networkx as nx
from set_solver import adjmasks, rado_feasible
from interval_construct import graph_from_model


def reduce_pendants(G):
    G = G.copy()
    for s in list(G):
        if s not in G:
            continue
        P = [p for p in G[s] if G.degree(p) == 1]
        G.remove_nodes_from(P[1:])
    return G


def roles_ok(G0, spine, col, S):
    P = set(spine)
    off = [x for x in G0 if x not in P]
    hasW = {x: any(col.get(u) == "W" for u in G0[x] if u in P) for x in off}
    hasB = {x: any(col.get(u) == "B" for u in G0[x] if u in P) for x in off}
    # white spine endpoints need an extra neighbour unless they are supports
    ends = [spine[0], spine[-1]] if len(spine) > 1 else [spine[0]]
    need_end = [p for p in set(ends) if col[p] == "W" and p not in S and (len(spine) == 1 or True)]
    need_end = [p for p in need_end if (2 if len(spine) == 1 else 1) > 0]
    for x in off:
        if x in S and not hasB[x]:
            return False
    must = [x for x in off if x not in S and not hasW[x]]  # cannot be absorbed
    candC = [x for x in off if hasB[x]]
    # centres: all off-spine supports, plus a subset of the other candidates
    base = [x for x in off if x in S]
    opt = [x for x in candC if x not in S]
    for k in range(len(opt) + 1):
        for extra in itertools.combinations(opt, k):
            C = set(base) | set(extra)
            # children: non-support, non-centre vertices; each non-support centre needs one
            # distinct child; each 'must' vertex outside C needs a centre
            needers = [c for c in C if c not in S]
            pool = [x for x in off if x not in C and x not in S]
            # bipartite: needers -> distinct children (adjacent); 'must' children need any centre
            ok_must = all(any(G0.has_edge(x, c) for c in C) for x in must if x not in C)
            if not ok_must:
                continue
            Bp = nx.Graph()
            Bp.add_nodes_from(("c", c) for c in needers)
            for c in needers:
                for x in G0[c]:
                    if x in pool:
                        Bp.add_edge(("c", c), ("x", x))
            M = (
                nx.bipartite.maximum_matching(Bp, top_nodes=[("c", c) for c in needers])
                if needers
                else {}
            )
            if all(("c", c) in M for c in needers):
                # white spine ends: need an absorbed neighbour or credit
                good = True
                for p in ends:
                    if col[p] == "W" and p not in S:
                        req = 2 if len(spine) == 1 else 1
                        avail = [x for x in G0[p] if x not in P and x not in C and x not in S]
                        if len(avail) < req:
                            good = False
                if len(spine) == 1 and col[spine[0]] == "B" and not C and not off:
                    good = False
                if good:
                    return True
    return False


def spine_shape_exists(G, I):
    if any(d == len(G) - 1 for _, d in G.degree()) and len(G) >= 3:
        return True  # a spanning star
    G = reduce_pendants(G)
    L = {v for v in G if G.degree(v) == 1}
    if len(G) <= 2:
        return False
    S = {next(iter(G[p])) for p in L}
    G0 = G.subgraph([v for v in G if v not in L]).copy()
    r = {v: I[v][1] for v in G0}
    nodes = sorted(G0, key=lambda v: r[v])
    found = False

    def dom(path):
        Ps = set(path)
        return all(v in Ps or any(u in Ps for u in G0[v]) for v in G0)

    def dfs(path):
        nonlocal found
        if found:
            return
        if dom(path):
            for start in ("B", "W"):
                col = {
                    p: (start if i % 2 == 0 else ("W" if start == "B" else "B"))
                    for i, p in enumerate(path)
                }
                if any(col[p] == "B" for p in path if p in S):
                    continue
                if roles_ok(G0, path, col, S):
                    found = True
                    return
        for u in G0[path[-1]]:
            if r[u] > r[path[-1]] and u not in path:
                dfs(path + [u])

    for v in nodes:
        dfs([v])
        if found:
            break
    return found


if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]))
    nmax = int(sys.argv[2])
    trials = int(sys.argv[3])
    yes = ok = 0
    ex = None
    while yes < trials:
        n = rng.randint(5, nmax)
        I = {}
        for v in range(n):
            a = rng.uniform(0, n * 0.6)
            ln = rng.choice(
                [rng.uniform(0.02, 0.3), rng.uniform(0.02, 0.3), rng.uniform(0.5, 3.0)]
            )
            I[v] = (a, a + ln)
        G = graph_from_model(I)
        if not nx.is_connected(G):
            continue
        a, nn = adjmasks(nx.convert_node_labels_to_integers(G))
        if not rado_feasible(a, nn):
            continue
        yes += 1
        if spine_shape_exists(G, I):
            ok += 1
        else:
            print(
                "EXC",
                sorted(G.edges()),
                {v: (round(I[v][0], 2), round(I[v][1], 2)) for v in I},
                flush=True,
            )
    print("yes-instances:", yes, "with spine-shaped even tree:", ok, "first exception:", ex)
