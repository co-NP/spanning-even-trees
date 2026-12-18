"""Forward/backward capped sweep; test greedy rules against the set of good states.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.2 (greedy rules for the sweep).

Usage: imported by greedy_try.py, fixed_col.py and lex_col.py
"""

import itertools, sys, random, subprocess
import networkx as nx
from sweep_dp import better
from sweep_exh import model
from set_solver import adjmasks, rado_feasible
from interval_scan import at_free
from propagate2 import force


def expire(st, lv, r):
    comps = []
    for bB, bW, un in st:
        if bB is not None and r[bB] < lv:
            bB = None
        if bW is not None and r[bW] < lv:
            bW = None
        if any(r[w] < lv for w, d in un) or (bB is None and bW is None and not un):
            return None
        comps.append((bB, bW, un))
    return comps


def moves(comps, v, r, K=2, U=2, fixed=None):
    """yield (colour, choice, new_state)"""
    for c in ("B", "W"):
        if fixed is not None and fixed[v] != c:
            continue
        opts = []
        for bB, bW, un in comps:
            o = [None]
            if c == "W":
                if bB is not None:
                    o.append(("rep", bB))
            else:
                if bW is not None:
                    o.append(("rep", bW))
                o += [("un", w, d) for w, d in sorted(un)]
            opts.append(o)
        for choice in itertools.product(*opts):
            mB = v if c == "B" else None
            mW = None
            mun = set()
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
                mB = better(mB, bB, r)
                mW = better(mW, bW, r)
                mun |= un
            if c == "W":
                if deg >= 2:
                    mW = better(mW, v, r)
                else:
                    mun.add((v, deg))
            rest.append((mB, mW, frozenset(mun)))
            if len(set(rest)) != len(rest):
                continue
            if len(rest) > K or sum(len(x[2]) for x in rest) > U:
                continue
            yield c, choice, frozenset(rest)


def good_states(I, fixed=None):
    order = sorted(I, key=lambda v: (I[v][0], v))
    r = {v: I[v][1] for v in I}
    layers = [{frozenset()}]
    trans = []
    for v in order:
        nxt = set()
        tr = {}
        for st in layers[-1]:
            comps = expire(st, I[v][0], r)
            if comps is None:
                continue
            for c, ch, ns in moves(comps, v, r, fixed=fixed):
                nxt.add(ns)
                tr.setdefault(st, set()).add(ns)
        layers.append(nxt)
        trans.append(tr)
    good = [set() for _ in layers]
    good[-1] = {st for st in layers[-1] if len(st) == 1 and not next(iter(st))[2]}
    for k in range(len(order) - 1, -1, -1):
        good[k] = {st for st in layers[k] if trans[k].get(st, set()) & good[k + 1]}
    return order, r, good


def run_rule(I, rule, ctx):
    order, r, good = good_states(I)
    if not good[0]:
        return None  # not a yes-instance (for the caps)
    st = frozenset()
    for k, v in enumerate(order):
        comps = expire(st, I[v][0], r)
        cand = list(moves(comps, v, r))
        c, ch, ns = rule(comps, v, r, cand, ctx)
        if ns not in good[k + 1]:
            return (k, v, c, ch, comps)
        st = ns
    return True


def interval_yes(n):
    out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
    for g6 in out:
        G = nx.from_graph6_bytes(g6.encode())
        a, nn = adjmasks(G)
        if at_free(a, nn) and rado_feasible(a, nn):
            yield g6, G
