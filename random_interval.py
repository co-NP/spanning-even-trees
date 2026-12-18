"""Random connected interval graphs from interval models with short and long intervals.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.1 (random interval graphs, Conjecture 3).

Usage: python3 random_interval.py SEED N TRIALS
"""

import random, sys, time
import networkx as nx
from set_solver import adjmasks, rado_feasible
from forced_edges import hf
from h3 import h3


def random_interval(n, rng):
    while True:
        I = []
        L = n * 0.6
        for _ in range(n):
            a = rng.uniform(0, L)
            ln = rng.choice(
                [rng.uniform(0.02, 0.3), rng.uniform(0.02, 0.3), rng.uniform(0.5, 3.0)]
            )
            I.append((a, a + ln))
        G = nx.Graph()
        G.add_nodes_from(range(n))
        for i in range(n):
            for j in range(i + 1, n):
                if I[i][0] <= I[j][1] and I[j][0] <= I[i][1]:
                    G.add_edge(i, j)
        if nx.is_connected(G):
            return G


rng = random.Random(int(sys.argv[1]))
n = int(sys.argv[2])
trials = int(sys.argv[3])
st = {"no": 0, "hf_wrong": 0, "h3_wrong": 0}
t0 = time.time()
for _ in range(trials):
    G = random_interval(n, rng)
    a, nn = adjmasks(G)
    ex = bool(rado_feasible(a, nn))
    st["no"] += not ex
    if hf(G) != ex:
        st["hf_wrong"] += 1
        print("HF wrong:", nx.to_graph6_bytes(G, header=False).decode().strip(), ex, flush=True)
    if h3(G) != ex:
        st["h3_wrong"] += 1
print(n, trials, st, "%.0fs" % (time.time() - t0), flush=True)
