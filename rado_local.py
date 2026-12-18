"""For every coloring of every connected interval graph, compare the Rado condition with
the local condition: every white vertex has at least 2 black neighbours, and the pairs
{b,b'} = N_B(w) of the white vertices w with exactly 2 black neighbours form a forest on B
(as a multigraph, so two equal pairs already make a cycle).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (the Rado condition is not local).

Usage: python3 rado_local.py N [GENG_FLAGS]
"""

import subprocess, sys
import networkx as nx
from set_solver import adjmasks, rado_ok
from interval_scan import at_free


def local_ok(a, n, W):
    full = (1 << n) - 1
    B = full & ~W
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for w in range(n):
        if not (W >> w) & 1:
            continue
        nb = a[w] & B
        c = bin(nb).count("1")
        if c < 2:
            return False
        if c == 2:
            x = (nb & -nb).bit_length() - 1
            y = (nb ^ (1 << x)).bit_length() - 1
            rx, ry = find(x), find(y)
            if rx == ry:
                return False
            parent[rx] = ry
    return True


n = int(sys.argv[1])
flags = sys.argv[2] if len(sys.argv) > 2 else "-cTq"
out = subprocess.run(["geng", flags, str(n)], capture_output=True, text=True).stdout.split()
graphs = cols = diff = 0
ex = None
for g6 in out:
    G = nx.from_graph6_bytes(g6.encode())
    a, nn = adjmasks(G)
    if flags == "-cTq" and not at_free(a, nn):
        continue
    graphs += 1
    for W in range(1, 1 << nn):
        cols += 1
        r, l = rado_ok(a, nn, W), local_ok(a, nn, W)
        assert not (r and not l)
        if l and not r:
            diff += 1
            if ex is None:
                ex = (g6, sorted(G.edges()), [v for v in range(nn) if (W >> v) & 1])
print(n, flags, "graphs:", graphs, "colorings:", cols, "local ok but Rado fails:", diff, ex)
