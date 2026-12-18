"""Random chordal graphs (subtree intersection model) with pendant vertices: compare H3/H4 with the exact solver.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 4, table of random chordal graphs.

Usage: python3 random_test.py SEED N TRIALS
"""

import random, sys, time
import networkx as nx
from set_solver import adjmasks, rado_feasible
from h3 import h3
from h4 import h4


def random_chordal(core, extra_pend, rng):
    # build by repeatedly adding a vertex adjacent to a random clique of the current graph
    G = nx.Graph()
    G.add_node(0)
    for v in range(1, core):
        cliques = list(nx.find_cliques(G))
        C = rng.choice(cliques)
        k = min(len(C), rng.choice([1, 2, 2, 2, 3]))
        G.add_edges_from((v, u) for u in rng.sample(C, k))
    for i in range(extra_pend):
        G.add_edge(core + i, rng.randrange(core))
    return G


rng = random.Random(int(sys.argv[1]))
N = int(sys.argv[2])
trials = int(sys.argv[3])
stats = {"no": 0, "h3wrong": 0, "h4wrong": 0}
t0 = time.time()
for t in range(trials):
    core = rng.randint(N - 5, N - 2)
    G = random_chordal(core, N - core, rng)
    G = nx.convert_node_labels_to_integers(G)
    a, n = adjmasks(G)
    ex = bool(rado_feasible(a, n))
    if not ex:
        stats["no"] += 1
    if h3(G) != ex:
        stats["h3wrong"] += 1
    if h4(G) != ex:
        stats["h4wrong"] += 1
        print(
            "H4 wrong:",
            nx.to_graph6_bytes(G, header=False).decode().strip(),
            "exact:",
            ex,
            flush=True,
        )
print(N, trials, stats, "time %.0fs" % (time.time() - t0))
