"""Exhaustive scan of connected interval graphs (chordal + AT-free, Lekkerkerker-Boland).
For each graph: exact answer, H3, and (on H3 errors) H4. Saves every no-instance.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.1, table of exhaustive results on interval graphs.

Usage: python3 interval_scan.py N   (writes interval_no_N.txt)
"""

import subprocess, sys, collections
import networkx as nx
from set_solver import adjmasks, rado_feasible
from h3 import h3
from h4 import h4


def comps_avoiding(adj, n, forbid):
    comp = [-1] * n
    cid = 0
    for s in range(n):
        if (forbid >> s) & 1 or comp[s] >= 0:
            continue
        comp[s] = cid
        stack = [s]
        while stack:
            v = stack.pop()
            nb = adj[v] & ~forbid
            while nb:
                b = nb & -nb
                u = b.bit_length() - 1
                nb ^= b
                if comp[u] < 0:
                    comp[u] = cid
                    stack.append(u)
        cid += 1
    return comp


def at_free(adj, n):
    C = [comps_avoiding(adj, n, adj[z] | (1 << z)) for z in range(n)]
    for x in range(n):
        for y in range(x + 1, n):
            if (adj[x] >> y) & 1:
                continue
            for z in range(y + 1, n):
                if (adj[x] >> z) & 1 or (adj[y] >> z) & 1:
                    continue
                if C[z][x] == C[z][y] >= 0 and C[y][x] == C[y][z] >= 0 and C[x][y] == C[x][z] >= 0:
                    return False
    return True


if __name__ == "__main__":
    n = int(sys.argv[1])
    p = subprocess.Popen(["geng", "-cTq", str(n)], stdout=subprocess.PIPE, text=True)
    st = collections.Counter()
    bad = []
    with open(f"interval_no_{n}.txt", "w") as f:
        for line in p.stdout:
            g6 = line.strip()
            G = nx.from_graph6_bytes(g6.encode())
            a, nn = adjmasks(G)
            if not at_free(a, nn):
                continue
            st["interval"] += 1
            ex = bool(rado_feasible(a, nn))
            if not ex:
                st["no"] += 1
                f.write(g6 + "\n")
                if nx.is_tree(G):
                    st["no_tree"] += 1
            if min(d for _, d in G.degree()) >= 2 and not ex:
                st["no_mindeg2"] += 1
            if h3(G) != ex:
                st["h3_err"] += 1
                bad.append(g6)
                if h4(G) != ex:
                    st["h4_err"] += 1
    print(n, dict(st), "H3 errors:", bad[:5], flush=True)
