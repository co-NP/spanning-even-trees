"""Shared helpers for the S-then-D exchange experiments on Conjecture 4.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.3 (Conjecture 4, the potentials S and D, Lemma 16).
"""

import sys, subprocess

sys.path.insert(0, "..")
import networkx as nx
from set_solver import adjmasks
from interval_scan import at_free
from sweep_exh import model
from local_min import even_trees


def interval_graphs(n, part=None):
    """Connected interval graphs with n vertices (chordal and AT-free), as (g6, G).
    part = "res/mod" restricts geng to one part of the output."""
    args = ["geng", "-cTq", str(n)] + ([part] if part else [])
    out = subprocess.run(args, capture_output=True, text=True).stdout.split()
    for g6 in out:
        G = nx.from_graph6_bytes(g6.encode())
        a, nn = adjmasks(G)
        if at_free(a, nn):
            yield g6, G


def setup(G):
    """Interval model, sweep order (by left endpoint) and index of each vertex (1-based)."""
    I = model(G)
    order = sorted(G, key=lambda v: (I[v][0], v))
    idx = {v: k + 1 for k, v in enumerate(order)}
    return I, order, idx


def coloring(T):
    """Admissible coloring of the even tree T (set of frozenset edges): dict v -> 'B'/'W'."""
    H = nx.Graph([tuple(e) for e in T])
    leaf = next(v for v in H if H.degree(v) == 1)
    d = nx.single_source_shortest_path_length(H, leaf)
    return {v: "B" if d[v] % 2 == 0 else "W" for v in H}


def S_of(T, idx):
    """S(T): sum over edges of the larger sweep index of the two ends."""
    return sum(max(idx[u] for u in e) for e in T)


def comps(T, order, i):
    """Components (as sets) of T[V_i], V_i the first i vertices of the order."""
    Vi = set(order[:i])
    F = nx.Graph()
    F.add_nodes_from(Vi)
    F.add_edges_from(tuple(e) for e in T if e <= Vi)
    return [set(c) for c in nx.connected_components(F)]


def unsat(T, order, I, i, col):
    """Unsatisfied white vertices of T[V_i]: active (or the new vertex) white, degree <= 1 there."""
    Vi = set(order[:i])
    lv = I[order[i - 1]][0]
    deg = {v: 0 for v in Vi}
    for e in T:
        if e <= Vi:
            for u in e:
                deg[u] += 1
    return [v for v in Vi if col[v] == "W" and deg[v] <= 1]


def D_of(T, order, I, col):
    """D(T): over white vertices, the number of steps at which the vertex is unsatisfied."""
    return sum(len(unsat(T, order, I, i, col)) for i in range(1, len(order) + 1))


def profile(T, order, I):
    """Max number of components and of unsatisfied whites over the steps 1..n-1."""
    col = coloring(T)
    k = u = 0
    for i in range(1, len(order)):
        k = max(k, len(comps(T, order, i)))
        u = max(u, len(unsat(T, order, I, i, col)))
    return k, u
