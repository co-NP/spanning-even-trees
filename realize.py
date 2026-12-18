"""For every annotated instance with 7 vertices on which the annotated test is
wrong, build the gadget graph (credit vertex -> pendant, annotated edge -> two
twins) and check whether it is an interval graph.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.1 (failures of the annotated test are not realizable).

Usage: python3 realize.py
"""

import itertools, ast, sys
import networkx as nx
from annotated import exact, hf_ann, interval_graphs
from set_solver import adjmasks, rado_feasible
from interval_scan import at_free
from forced_edges import hf


def gadget(G, C, P):
    H = G.copy()
    k = max(G) + 1
    for c in C:
        H.add_edge(c, k)
        k += 1
    for a, b in P:
        for _ in range(2):
            H.add_edge(a, k)
            H.add_edge(b, k)
            k += 1
    return H


def is_interval(H):
    if not nx.is_chordal(H):
        return False
    Hi = nx.convert_node_labels_to_integers(H)
    a, n = adjmasks(Hi)
    return at_free(a, n)


n = 7
cnt = 0
for g6, G in interval_graphs(n):
    E = list(G.edges())
    for kc in range(n + 1):
        for C in itertools.combinations(G, kc):
            for kp in range(3):
                for P in itertools.combinations(E, kp):
                    if hf_ann(G, C, P) and not exact(G, C, P):
                        H = gadget(G, C, P)
                        Hi = nx.convert_node_labels_to_integers(H)
                        a, m = adjmasks(Hi)
                        print(
                            g6,
                            C,
                            P,
                            "gadget interval:",
                            is_interval(H),
                            "plain exact:",
                            bool(rado_feasible(a, m)),
                            "plain HF:",
                            hf(Hi),
                        )
