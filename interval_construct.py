"""Construction of a spanning even tree in a connected interval graph with minimum degree >= 2.

Input: an interval model I[v] = (l, r) (closed intervals; adjacency = intersection).
Steps: greedy spine P, alternating colours from black, end correction, star forest on the
private vertices of black spine vertices, all other vertices as black leaves on white spine vertices.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.2, Lemma 11 and Theorem 12 (construction for minimum degree at least 2).

Usage: python3 interval_construct.py SEED TRIALS
"""

import random, sys, itertools
import networkx as nx


def graph_from_model(I):
    """Interval graph of the model I (closed intervals)."""
    G = nx.Graph()
    G.add_nodes_from(I)
    vs = list(I)
    for a, b in itertools.combinations(vs, 2):
        if I[a][0] <= I[b][1] and I[b][0] <= I[a][1]:
            G.add_edge(a, b)
    return G


def star_forest(H):
    """Spanning star forest of a graph without isolated vertices, every star with >= 2 vertices.
    Returns dict centre -> list of leaves."""
    stars = {}
    for comp in nx.connected_components(H):
        T = nx.bfs_tree(H.subgraph(comp), next(iter(comp)))
        T = nx.Graph(T)
        while T.number_of_nodes() > 0:
            if T.number_of_nodes() == 1:
                raise AssertionError("isolated vertex left")  # cannot happen, see proof
            # take a deepest leaf u, its neighbour c becomes a centre with all its leaf neighbours
            ecc = nx.single_source_shortest_path_length(T, next(iter(T)))
            far = max(T, key=lambda x: ecc[x])
            if T.degree(far) == 0:
                raise AssertionError
            c = next(iter(T[far]))
            leaves = [x for x in T[c] if T.degree(x) == 1]
            # if removing c with its leaves would isolate another neighbour, take it too
            rest = [x for x in T[c] if T.degree(x) > 1]
            stars[c] = list(leaves)
            T.remove_nodes_from([c] + leaves)
            for x in rest:
                if x in T and T.degree(x) == 0:
                    stars[c].append(x)
                    T.remove_node(x)
    return stars


def construct(G, I):
    """Theorem 12: return (tree, coloring) for G with model I and minimum degree >= 2."""
    n = G.number_of_nodes()
    r = {v: I[v][1] for v in G}
    p = [min(G, key=lambda v: r[v])]
    while True:
        nxt = max(G[p[-1]], key=lambda v: r[v])
        if r[nxt] <= r[p[-1]]:
            break
        p.append(nxt)
    k = len(p)
    if k % 2 == 0:
        pk, q = p[-1], p[-2]
        if all(G.has_edge(y, q) for y in G[pk] if y != q):
            p = p[:-1]
    P = set(p)
    col = {v: ("B" if i % 2 == 0 else "W") for i, v in enumerate(p)}
    T = nx.Graph()
    T.add_nodes_from(G)
    T.add_edges_from(zip(p, p[1:]))
    X = [x for x in G if x not in P and all(col[u] == "B" for u in G[x] if u in P)]
    Xs = set(X)
    Z = {z for x in X for z in G[x] if z not in P and z not in Xs}
    H = G.subgraph(Xs | Z)
    for c, leaves in star_forest(H).items():
        par = next(u for u in G[c] if u in P and col[u] == "B")
        T.add_edge(c, par)
        col[c] = "W"
        for y in leaves:
            T.add_edge(c, y)
            col[y] = "B"
    for v in G:
        if v in P or v in Xs or v in Z:
            continue
        w = next(u for u in G[v] if u in P and col[u] == "W")
        T.add_edge(v, w)
        col[v] = "B"
    return T, col


def check(G, T, col):
    """Is T a spanning tree of G, properly colored by col, with no white leaf?"""
    if not (nx.is_tree(T) and set(T) == set(G) and all(G.has_edge(*e) for e in T.edges())):
        return "not a spanning tree"
    if any(col[a] == col[b] for a, b in T.edges()):
        return "coloring not proper"
    if any(T.degree(v) == 1 and col[v] == "W" for v in T):
        return "white leaf"
    return None


def random_model(n, rng, L):
    I = {}
    for v in range(n):
        a = rng.uniform(0, L)
        ln = rng.choice([rng.uniform(0.02, 0.4), rng.uniform(0.02, 0.4), rng.uniform(0.5, 3.0)])
        I[v] = (a, a + ln)
    return I


if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]))
    trials = int(sys.argv[2])
    done = fails = 0
    while done < trials:
        n = rng.randint(3, 40)
        I = random_model(n, rng, n * rng.choice([0.2, 0.4, 0.7]))
        G = graph_from_model(I)
        if not nx.is_connected(G) or min(d for _, d in G.degree()) < 2:
            continue
        done += 1
        T, col = construct(G, I)
        err = check(G, T, col)
        if err:
            fails += 1
            if fails <= 3:
                print("FAIL", err, n, I)
    print("tested:", done, "failures:", fails)
