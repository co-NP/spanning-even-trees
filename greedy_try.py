"""Run six greedy rules (color preference and tie-breaking by right endpoint)
on the sweep for every interval yes-instance with n vertices, and count failures.

Part of the code for the paper "Spanning even trees in chordal and interval
graphs" by Shahid Hussain (IBA Karachi), https://github.com/co-NP/spanning-even-trees.

Paper: Section 8.2 (greedy rules fail).

Usage: python3 greedy_try.py N
"""

import sys, collections
import networkx as nx
from greedy_harness import run_rule, interval_yes
from sweep_exh import model
from propagate2 import force


def score(ns, r, tie):
    nc = len(ns)
    nu = sum(len(x[2]) for x in ns)
    # urgency: sum of r of unsatisfied whites (prefer leaving late-ending ones unsatisfied)
    urg = sum(r[w] for x in ns for w, d in x[2])
    return (nc, nu, -urg if tie == "late" else urg)


def make_rule(color_mode, tie):
    def rule(comps, v, r, cand, ctx):
        f = ctx["col"].get(v)
        pool = [m for m in cand if f is None or m[0] == f] or cand
        if f is None and color_mode in ("B", "W"):
            pool = [m for m in pool if m[0] == color_mode] or pool
        return min(pool, key=lambda m: score(m[2], r, tie))

    return rule


if __name__ == "__main__":
    n = int(sys.argv[1])
    rules = {(cm, t): make_rule(cm, t) for cm in ("B", "W", "free") for t in ("late", "early")}
    fails = collections.Counter()
    tot = 0
    ex = {}
    for g6, G in interval_yes(n):
        I = model(G)
        col = force(G)
        tot += 1
        for k, rule in rules.items():
            res = run_rule(I, rule, {"col": col})
            if res is not True and res is not None:
                fails[k] += 1
                ex.setdefault(k, (g6, res[:4]))
    print(n, "yes", tot, dict(fails))
    for k in rules:
        print("  ", k, ex.get(k))
