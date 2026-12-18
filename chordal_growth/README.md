# Growth approach to Conjecture 1 (chordal, min degree >= 2)

Inspired by Ai, Ellingham, Gao, Huang, Liu, Shan, Spacapan, Yue (JGT 2026): grow a largest good tree by attaching pieces.

## Pieces (attachment rules for even trees)
- odd cycle: attachable through any vertex to a tree vertex of either color;
- single vertex z: only as a black leaf on a white tree vertex;
- edge zy: only with z white on a black tree vertex, y a black leaf.

## Reduction (proved)
Let G be connected chordal with min degree >= 2, S a proper subset with G[S] connected and having a spanning even tree, U = V - S, H = G[S], A(H) = vertices black in every spanning even tree of H.
1. If some z in U has a neighbor white in some even tree of H: S+z works.
2. If some z in U has a neighbor x in S and a neighbor y in U: x is black in some tree (else case 1), so S+z+y works (z white, y black leaf).
3. Otherwise ("stuck") U is independent and N(z) is contained in A(H) for every z in U. By chordality G[N(z)] is connected (shortest path argument), so N(z) contains an edge of H with both ends in A(H). A pendant vertex of H would have to have a U-neighbor z, whose connected neighborhood would put the pendant's (always white) neighbor in A(H): impossible. So H has min degree >= 2.

Hence: if (W) below holds for all smaller graphs, every connected chordal graph with min degree >= 2 has a spanning even tree (start from a triangle, grow by 1 or 2 vertices).

(W) In a connected chordal graph with min degree >= 2, the always-black vertices form an independent set.

## Computations
- growth.py: every feasible proper S extends by 1 vertex, rarely 2, never stuck (n <= 8).
- stuck.py: the stuck configuration never occurs (96,725 feasible S, n <= 8).
- wtest.py: (W) and the stronger (P) "every edge is bichromatic in some even tree" hold for all n <= 10 (52,000 graphs).
- qtest.py: two-constraint versions (e bichromatic and f with a white end, etc.) FAIL already on the diamond: the naive induction for (W) does not close.
- always_black.py: every always-black vertex is simplicial (n <= 9), almost always of degree 2.

## Open
Prove (W). Candidate route: (A) always-black => simplicial; then two adjacent always-black vertices would be simplicial twins with the same maximal clique; rule this out by an exchange.

## Session 2 findings
- fixed_growth.py: colour-preserving growth has dead ends (book graphs K2 + independent set: a starting colouring with one degree-2 vertex white). These starting colourings extend to no spanning even tree, so they do not contradict (W).
- ab_struct.py (n <= 9): every always-black vertex y is either of degree 2 with a twin (another vertex with the same two neighbors; 2,025 cases; counts are cumulative over n <= 9, 2,042 always-black vertices in total), or has degree > 2 and lies in a "crowded clique": a clique Q, y adjacent to all of Q, other vertices adjacent to pairs of Q, so that y white blackens Q and violates Rado (17 cases, first at n = 7, graph F?z\w).
- local_ab.py: forcing with v white + H3 detects every degree-2 always-black vertex, misses exactly the crowded-clique cases (R2 only fires at exactly two non-white neighbors).
- With the twin structure, the stuck case of the reduction closes in the degree-2 situation: if x1 has N(x1) = {a,b} and a twin, then an always-black neighbor x2 of x1 is a or b, which is not simplicial (it sees x1 and the twin), contradicting "always-black => simplicial".

## Remaining lemmas (both verified n <= 9 or 10)
(A*) In a connected chordal graph with min degree >= 2, every always-black vertex is simplicial.
(W-simp) Two adjacent simplicial vertices are not both always black.
(A*) + (W-simp) => (W) => Conjecture 1, first part (by the reduction).

## Partial proof of (W-simp) (proved)
Let x1, x2 be adjacent simplicial vertices, K = N[x1] = N[x2], P = simplicial vertices of K, S = K - P (nonempty unless G = K). G - P is connected.
(i) If G - P has a spanning even tree T0 in which some s in S is black: add x1 white with edges x1 s, x1 x2, and every other vertex of P as a black leaf on x1. This is a spanning even tree of G with x1 white.
(ii) If |P| >= 3 and T0 has some s in S white: add s - x2 - x1 - x3 with x2, x3 black, x1 white, other P as black leaves on x1.
Remaining: |P| = 2 and every even tree of G - P has S entirely white, or G - P has no even tree (G - P can have pendants: only vertices of S can lose degree). If s in S has degree 1 in G - P, s is a black leaf in every tree of G - P, so (i) applies whenever G - P is feasible. If G - P has min degree >= 2, (i) applies as soon as some vertex of S can be black, i.e. Conjecture 1 second part (B) for G - P.
So the natural joint induction is on (F) feasibility + (B) every vertex can be black + (A*); (A*) and the inductive step for (B) are the open parts.

## Session 3: credit at one vertex
(C1) For connected chordal H with min degree >= 2 and every vertex v, H + one pendant vertex at v has a spanning even tree ("v can be white with one unit of credit"). credit.py: holds for all n <= 9. Stronger than "v can be white" fails (diamond tips), but C1 holds there.
- Two pendants fail (adjacent supports; credit_ind.py: also nonadjacent supports joined by an induced path of odd length, first at n = 8, GCOe`W).
- k1test.py: (W) and (A*) FAIL on the class "min degree >= 2 plus one pendant" (triangle with a pendant: the two other triangle vertices are adjacent and always black). So the growth reduction does not lift to that class unchanged.

### Proved consequences of C1 (leaf clique C = P + S, P simplicial, S separator, G' = G - P)
(a) (F)(G) follows from C1(G', s) for any s in S when G' has min degree >= 2: take the tree of G' + pendant at s, s is white, delete the pendant and hang all of P on s as black leaves.
(b) C1(G, v) follows from C1(G', v) (choose a leaf clique with v not in P, possible when G is not complete) in every case except: |P| = 1 and S is entirely black in the tree. Cases: S has a white vertex -> P black leaves; |P| >= 2 and S has a black s -> p1 white hub on s with the rest of P as leaves; v in S -> S has a white vertex.
Gap: |P| = {x}, v outside S + x, every tree of G' + pendant(v) has S all black. This is the configuration of Lemma 21(b) of the note again, now with C1 available as a tool. Second gap: G - P may have min degree 1 (a vertex of S with one neighbor outside C).

## Session 4: where the C1 induction stands
- gapcheck.py / gapexchange.py (n <= 8): whenever some leaf clique C = P + S with v not in P keeps G - P at min degree >= 2, the step C1(G - P, v) -> C1(G, v) succeeds: some even tree of (G - P) + pendant(v) has a white vertex in S, or (|P| = {x}) has a white vertex of tree-degree >= 3 on the tree path between two vertices of S, so x enters white by an edge exchange. No failures. But the induction hypothesis only supplies SOME tree with v white, not the best one, so this is evidence, not a proof.
- gap2.py (n <= 10): graphs where no leaf clique keeps min degree >= 2 all have a cut vertex. Proof: in a 2-connected non-complete chordal graph every separator S has |S| >= 2, and every s in S has a neighbor in S and one outside C, so G - P keeps min degree >= 2 for every leaf clique.
- Cut vertex c, G = G1 + G2 glued at c: if c has >= 2 neighbors in each side, (F)(G) and C1(G, c) follow by gluing C1(G1, c) and C1(G2, c) (c white). C1(G, v) for v in G1 needs, when c is black in the tree of G1, a tree of G2 with c black: statement (B) "every vertex can be black" (Conjecture 1 second part). (B)(G, v) is equivalent to feasibility of G plus a pendant path v - q - r.
- Bridges (c with one neighbor in a side) also need (B).

Proof skeleton (joint induction on n for chordal, min degree >= 2): (F) feasible, (C1) credit at any vertex, (B) any vertex black.
  2-connected: leaf clique step; one gap = |P| = 1, S all black in the given tree, no white of degree >= 3 on S-paths.
  cut vertex: gluing with C1 and B.
Open: close the |P| = 1 gap (needs a way to choose the tree from the induction), and write out the (B) step and the bridge case.

## Session 5: repairing bad trees in the |P| = {x} step
Bad tree: even tree T of (G - x) + pendant(v), v white, S all black, no white of T-degree >= 3 on S-paths.
- badtrees.py (n <= 7): most bad trees are repaired by dropping 1 edge and recolouring 2 vertices; some need 2 edges or 4 recolourings.
- Move R (rotate a leaf), proved: if some s in S is a leaf of T on a white w (w has degree 2, else move E applies), and s' in S - s, then recolour s white and w black, drop w's other edge, add s s', hang x on s as a black leaf. Result is an even tree of G + pendant(v) with v white.
- badtrees2.py: R handles all bad trees for n <= 6; 705 remain at n = 7 (e.g. F?`vw: edge 56 with twins 1,2,3 and triangle 0,4,6; repair needs 6 white with all neighbours as black leaves).
- extremal.py: choose the tree from the induction by an extremal rule. At n = 7 (222 instances with bad trees) every tree with the MAXIMUM NUMBER OF LEAVES is good (white in S, or E, or R), and so is every tree with the MINIMUM NUMBER OF WHITE VERTICES; "max #white" and "min degree sum on S" fail. n = 8 running.
If this holds, the induction hypothesis can be taken as "a leaf-maximal (or white-minimal) tree with v white", and the gap reduces to: a bad leaf-maximal tree can be modified to gain a leaf.

## Session 6: leaf-gaining moves (leafgain.py, leafgain2.py, n = 7)
For bad trees, the nearest even tree (v white) with more leaves differs in 1 edge (696 of 705) or 2 edges (9).
Move S (slide), proved: let s in S have T-degree 2 and let u be a white T-neighbor of s that is adjacent in G to a black vertex b outside the component of T - su containing u. Then T - su + ub is an even tree with the same colours, s is a black leaf, and move R applies.
Slide + R repairs 700 of the 705 bad trees. The other 5 (graphs FCQvW, FCRvW, v = 3, x = 2, S = {5,6}) need a recolouring: the good tree makes 6 white with 0, 1, 2, 4 as black leaves.
Remaining for a proof: (1) show that a bad leaf-maximal tree always admits a slide or one further move; (2) the recolouring case; (3) confirm max-leaves at n = 8 (run started).
