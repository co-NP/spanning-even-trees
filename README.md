# Spanning even trees in chordal and interval graphs: code and data

This repository contains the scripts and data behind the computations in the paper

> Shahid Hussain, *Spanning even trees in chordal and interval graphs*, 2026.

A spanning tree is *even* if every two of its leaves are joined by a path of even length. The scripts decide the existence of spanning even trees exactly on small graphs, test the polynomial tests and conjectures of the paper against these exact answers, and record the examples on which natural proof strategies fail.

## Requirements

- Python 3.9 or later with [NetworkX](https://networkx.org) 2.6 or later.
- `geng` from [nauty](https://pallini.di.uniroma1.it) 2.9 (on the `PATH`), which generates graphs up to isomorphism; the option `-T` gives chordal graphs.
- [PySAT](https://pysathq.github.io) (`pip install python-sat`) only for `spine_shape2.py` and `spine_depth.py`.

```
pip install -r requirements.txt
```

The computations in the paper were run with Python 3.9.6, NetworkX 2.6.3 and nauty 2.9.3 on an Apple M3 Pro laptop.

## Names of the tests

The code uses the working names of the tests; the paper uses descriptive names.

| Code | Paper | Meaning |
|------|-------|---------|
| `force()` in `propagate2.py` | forced coloring | rules R1 to R5 (Lemma 5) applied until nothing changes |
| `h2()` | | forced coloring consistent and condition N1 |
| `h3()` (H3) | FC, forced-coloring test | forced coloring consistent, N1 and N2 (Lemma 6) |
| `h4()` (H4) | FCP, probing test | FC with one level of probing |
| `hf()` (HF) | FE, forced-edge test | forced coloring consistent and forced edges form a forest (Lemma 8) |

The exact solver is `rado_feasible()` in `set_solver.py`. It enumerates the colorings allowed by rule R1 and checks each with the characterization of Lemma 2 (connectivity of the bichromatic graph and the Rado condition), by brute force. `python3 set_solver.py` validates it against direct enumeration of spanning trees on all connected graphs with 2 to 7 vertices.

## Where each result of the paper comes from

Every script starts with a docstring that names the part of the paper it supports and how to run it. The main entry points are:

| Paper | Scripts |
|-------|---------|
| Section 4, Table 1 (exhaustive chordal) | `chordal_scan.py`, `h3_n.py`, `nopend_scan.py`, `strengthen.py`, `leaf_test.py` |
| Section 4, the four FC failures with 11 vertices | `h3_scan_all.py`; results in `h3_chordal_11_all.json` |
| Section 4, random chordal graphs | `random_test.py` |
| Section 5.1, forced-edge test, Conjecture 3 | `interval_scan.py`, `interval_variants.py`, `forced_edges.py`, `random_interval.py` |
| Section 5.2, Lemma 11 and Theorem 12 | `interval_construct.py` |
| Section 5.3, exact sweep, Conjecture 4, Lemma 14, Proposition 15, Lemma 16 | `sweep_dp.py`, `sweep_exh.py`, `sweep_caps.py`, `sweep_big.py`, `sweep_adv.py`, `tie_test.py`, `potential.py` |
| Section 5.3, exchange moves for Conjecture 4 (note `narrow_exchange.tex`) | `narrow_exchange/` (see `narrow_exchange/README.md`) |
| Section 7, growth argument | `chordal_growth/` (see `chordal_growth/README.md`) |
| Section 8.1, toward Conjecture 3 | `catalog.py`, `catalog2.py`, `reductions.py`, `removable.py`, `twin_red.py`, `annotated*.py`, `ann_reduce.py`, `realize.py`, `rado_local.py`, `witness_props*.py`, `lobster_test.py`, `spine_*.py`, `sweep_tree.py` |
| Section 8.2, toward Conjecture 4 | `local_min.py`, `local_min_k.py`, `star_case.py`, `greedy_harness.py`, `greedy_try.py`, `fixed_col.py`, `lex_col.py` |

Run the scripts from the folder they are in, since they import each other and read their data files from the current folder. The scripts in `chordal_growth/` also import modules from the parent folder.

Examples:

```
python3 h3_scan_all.py 11 0 12          # part 0 of 12 of the scan of chordal graphs with 11 vertices
python3 h4.py 'J??CAAobN`?'             # the probing test on the graph of Example 7
python3 interval_construct.py 1 1000    # Theorem 12 on 1000 random models, seed 1
python3 sweep_caps.py 1 10 500          # caps of the sweep on 500 random yes-instances
```

All random experiments take the seed as their first argument or use a fixed seed (in some scripts the number of vertices), so every run can be repeated.

## Data files

Graphs are stored in graph6 format, interval models as Python dictionaries `vertex -> (left, right)`.

- `interval_no_N.txt`: all connected interval graphs with `N` vertices that have no spanning even tree.
- `h3_chordal_11_all.json`: the four connected chordal graphs with 11 vertices that pass FC and have no spanning even tree, with their forced colorings and the verdict of FCP. `h3_chordal_11.txt` is the earlier output that lists only three of them.
- `stuck*_N.txt`, `ann*.txt`: interval graphs left over by the deletion rules of Section 8.1.
- `rand*`, `rint*`, `sadv_*`, `sbig_*`, `sexh10.txt`, `spine2_*`, `interval_11.txt`: logs of the random and exhaustive runs reported in the paper.

## License

The code and data are released under the MIT License; see `LICENSE`.

## Contact

Shahid Hussain, IBA Karachi, shahidhussain@iba.edu.pk
