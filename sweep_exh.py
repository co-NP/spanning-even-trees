"""Exhaustive test of the restricted sweep on all connected interval graphs with
n vertices, using one interval model per graph built from a clique path
(model()). Reports how many yes-instances are lost for each cap (k,u).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.3, Conjecture 4 (exhaustive test of the (k,u) caps).

Usage: python3 sweep_exh.py N
"""

import sys, itertools, subprocess
import networkx as nx
from sweep_dp import solve
from set_solver import adjmasks, rado_feasible
from interval_scan import at_free


def model(G):
    """interval model from a clique path, via a chordal-graph clique tree that is a path."""
    Q = [frozenset(c) for c in nx.find_cliques(G)]
    # build clique tree by max-weight spanning tree and try all max-weight trees that are paths
    # simple approach for small graphs: search orderings by DFS with consecutive-ones pruning
    m = len(Q)

    def ok(seq):
        for v in G:
            idx = [i for i, q in enumerate(seq) if v in q]
            if idx and idx[-1] - idx[0] + 1 != len(idx):
                # allow v to reappear only if not closed yet: check prefix consecutiveness
                return False
        return True

    def partial_ok(seq):
        for v in G:
            idx = [i for i, q in enumerate(seq) if v in q]
            if idx and idx[-1] - idx[0] + 1 != len(idx):
                return False
        return True

    res = None

    def dfs(seq, rest):
        nonlocal res
        if res:
            return
        if not rest:
            res = seq
            return
        for q in list(rest):
            s2 = seq + [q]
            # closed vertices: present earlier, absent in q, must not appear in rest
            if not partial_ok(s2):
                continue
            closed = set().union(*seq) - q if seq else set()
            if any(closed & r for r in rest if r != q):
                continue
            dfs(s2, rest - {q})

    dfs([], frozenset(Q))
    return {
        v: (
            min(i for i, q in enumerate(res) if v in q),
            max(i for i, q in enumerate(res) if v in q),
        )
        for v in G
    }


if __name__ == "__main__":
    n = int(sys.argv[1])
    caps = [(2, 2)]
    lost = {c: 0 for c in caps}
    yes = 0
    ex = {}
    out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
    for g6 in out:
        G = nx.from_graph6_bytes(g6.encode())
        a, nn = adjmasks(G)
        if not at_free(a, nn) or not rado_feasible(a, nn):
            continue
        I = model(G)
        yes += 1
        assert solve(I), g6
        for c in caps:
            if not solve(I, K=c[0], U=c[1]):
                lost[c] += 1
                ex.setdefault(c, g6)
    print(n, "interval yes-instances", yes, {c: lost[c] for c in caps}, ex, flush=True)
