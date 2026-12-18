"""Exact sweep for Spanning Even Tree on an interval model.
Vertices are processed by left endpoint; a new vertex is adjacent to all active vertices.
Component summary: (bestB, bestW, unsat) where bestB/bestW are the active black / satisfied
white (degree >= 2) vertices with the largest right endpoint, and unsat is a frozenset of
(white vertex, degree) with degree 0 or 1.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.3, Lemma 14 (exact sweep) and the (k,u)-restricted program.

Usage: python3 sweep_dp.py NMAX TRIALS   (random check against the exact solver)
"""

import itertools, random, sys
import networkx as nx
from interval_construct import graph_from_model
from set_solver import adjmasks, rado_feasible


def better(a, b, r):
    """Of the vertices a and b (either may be None), the one with the larger right endpoint."""
    if a is None:
        return b
    if b is None:
        return a
    return a if r[a] > r[b] else b


def solve(I, stats=None, K=None, U=None):
    """Sweep of Lemma 14 over the model I; K, U cap components and unsatisfied whites."""
    order = sorted(I, key=lambda v: I[v][0])
    r = {v: I[v][1] for v in I}
    states = {frozenset()}
    for idx, v in enumerate(order):
        lv = I[v][0]
        new_states = set()
        for st in states:
            # expire vertices with r < lv
            comps = []
            dead = False
            for bB, bW, un in st:
                if bB is not None and r[bB] < lv:
                    bB = None
                if bW is not None and r[bW] < lv:
                    bW = None
                if any(r[w] < lv for w, d in un):
                    dead = True
                    break
                if bB is None and bW is None and not un:
                    dead = True
                    break
                comps.append((bB, bW, un))
            if dead:
                continue
            # targets per component for a white v (blacks) and for a black v (whites)
            for c in ("B", "W"):
                opts = []
                for bB, bW, un in comps:
                    o = [None]
                    if c == "W":
                        if bB is not None:
                            o.append(("rep", bB))
                    else:
                        if bW is not None:
                            o.append(("rep", bW))
                        for w, d in un:
                            o.append(("un", w, d))
                    opts.append(o)
                # join v to at most one summary vertex of each component
                for choice in itertools.product(*opts):
                    merged_B = v if c == "B" else None
                    merged_W = None
                    merged_un = set()
                    deg = 0
                    rest = []
                    for comp, ch in zip(comps, choice):
                        if ch is None:
                            rest.append(comp)
                            continue
                        deg += 1
                        bB, bW, un = comp
                        un = set(un)
                        if ch[0] == "un":
                            w, d = ch[1], ch[2]
                            un.discard((w, d))
                            if d + 1 >= 2:
                                bW = better(bW, w, r)
                            else:
                                un.add((w, d + 1))
                        merged_B = better(merged_B, bB, r)
                        merged_W = better(merged_W, bW, r)
                        merged_un |= un
                    if c == "W":
                        if deg >= 2:
                            merged_W = better(merged_W, v, r)
                        else:
                            merged_un.add((v, deg))
                    rest.append((merged_B, merged_W, frozenset(merged_un)))
                    if K is not None and len(rest) > K:
                        continue
                    if U is not None and sum(len(x[2]) for x in rest) > U:
                        continue
                    # components are disjoint, so two equal summaries cannot occur;
                    # such a tuple is dropped
                    new_states.add(frozenset(rest) if len(set(rest)) == len(rest) else None)
        new_states.discard(None)
        states = new_states
        if stats is not None:
            stats.append(len(states))
        if not states:
            return False
    # accept: one component and no unsatisfied white vertex
    return any(len(st) == 1 and not next(iter(st))[2] for st in states)


def rand_model(rng, n):
    """Random interval model with n intervals of mixed lengths."""
    I = {}
    for v in range(n):
        a = rng.uniform(0, n * 0.6)
        ln = rng.choice([rng.uniform(0.02, 0.3), rng.uniform(0.02, 0.3), rng.uniform(0.5, 3.0)])
        I[v] = (a, a + ln)
    return I


if __name__ == "__main__":
    rng = random.Random(1)
    bad = tot = 0
    mx = 0
    while tot < int(sys.argv[2]):
        n = rng.randint(3, int(sys.argv[1]))
        I = rand_model(rng, n)
        G = graph_from_model(I)
        if not nx.is_connected(G):
            continue
        tot += 1
        a, nn = adjmasks(nx.convert_node_labels_to_integers(G))
        st = []
        s = solve(I, st)
        e = bool(rado_feasible(a, nn))
        mx = max([mx] + st)
        if s != e:
            bad += 1
            print("MISMATCH", s, e, I)
    print("tested", tot, "mismatches", bad, "max states", mx)
