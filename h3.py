"""H3 = H2 + the Rado condition for the forced white set, where every vertex that is
not forced white may serve as a black neighbour. All three tests run in polynomial time
(the last one by matroid intersection); here the Rado test is done by brute force.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 3 and 4: the forced-coloring test FC (called H3 in the code).

Usage: python3 h3.py NMAX
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks, rado_feasible
from propagate2 import force
from h2 import h2


def rado_forced(G, col):
    """Condition N2: Rado condition for the forced white set, all non-white vertices as black."""
    Wf = [v for v in G if col.get(v) == "W"]
    cand = {w: {u for u in G[w] if col.get(u) != "W"} for w in Wf}
    k = len(Wf)
    for m in range(1, 1 << k):
        S = [Wf[i] for i in range(k) if (m >> i) & 1]
        H = nx.Graph()
        for w in S:
            nb = list(cand[w])
            H.add_nodes_from(nb)
            H.add_edges_from((nb[0], x) for x in nb[1:])
        if H.number_of_nodes() - nx.number_connected_components(H) < len(S):
            return False
    return True


def h3(G):
    """Forced-coloring test FC: forcing consistent, N1 (inside h2) and N2."""
    if not h2(G):
        return False
    return rado_forced(G, force(G))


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
            h = h3(G)
            if h and not ex:
                fp.append(g6)
            if ex and not h:
                fn += 1
        print(n, len(out), "H3 yes wrongly:", len(fp), "H3 no wrongly:", fn, fp[:5], flush=True)
