# Exchange moves for the narrow tree conjecture

Scripts for the note `narrow_exchange.tex`, an attempt to prove Conjecture 4 of the paper (narrow trees) by choosing a spanning even tree that minimizes S, and then D.

Run everything from this folder; the scripts import modules from the parent folder.

| Script | What it does |
|--------|--------------|
| `common.py` | interval graphs, sweep order, admissible coloring, S, D, components and unsatisfied whites of a prefix |
| `moves.py` | the moves F1, W, B, P, Z, PF, Z2 (each checked to give a spanning even tree with smaller S); `python3 moves.py N [RES/MOD]` reports the trees with 3 components at some step that admit no move |
| `pareto.py` | checks that S-minimizers have <= 2 components, that (S,D)-minimizers are (2,2)-narrow, and that Pareto-minimal component profiles have entries <= 2 |
| `at_first.py`, `steprule.py`, `where.py`, `casebreak.py`, `blackcase.py` | at which step the moves apply (first or last step with 3 components, and so on) |
| `rand_models.py` | the same checks on random interval models, many models per graph |
| `explore1.py`, `explore2.py`, `show.py`, `residue_check.py` | exploration: smallest improving exchanges, printing a tree and its improvements, re-testing stored residue |

Names in the code and in the note: F1 = swap (Lemma 1), W = white singleton (Lemma 2), B = black leaf (Lemma 3), Z and Z2 = center swap for a leaf and in general (Lemma 4), P and PF = path flip with k = 1 and in general (Lemma 5).

Results (one interval model per graph, from a clique path):

- n <= 7: every tree with 3 components at some step admits a move at the first step with 3 components.
- n = 8: all 368,223 trees with 3 components at some step admit a move (`out2/`).
- S-minimizers have <= 2 components, (S,D)-minimizers are (2,2)-narrow, Pareto-minimal profiles are <= 2, for n <= 8 (`pareto8.txt`).
- Random models (300 with 7 vertices): all 41,309 trees with 3 components at some step admit a move, but no fixed step works (26 fail at the first, 20 at the last step with 3 components); see `out/rand7_*.txt`.
