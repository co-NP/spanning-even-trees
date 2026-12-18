"""Prefix-connected spanning even trees of interval graphs.

Vertices are ordered by left endpoint. A tree is prefix-connected if every vertex
except the first has exactly one neighbour that comes earlier (its parent).
exists_prefix_tree() decides by memoised search whether such an even tree exists.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (prefix-connected trees are not enough).

Usage: python3 sweep_tree.py SEED N TRIALS
"""

import random, sys
from functools import lru_cache
import networkx as nx
from set_solver import adjmasks, rado_feasible


def random_model(n, rng):
    while True:
        I = []
        L = n * 0.6
        for _ in range(n):
            a = rng.uniform(0, L)
            ln = rng.choice(
                [rng.uniform(0.02, 0.3), rng.uniform(0.02, 0.3), rng.uniform(0.5, 3.0)]
            )
            I.append((a, a + ln))
        I.sort()
        G = nx.Graph()
        G.add_nodes_from(range(n))
        for i in range(n):
            for j in range(i + 1, n):
                if I[j][0] <= I[i][1]:
                    G.add_edge(i, j)
        if nx.is_connected(G):
            return G, I


def exists_prefix_tree(G, I):
    """Vertices 0..n-1 are sorted by left endpoint. State after placing vertices 0..i-1:
    for each placed vertex still active (r >= l_i): colour and need, where need is the
    number of further children it requires (white: 2 - degree, at least 0; black: 1 - degree)."""
    n = len(I)
    nbr_before = [[u for u in G[v] if u < v] for v in range(n)]

    def finalize_ok(state, i):
        # vertices that end before l_i must have need 0
        return (
            all(need == 0 for (v, c, need) in state if I[v][1] < I[i][0])
            if i < n
            else all(need == 0 for (_, _, need) in state)
        )

    @lru_cache(maxsize=None)
    def go(i, state):
        if i == n:
            return all(need == 0 for (_, _, need) in state)
        if not finalize_ok(state, i):
            return False
        active = tuple(s for s in state if I[s[0]][1] >= I[i][0])
        for idx, (p, c, need) in enumerate(active):
            if p not in nbr_before[i]:
                continue
            cx = "W" if c == "B" else "B"
            newp = (p, c, max(0, need - 1))
            needx = 2 - 1 if cx == "W" else 0  # x has its parent edge
            st = active[:idx] + (newp,) + active[idx + 1 :] + ((i, cx, needx),)
            if go(i + 1, tuple(sorted(st))):
                return True
        return False

    # root: vertex 0, either colour; white root needs 2 children, black root needs 1
    return go(1, ((0, "W", 2),)) or go(1, ((0, "B", 1),))


if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]))
    n = int(sys.argv[2])
    trials = int(sys.argv[3])
    yes = lost = 0
    ex = None
    for _ in range(trials):
        G, I = random_model(n, rng)
        a, nn = adjmasks(G)
        if not rado_feasible(a, nn):
            continue
        yes += 1
        if not exists_prefix_tree(G, I):
            lost += 1
            ex = ex or (sorted(G.edges()), [(round(x, 2), round(y, 2)) for x, y in I])
    print(n, "yes-instances:", yes, "without prefix-connected even tree:", lost, ex)
