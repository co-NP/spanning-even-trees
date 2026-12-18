"""Sweep DP that tracks, per state, the minimum potential over all partial trees and over partial
trees that have violated the (K,U) caps.  Potentials: comps = sum_i #components(F_i);
cu = sum_i (#components + #unsatisfied whites).

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 5.3 (potentials S and D for narrow trees).

Usage: python3 potential.py N POTENTIAL K U
"""

import itertools, random, sys, subprocess
import networkx as nx
from sweep_dp import better
from sweep_exh import model
from set_solver import adjmasks, rado_feasible
from interval_scan import at_free


def run(I, pot, K, U):
    order = sorted(I, key=lambda v: I[v][0])
    r = {v: I[v][1] for v in I}
    INF = float("inf")
    states = {frozenset(): (0, INF)}  # state -> (best cost, best cost among violators)
    for v in order:
        lv = I[v][0]
        new = {}
        for st, (c0, c1) in states.items():
            comps = []
            dead = False
            for bB, bW, un in st:
                if bB is not None and r[bB] < lv:
                    bB = None
                if bW is not None and r[bW] < lv:
                    bW = None
                if any(r[w] < lv for w, d in un) or (bB is None and bW is None and not un):
                    dead = True
                    break
                comps.append((bB, bW, un))
            if dead:
                continue
            for col in ("B", "W"):
                opts = []
                for bB, bW, un in comps:
                    o = [None]
                    if col == "W":
                        if bB is not None:
                            o.append(("rep", bB))
                    else:
                        if bW is not None:
                            o.append(("rep", bW))
                        o += [("un", w, d) for w, d in un]
                    opts.append(o)
                for choice in itertools.product(*opts):
                    mB = v if col == "B" else None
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
                    if col == "W":
                        if deg >= 2:
                            mW = better(mW, v, r)
                        else:
                            mun.add((v, deg))
                    rest.append((mB, mW, frozenset(mun)))
                    if len(set(rest)) != len(rest):
                        continue
                    nc = len(rest)
                    nu = sum(len(x[2]) for x in rest)
                    add = {
                        "comps": nc,
                        "cu": nc + nu,
                        "lexC": 1000 * nc + nu,
                        "lexU": nc + 1000 * nu,
                    }[pot]
                    if K >= 0:
                        viol = nc > K or nu > U
                    else:  # property P1: two components with opposite-coloured active vertices
                        hasB = [x[0] is not None for x in rest]
                        hasW = [x[1] is not None or bool(x[2]) for x in rest]
                        viol = any(
                            hasB[a] and hasW[b] for a in range(nc) for b in range(nc) if a != b
                        )
                        if (
                            K == -2
                        ):  # P2: >= 2 components and some component has active vertices of both colours... (all-one-colour test)
                            viol = viol or (
                                nc >= 2 and any(hasB[a] and hasW[a] for a in range(nc))
                            )
                    key = frozenset(rest)
                    a0 = c0 + add
                    a1 = min(c1 + add, a0 if viol else INF)
                    if key in new:
                        b0, b1 = new[key]
                        new[key] = (min(a0, b0), min(a1, b1))
                    else:
                        new[key] = (a0, a1)
        states = new
    fin = [(c0, c1) for st, (c0, c1) in states.items() if len(st) == 1 and not next(iter(st))[2]]
    if not fin:
        return None
    return min(c for c, _ in fin), min(c for _, c in fin)


if __name__ == "__main__":
    n = int(sys.argv[1])
    pot = sys.argv[2]
    K, U = int(sys.argv[3]), int(sys.argv[4])
    out = subprocess.run(["geng", "-cTq", str(n)], capture_output=True, text=True).stdout.split()
    yes = bad = 0
    ex = []
    for g6 in out:
        G = nx.from_graph6_bytes(g6.encode())
        a, nn = adjmasks(G)
        if not at_free(a, nn):
            continue
        I = model(G)
        res = run(I, pot, K, U)
        if res is None:
            continue
        yes += 1
        if res[1] <= res[0]:
            bad += 1
            if len(ex) < 3:
                ex.append(g6)
    print(n, pot, (K, U), "yes", yes, "a minimizer violates caps:", bad, ex, flush=True)
