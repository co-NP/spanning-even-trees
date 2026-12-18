# Exchange moves for the narrow tree conjecture

Scripts for the note `narrow_exchange.tex`, an attempt to prove Conjecture 4 of the paper (narrow trees) by choosing a spanning even tree that minimizes S, and then D.

Run everything from this folder; the scripts import modules from the parent folder.

| Script | What it does |
|--------|--------------|
| `common.py` | interval graphs, sweep order, admissible coloring, S, D, components and unsatisfied whites of a prefix |
| `moves.py` | the moves F1, W, B, P, Z, PF, Z2, PO (each checked to give a spanning even tree with smaller S); `python3 moves.py N [RES/MOD]` reports the trees with 3 components at some step that admit no move |
| `pareto.py` | checks that S-minimizers have <= 2 components, that (S,D)-minimizers are (2,2)-narrow, and that Pareto-minimal component profiles have entries <= 2 |
| `at_first.py`, `steprule.py`, `where.py`, `casebreak.py`, `blackcase.py` | at which step the moves apply (first or last step with 3 components, and so on) |
| `steps_check.py` | first step i with 3 components: checks that a move applies at step i-1 or i when v_i is white (Theorem 9 of the note), and at step i-1, i or i+1 in general |
| `trace_steps.py`, `trace_black.py`, `black_features.py`, `black_b1.py` | the same questions on random models, and the structure of the black case |
| `rand_A.py` | statements (A) and (B) on random models with more vertices |
| `rand_complete.py` | completeness of the moves on random models with more vertices |
| `b_explore.py`, `dmoves.py` | statement (B): S-minimal trees with 3 unsatisfied white vertices, and the recoloring move (DW) that keeps S and lowers D |
| `b_proof_check.py` | runs the proof of Theorem (B) of the note, with its choice of w, t, w', on every case |
| `b_random.py` | the same on random models |
| `rand_models.py` | the same checks on random interval models, many models per graph |
| `explore1.py`, `explore2.py`, `show.py`, `residue_check.py` | exploration: smallest improving exchanges, printing a tree and its improvements, re-testing stored residue |

Names in the code and in the note: F1 = swap (Lemma 1), W = white singleton (Lemma 2), B = black leaf (Lemma 3), Z and Z2 = center swap for a leaf and in general (Lemma 4), P and PF = path flip with k = 1 and in general (Lemma 5), PO = pull-out (Lemma 6).

Results (one interval model per graph, from a clique path):

- n <= 7: every tree with 3 components at some step admits a move at the first step with 3 components.
- n = 8: all 368,223 trees with 3 components at some step admit a move (`out2/`).
- S-minimizers have <= 2 components, (S,D)-minimizers are (2,2)-narrow, Pareto-minimal profiles are <= 2, for n <= 8 (`pareto8.txt`).
- Random models (300 with 7 vertices): all 41,309 trees with 3 components at some step admit a move, but no fixed step works (26 fail at the first, 20 at the last step with 3 components); see `out/rand7_*.txt`.
- First step i with 3 components (`steps_check.py`, `out3/steps8_*.txt`): for all trees with n <= 8, a move applies at step i or i-1 when v_i is white (proved in the note), and at step i-1, i or i+1 in general.
- Beyond n = 8 the moves are not complete: the note gives an 11-vertex tree that needs the pull-out, and 9 random models with 10 vertices give 4 trees with no move (`out3/complete10_26.txt`); none of these trees minimizes S.
- (A) and (B) hold on random models with 9, 10 and 11 vertices (360, 128 and 20 models; `out3/A*.txt`).
- (B): in every S-minimal tree checked (all graphs with n <= 8, random models with 9 and 10 vertices; `out4/`), the three unsatisfied white vertices at the first step with three of them lie in one component, and then the recoloring move lowers D (proved in the note). So (B) reduces to this statement about S-minimal trees.
