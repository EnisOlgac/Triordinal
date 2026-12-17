# Changelog

All versions are archived on Zenodo, each with its own DOI: Triordinal from 2.0.0 under doi:10.5281/zenodo.23760809, DTree 1.0.0 to 1.8.0 under doi:10.5281/zenodo.23395710.

## 3.3.0 (2026-12-17)

All packages move to 3.3.0; `triordinal-dtree` 3.3.0 needs `triordinal-dlist` 3.3.0. DList's code is unchanged.

**Index-style iteration.** New in DTree 3.0, EulerTree and DTree 2.x, Python and C#: `next(v, qq=1)` and `prev(v, qq=1)` (C# `Next(v, qq = 1)`, `Prev(v, qq = 1)`, with names or handles): the vertex after or before `v` in the projection Q1, or None (null) at the end, O(1); a tree itself has no absolute ranking, so next and previous are taken in a projection of it, not in the tree (Enis Olgac). Any number of such indices can be held at once, so tree operations are written as loops with `i`, `j`, `k`, as over an array (Enis Olgac: new users should be able to code tree operations in a navigated framework like index loops). The optional `qq` selects the list, as in DGraph: 2 steps along Q2 in the two-list DTree; DTree 3.0 and EulerTree keep only Q1 and raise `ValueError` (C# `ArgumentException`). Also `is_left_of(a, b, qq=1)` and `is_right_of(a, b, qq=1)` (C# `IsLeftOf`, `IsRightOf`): *a* before (after) *b* in Q1 or, with `qq=2`, in Q2, the comparison of two positions, the basic operation of DList, now on the trees. Tests: `python/dtree/tests/test_next_prev.py`, C# `NextPrevTests.cs`.

**Documentation: iteration, not traversal.** DTree uses no traversal, neither at creation, nor at an update, nor in retrieval (Enis Olgac).

- The README, [`docs/walking.md`](docs/walking.md) and [`docs/one-and-two-lists.md`](docs/one-and-two-lists.md) now state what the walk is: nothing in the encoding is traversed. `Q1` is built by insertion at points known in advance; a depth-first search lists the vertices in pre-order too, but its order depends on the order of each vertex's successors and it is not incremental, and other incremental methods need a traversal to find where a new vertex goes. Moving along the tree is an iteration from position *i* to *i* + 1 or *i* − 1, knowing at each step whether *i* and *i* + 1 are connected and, for any vertex of the tree, whether it can be reached from *i*; the goal guides every step, with no branching to choose and no way back to remember (Enis Olgac). The README's Positions section now says what a position is in DTree and DList: relative, not absolute (Enis Olgac); the number a cell carries, whose comparison with another gives the order of the cells, not its place in the sequence, which could be found only by counting and is never needed. This is what sets DTree apart: a linked tree has to traverse, pre/post numbers need a traversal to be computed and again after every change, and incremental methods need a traversal to find where a new vertex goes. Blocks are derived from these tests, not what the iteration works on; the walker's `skip` and `up` are described as shortcuts on top of the iteration. The section heading "Blind and navigated traversal" becomes "Blind and navigated iteration". `docs/walking.md` gains a section "Tree operations as loops": the leaves, the subtree and the next branch, the path to a target, and two indices running side by side, each written with `next` and a reachability test.

## 3.2.0

**Walking along the tree.** All packages move to 3.2.0; `triordinal-dtree` 3.2.0 needs `triordinal-dlist` 3.2.0.

- New in DTree 3.0, EulerTree and DTree 2.x, Python and C#: `walk(start)` (C# `Walk`), a cursor on Q1 that the user moves: `next`, `prev`, `skip` (past a whole block), `up`; and `search(start, holds, accept)`, the navigated walk that enters a vertex's block only if the goal may lie in it and skips every other block whole. Q1 is built once and stays; a walk is an iteration on it, not a chain rebuilt for each question (Enis Olgac: being able to iterate along the tree while keeping the eyes on the goal is, next to containment, the feature that sets the encoding apart).
- The walker carries the ends of the blocks it has entered, so `next` and `skip` cost O(1) amortized along a walk, without climbing to a delimiter (DTree 3.0) or passing closing cells (EulerTree, DTree 2.x). A goal given as a constructed node (`search(holds=tree.vmax(goals))`, C# `Search(tree.VMax(goals))`) is followed with one pointer, O(1) amortized per step. A first version recomputed block ends at every step and lost to a plain walk on deep trees; Enis Olgac insisted that the advantage must show in the complexity.
- DList: a count of structural changes (`changes`, internal in C#), so that a walker notices when the tree changed and computes the ends it needs again. No change to positions or to the public API.
- New benchmark `python -m triordinal.dtree.bench_walk`: the moves, and searches from the root, navigated against a walk over every vertex and a copy of Q1. Its main case is a tree built on purpose (ten kids per vertex over four levels), as decision trees are; random trees, combs and stars are kept for comparison (Enis Olgac: a random tree is not the fair object of comparison). In the hierarchy, Python: one path 35 µs (41 vertices visited) against 3,155 µs blind and 479 µs for the copy.
- New page [`docs/walking.md`](docs/walking.md): the API, guidance on choosing (is there something to prune; is the target known; the goal as a constructed node; the variant), measurements. The choice is the user's.
- Tests: every move against Q1, `subtree`, `get_parent` and `can_reach`, long random sequences of moves, the search with a test, with a constructed goal and with a set of kept vertices against a brute force, after changes, and a walker used after the tree changed; Python and C# (`WalkerTests.cs`).

## 3.1.0

**The DTree Explorer joins Triordinal.** All packages move to 3.1.0; DList and DTree are unchanged.

- The Explorer moved from its own repository (EnisOlgac/DTree-Explorer, published as `dtree-explorer` up to 1.3.3) to `python/explorer`, at Enis Olgac's request, so that it appears next to DList and DTree. On PyPI it is now `triordinal-dtree-explorer`, with the version number of Triordinal; the import name `dtree_explorer` and the command `dtree-explorer` stay. Its history up to 1.4.0 is in [`python/explorer/CHANGELOG.md`](python/explorer/CHANGELOG.md).
- It is built from the repository's own DList and DTree and its `examples/`, so the page always matches the library of the same commit; the page installs exactly that version of `triordinal-dtree` in the browser.
- New in the Explorer (prepared as 1.4.0): DTree 3.0 is the default encoding. View 3 shows Q1 as stored and below each node the cell before which its block ends (its delimiter); picking two nodes names the step of the query cascade that decides; the plane uses Q2 read from the children right to left, which DTree 3.0 does not store. DTree 2.x and EulerTree stay as choices.
- `publish.yml` publishes `triordinal-dtree-explorer` after DList and DTree (GitHub environment `pypi-explorer`) and attaches the page to the release as `DTree-Explorer.html`; `build.yml` runs the Explorer's tests.


**DTree 3.0: one projection, the structure in the vertices.** Design by Enis Olgac (November 2026); implemented in Python and C# with Claude, tested and measured in C# by Enis Olgac. Not compatible with 2.x. All packages move to 3.0.0; `triordinal-dtree` 3.0.0 needs `triordinal-dlist` 3.0.0 (DList itself is unchanged).

- A vertex keeps its parent, its kids list (read left to right from one end, right to left from the other), its handle in its parent's kids list, and its cell in Q1, the pre-order. There is no second projection (`Q2`) and there are no closing cells.
- The block of a vertex in Q1 ends before its delimiter: its right sibling, or, for a last kid, its parent's delimiter. `can_reach` decides "v lies in u's block" as a cascade of local steps (Enis Olgac: the query can be decided locally): v is not after u; u has no kids; u's right sibling; u's last kid (if it is a leaf, its next cell is the delimiter); only then the delimiter is looked for. In random and reading-order trees, 2 to 3 queries in 100 reach that last step.
- Vertical runs: a sequence of only kids is treated as one unit, its members sharing an object that knows the run's top, so the last step crosses it at once (Enis Olgac, from his earlier work on control-flow analysis: a sequence is one vertex until it branches). A run is cut where a vertex gets a second kid and joined where a vertex is left with one kid; only the shorter part gets a new run object, and a run of one vertex needs none (proposed by Claude after an eager version made the review pattern slow: 1,042 µs per round in Python).
- Insertion: `insert` (last kid), new `insert_first` (first kid, directly after the parent), `insert_before`, `insert_after`; the end of a block is read from the siblings, not stored. Only appending a last kid looks for the delimiter.
- Constructed nodes (`vmin`, `vmax`, `umin`, `umax`) are built for the query at hand, as Enis Olgac conceived them: the members sorted by their position in Q1 and, for `umin` and `umax`, their delimiters. `add`, `discard`, `may_reach_some` and `may_be_reached_by_some` are gone; build a new one after the tree changes.
- API, Python and C#: removed are `Q2`/`q2`, the `Q1` and `Q2` views (`Projection`; `q1` / `Q1` is now a plain list), strict mode (a name that is not in the tree always raises `KeyError` / `KeyNotFoundException`), `next_in_q1`, `subtree_last`, `root_to_path`, `path`, `same_subtree`, `source`, `sink`, the list-level checks and the edge log. New: `insert_first`, `children`, `subtree`, `climb_steps`, `run_steps`.
- DTree 2.x moved unchanged to `triordinal.dtree.two_lists` (C# `DirectedTrees.TwoLists`, folder `TwoLists/`), with its tests; EulerTree derives from it as before. Both are kept for comparison. The WPF viewer uses DTree 2.x, which keeps both lists to draw.
- New benchmark `python -m triordinal.dtree.bench3` / `-- bench3`: DTree 3.0 against DTree 2.x and EulerTree, all through node handles (in C# at Enis Olgac's request, since DGraph will work by cell access as well). C#, 100,000 nodes, Enis Olgac's NUC: building 0.37 to 0.81 µs per insertion against 0.60 to 2.80; queries 60 to 90 ns, as fast as the others; 285 / 279 bytes per node (random tree / chain) against 383 / 458 (EulerTree) and 523 / 630 (DTree 2.x); the review pattern 1.81 µs per round against 3.14 and 3.45. Behind only when kids are appended under the middle of a long chain (0.55 against 0.13 µs per insertion), where the first kid cuts the run in half.
- Tests: DTree 3.0 against a brute-force model (random insertions of all four kinds, deletes, subtree deletes and moves, both kinds of position, deep trees), including every vertical run and all four constructed nodes; every example file gives the same Q1 and reachability as DTree 2.x. C#: 207 tests, 0 failures (Enis Olgac's NUC).
- Docs: README, `docs/API.md` and both package READMEs describe 3.0; `docs/one-and-two-lists.md` has a section on the way to 3.0.

## 2.4.2

Documentation only; no code changes. All packages move to 2.4.2.

- New page [`docs/one-and-two-lists.md`](docs/one-and-two-lists.md): how `DTree`'s two lists differ from `EulerTree`'s one list (containment and topology, where the next branch begins, navigated traversal, why `DTree` keeps closing cells); linked from the README and from both package READMEs.
- README: "What DTree's two lists are" replaces "What DTree's second projection is for."
- Python 3.10 or later (`requires-python = ">=3.10"`): Python 3.9 is past its end of life and no longer tested in CI. With Python 3.9, pip keeps installing 2.4.1.

## 2.4.1

DList code cleared after a review; no position changes, and Python and C# still renumber at the same moments. All packages move to 2.4.1; `triordinal-dtree` 2.4.1 needs `triordinal-dlist` 2.4.1.

- `cut_block` / `CutBlock` checks that `last` follows `first` before anything is unlinked and raises `ValueError` / `ArgumentException` otherwise, leaving the list as it was. Before, the walk ran past SINK and failed with an `AttributeError` / `NullReferenceException`.
- C# only, without any change in behavior: `Less` and `Precedes` use the one comparison `Lt` instead of repeating its first test, and a pasted block no longer allocates a small array for its bounds check.

Tests: a block given in the wrong order is rejected and the list stays intact (Python and C#).

## 2.4.0

DList, in Python and C#: a single cell can be moved directly after or before another cell (`_move_cell_after` / `_move_cell_before`; C# `MoveCellAfter` / `MoveCellBefore`, internal like the other cell-level operations and visible to DTree and DGraph). The cell keeps its identity and its name stays registered; only its own position is recomputed, as for an insertion (a mediant, or a local renumbering when it cannot be stored). The markers cannot be moved, nothing can follow SINK or precede SOURCE, and moving a cell to where it already is changes nothing. Needed by DGraph, whose insertion moves vertices cell by cell; DTree does not use it. All packages move to 2.4.0; `triordinal-dtree` 2.4.0 needs `triordinal-dlist` 2.4.0.

Tests: random single-cell moves against a plain list, with rational and integer positions, an unnamed cell among them; no-ops, moves next to the markers, and the rejected cases.

## 2.3.0

DList changes, in Python and C#; DTree and EulerTree get them through DList. All packages move to 2.3.0; `triordinal-dtree` 2.3.0 needs `triordinal-dlist` 2.3.0.

**Renumbering only when needed.** Rational positions are renumbered only when a new mediant cannot be stored, its denominator or the size of its numerator exceeding 2⁶¹; before, C# renumbered at denominators above 2⁴⁰ and Python above 2⁶⁴, although the new position was valid. Integer positions already worked this way. Raised by Enis Olgac ("why do you rebalance before it's needed?"). Both languages now use the same bounds, those of C#'s 64-bit numbers, and the same renumbered fractions k/2²⁰ (Python used k/2³²), so they renumber at the same moments and give the same positions; a C# test checks positions computed by the Python reference.

**Moving a subtree places it as one block** (`cut_n_paste` / `CutNPaste`, and every caller of the list's cell-level paste). Proposed by Claude and chosen by Enis Olgac, who added the shift. The cut block keeps its inner links, so pasting it links its two ends only, and its names stay registered. Then:
- integer positions: if the block's span (`]u − u`, Enis Olgac's idea) fits into the gap at its new place, the whole block is shifted to the middle of the gap and keeps its spacing; otherwise, if the gap has a free label for every cell, the block is spread evenly over it; otherwise a region around it is relabeled;
- rational positions: the j-th of m cells gets (a + jc)/(b + jd) between a/b and c/d, the mediants that linking the cells one after another gives, checked at once; if they cannot be stored, a region around the block is renumbered. Weighted mediants, which mix both ends evenly, were tried and renumbered more often (measured by Claude);
- a block that fits is counted in the new `paste_count` / `PasteCount`, not as a renumbering.

New benchmark section **moving subtrees** (`python -m triordinal.dtree.bench --moves`, `-- bench moves`; also part of a full run): a random tree, then 20,000 random subtrees moved to random new parents, legal moves chosen with the tree's own `can_reach`, only `cut_n_paste` timed; renumberings, positions renumbered per move and fitted pastes, for DTree and EulerTree with both kinds of position. Proposed by Claude; runnable on its own at Enis Olgac's request.

Measured by Claude in Python on its Linux workspace with that section, against 2.2.0 on the same machine (Q1 / Q2):

| tree, positions | nodes | 2.2.0: µs per move, renumberings | 2.3.0: µs per move, renumberings |
|---|---:|---:|---:|
| DTree, integer | 10,000 | 54.3, 99,819 / 102,886 | 34.0, 511 / 388 |
| DTree, integer | 100,000 | 25.3, 37,980 / 36,729 | 24.5, 385 / 182 |
| DTree, rational | 10,000 | 44.0, 113 / 98 | 38.2, 120 / 126 |
| DTree, rational | 100,000 | 20.7, 4 / 3 | 22.6, 30 / 24 |
| EulerTree, integer | 10,000 | 23.2, 99,819 | 13.1, 511 |
| EulerTree, rational | 100,000 | 10.6, 4 | 11.6, 30 |

With rational positions, the larger tree renumbers somewhat more than before because Python's bound fell from 2⁶⁴ to 2⁶¹ and renumbered fractions are coarser (k/2²⁰ instead of k/2³²); the moves themselves fit as before. Building trees of 100,000 nodes with rational positions: chain 3,389 renumberings per list instead of 4,346, top-down comb 101 instead of 129, alternating 3,554 instead of 2,940 (Python's bound fell from 2⁶⁴ to 2⁶¹); integer positions unchanged. Measured by Enis Olgac on his NUC (C#, .NET 9): C# now renumbers exactly as Python, with the same counts. Its bound rose from 2⁴⁰ to 2⁶¹, so rational positions renumber about half as often as with 2.2.0 when building trees of 100,000 nodes: chain 3,389 per list instead of 6,895, alternating 3,554 / 3,562 instead of 4,760 / 4,760, the Euler tour of `--prior-art` on the alternating tree 4,375 instead of 5,713; integer positions unchanged; build times about the same. Moves (`-- bench moves`, 20,000 moves): DTree 13.3 µs per move with rational and 10.3 µs with integer positions on 10,000 nodes, 15.7 and 17.2 µs on 100,000; EulerTree 5.3 and 5.1 µs, 9.5 and 8.3 µs; integer positions renumbered 381 / 416 times on 10,000 nodes, and about 98% of the moved blocks fitted their gap. Tests: 199 tests, 78,587,801 checks, 0 failures.

Tests: block moves against a plain list, shift, even spread and renumbering of a block, the chain of mediants, renumbering exactly when a mediant cannot be stored, many subtree moves in every tree variant, and (C#) the same positions as the Python reference.

## 2.2.0

**EulerTree: the tree on one list** (Python and C#). `from triordinal.dtree.euler import EulerTree`; in C#, `Triordinal.DTree.Euler.EulerTree` in the package `Triordinal.DTree` (names chosen by Enis Olgac). An EulerTree keeps DTree's Q1 alone, with the closing cells of 2.1.0: the subtree of *u* is the block from *u* to its closing cell (*u* alone for a leaf), and *u* reaches *v* exactly when *v*'s cell lies strictly inside *u*'s block, two comparisons as in DTree. This is the classical parenthesis (Euler-tour) encoding, maintained on DTree's list; leaves need no closing cell. It shares DTree's code, so the whole API comes along: names or handles, `insert` / `insert_after` / `insert_before`, `delete`, `delete_subtree`, `cut_n_paste`, strict mode, and the constructed nodes `VMin`, `VMax`, `UMin`, `UMax`, which in one list use the end of each member's block in place of its Q2 position (insertions keep the order of block ends, so they stay valid). `Q2` and `q2` do not exist. Decided by Enis Olgac after the comparison with prior art below: DTree stays as it is, and the one-list variant is offered next to it.

**Integer positions** (Python and C#). `DList(name, positions="integer")` / `new DList(name, Positions.Integer)`, and the same option for `DTree` and `EulerTree` (`positions="integer"`, `Positions.Integer`): a new position is the midpoint of its neighbors' labels in [0, 2⁶²], as in classical order maintenance; when no integer is left between them, the smallest surrounding region with enough room is relabeled evenly, with the same density rule as rational positions. Rational positions remain the default. The choice of position is the user's (Enis Olgac).

**Comparison with prior art** (requested by Enis Olgac). New benchmark sections (`python -m triordinal.dtree.bench --prior-art` and `--euler`; `-- bench prior-art` and `-- bench euler`) and the page [`docs/prior-art.md`](docs/prior-art.md). Contenders, implemented as fairly as DTree itself (`prior_art.py`, `PriorArt.cs`): the Euler tour on one list with rational, integer, double and decimal positions; decimal positions also with the rule of Enis Olgac's original `List.cs` (half the gap rounded at its most significant digit), and that rule for integers and doubles as well; pre/post numbers recomputed lazily; and the parent walk. Measured by Enis Olgac on his NUC (C#): the Euler tour is faster than DTree's two lists and needs less memory; integer positions are the fastest in time, rational positions renumber least in every pattern; decimal positions are the slowest, and the most-significant-digit rule saves renumbering only where a gap is filled from alternating sides. The comparisons, the README's new wording and the measurements in Python are Claude's; the C# measurements are Enis Olgac's.

**README: what is new, restated.** For trees, the encoding itself is classical (the Euler tour holds the same information as Q1 and Q2); the constructed nodes and rational positions are the author's ideas, rational labels as such being known (Amagasa et al., 2003; Tropashko, 2005); independent orders matter for graphs, where each order has a block structure of its own and the same vertex may have a different anchor in each Q (Enis Olgac's wording).

Tests: the whole DTree suite once more for DTree with integer positions and for EulerTree with rational and integer positions (Python 162 tests in `test_variants.py`; C# every tree test for each variant), DList with integer positions, and every contender against brute force.

## 2.1.0

The remaining points of Onur Safi's review of DTree 1.8.0, in Python and C#. All packages move to 2.1.0; `triordinal-dtree` 2.1.0 needs `triordinal-dlist` 2.1.0.

**Closing cells: the end of a subtree without a search.** A node with children now has a closing cell in each list, an unnamed cell directly after the last cell of its subtree: the parent's delimiter of the paper, made a real cell as the review proposed. A new child goes directly before its parent's closing cell in `Q1` and directly after the parent in `Q2`; `insert_after` and `insert_before` use the closing cell of the sibling; `delete_subtree` and `cut_n_paste` cut the block from a node to its closing cell. None of them walks down a path any more, and the validated hint of 1.6.0, its walk budget (`DTree.Budget` in C#) and its path compression are gone. A closing cell is created with a node's first child and removed with its last one. Reachability is unchanged: it compares the cells of nodes only.
- The review's patterns, measured by Claude on its Linux workspace (Python 3.13; 300 rounds, against 2.0.0 on the same machine): extending a deep branch at the bottom and then adding a child near its top took 824 µs per round at depth 2,000 and 3,356 µs at depth 8,000; now 6.7 and 6.2 µs. `insert_before` on a first child took 21 and 76 µs at these depths; now 2.3 and 2.2 µs.
- Measured by Enis Olgac on his NUC (C#, .NET 9, `-- bench review`, 1,000 operations each): the bottom-and-top pattern takes 3.3, 11.2 and 7.6 µs per round (two insertions) at depths 5,000, 20,000 and 80,000, and `InsertBefore` on a first child 0.80, 0.75 and 0.79 µs, flat in the depth; for 1.8.0 the review reported, on its own machine, 58 µs per insertion at depth 5,000 and 274 µs at 20,000. The variation of the first pattern comes from the local renumbering of the deep chain.
- The cost: a deep chain now nests every new node into the gap between its parent and the parent's closing cell, which makes denominators grow as with alternating insertions, so chains are renumbered locally at regular intervals of depth (Python: 4,346 renumberings in each list for a chain of 100,000 nodes, 16 positions moved per insertion; before: none). Building that chain took 0.30 s with 2.0.0 and about 1 s now; random trees and stars build within 10% of their former time, the top-down comb within 20%. `next_in_q1` / `NextInQ1` passes over the closing cells of the subtrees that end after a node (O(1) amortized over a walk through `Q1`), and `subtree_last` / `SubtreeLast` steps back over them, in O(length of the path of last children below the node).
- Closing cells exist only for nodes with children. Memory per node, measured with `tracemalloc` (Python, 100,000 nodes): 640 → 801 bytes for a random tree, 603 → 836 bytes for a chain. C# on the NUC (`GC.GetTotalMemory`, measured by Enis Olgac): 554 bytes per node for a random tree, 661 for a chain.

**No partial state after an error.** Every operation checks its arguments before it changes anything, so an operation that raises leaves the tree as it was. `insert("A", "A")` on an empty tree used to leave `A` behind as the root; C# `Insert("a", null)` did the same, and a new node was registered before it was linked. Node names must be non-empty strings other than the markers (Python: `TypeError` for a name that is not a string, `ValueError` for an empty one; C#: `ArgumentNullException`, `ArgumentException`). `add_line` / `AddLine` still adds the children of a line one by one: if one is rejected, those before it remain.

**`Q1` and `Q2` read-only.** `t.Q1` and `t.Q2` are now views of class `Projection` (Python and C#): the nodes in list order with the list-level checks of `DList` (`is_left_of`, `precedes`, `index`, `next`, `prev`, `to_list`, renumbering counters, ...), but no method that changes the list. Before, `t.Q1.Remove("a")` in C# left the tree inconsistent. Closing cells are not shown.

**Strict mode.** `DTree(tree_id, strict=True)` / `new DTree(treeId, strict: true)`: queries about nodes—`can_reach`, `can_not_reach`, `is_ancestor`, `is_descendant`, `is_root` and the queries of constructed nodes—raise for a name that is not in the tree or a handle of a removed node, instead of answering `False`, so a misspelled name no longer hides behind "not reachable". Python raises `KeyError`; C# `KeyNotFoundException` for names and `ArgumentException` for handles. `contains` and `same_subtree` never raise. `from_file` / `FromFile` take the same option. The default is unchanged.

**Python and C# agree** (Python being the reference unless noted):
- Constructed nodes keep their members as nodes in Python too, as C# did: a member that was deleted stays out of the set, even if a new node with the same name is inserted later (before, Python counted the new node as a member). The review found C#'s behavior the more consistent one.
- `FromFile` in C# raises `ArgumentException` for a line without `:`, `>` or `<`, like Python, instead of skipping it.
- `IsRoot(null)` in C# is `false` on an empty tree, like Python.
- The README states the renumbering parameters of both languages: Python renumbers when a denominator would exceed 64 bits, with fractions k/2³²; C# when a denominator would exceed 2⁴⁰ or a numerator 2⁶¹, with fractions k/2²⁰.
- C#: the comment on `DNode.Kids` says "children in Q1 order" (since 1.8.0 a child can be inserted anywhere among its siblings).

**DList.** A list can hold unnamed cells: they have a position but no name, and iteration, `next`/`prev` and all lookups by name pass over them; `len(q)` counts the named cells. Cell-level operations for the node handles of DTree and DGraph register a name only after its cell is linked. `cut_block` / `CutBlock` no longer accept the markers.

**Tests and benchmarks.** New tests in both languages: the full cell sequence of both lists (closing cells included) against an Euler-tour reference after every step of the random tests; the review's patterns (a deep branch extended at the bottom with children added near its top, `insert_before` on deep first children, deep moves and subtree deletions, many siblings); failing operations of every kind, each checked to leave the tree unchanged cell by cell; the read-only views; strict mode; reused names in constructed nodes; `FromFile` with a bad line; `IsRoot` on an empty tree. The benchmarks gain a section on the review's patterns (`python -m triordinal.dtree.bench --review`, `-- bench review`), including two that remain linear and are shown as such: operations among many siblings, which still find a node's place in the list of children, and constructed nodes, which are recomputed after any deletion or move in the tree; and the memory per node.

## 2.0.0

**Triordinal continues DTree.** The code of DTree 1.8.0 moves to this repository, split into packages so that DGraph can join later without depending on DTree:

| Package | Python | NuGet | Depends on |
|---|---|---|---|
| DList: the list with rational positions | `triordinal-dlist`, `from triordinal.dlist import DList` | `Triordinal.DList`, namespace `Triordinal` | nothing |
| DTree | `triordinal-dtree`, `from triordinal.dtree import DTree` | `Triordinal.DTree`, namespace `DirectedTrees` | DList |

- The previous Python import name `dtree` clashed with an unrelated package on PyPI (dtree 0.2.3, a decision-tree library from 2014); `triordinal.dtree` does not.
- DTree and the future DGraph share only DList; neither depends on the other, so each can carry its own license. DList and DTree are MIT.
- C#: a list cell refers to its owning node as `object` instead of `DNode`, so DList knows nothing of DTree. Projects `csharp/Triordinal.DList`, `csharp/Triordinal.DTree`, `csharp/Triordinal.DTree.Tests`; the benchmark runs as `python -m triordinal.dtree.bench`.
- Python 3.9 or later (CI tests 3.9, 3.12 and 3.13).

**Fixes in DList** (reported in Onur Safi's review of DTree 1.8.0; the import name clash was also pointed out by Sinan Emiroğlu):
- C#: 64-bit numerators could overflow. A numerator grows with value times denominator, and values grow with every insertion at an end of the list, deletions never shrinking them; after 6 million insertions at the end, inserting into one gap overflowed, left the cell linked at a wrong position, and the list unsorted. Now a region is also renumbered when a numerator would exceed 2^61, so no mediant can overflow, and a cell is linked only after its position is computed. Python's integers never overflowed.
- Both languages: the markers SOURCE and SINK can no longer be inserted, moved or removed as names (`insert_before("]", "a")` used to unlink SINK and break the list); this raises `ValueError` / `ArgumentException`.

Apart from these fixes the API is unchanged; only the import, package and project names change. Versions 1.0.0 to 1.8.0 remain in [EnisOlgac/DTree](https://github.com/EnisOlgac/DTree), archived on Zenodo (doi:10.5281/zenodo.23395710), and on PyPI as `dtree-encoding` and NuGet as `DTree.Encoding`.

## 1.8.0

**Inserting siblings at a chosen place** (Python and C#). `insert_after(sibling, child)` / `InsertAfter` puts the new node directly after an existing sibling, `insert_before(sibling, child)` / `InsertBefore` directly before it, with the same parent. Until now a new node always became the last child. Both are two local list insertions, like `insert`: in Q1 after the end of the sibling's subtree (or directly before the sibling), in Q2 directly before the sibling (or after the end of its subtree there). No other node moves, and constructed nodes stay valid. Inserting before a first child walks down the first children in Q2 to find the end of its subtree.

The description format of the `.csx` files gets two new operators, `s > c1; c2` and `s < c1; c2`, next to `p: c1; c2` (suggested by Enis Olgac). `add_line(line)` / `AddLine` applies one such line; `from_file` / `FromFile` and the Tree.View viewer use it.

## 1.7.0

**Removing members from a constructed node** (Python and C#). `discard(node)` / `Discard(node)` takes a node out of the set again, and `node in s` / `Contains(node)` tests membership. If the removed node held the minimal (or maximal) position in Q1 or Q2, the remaining members are scanned for the new one, O(k); `UMin` also rebuilds its list of topmost members when one of them is removed. With this, the collapsed nodes of a tree view can be kept as one `UMin` across expand and collapse. Listed as an open point by Enis Olgac.

**Tree views.** Two methods for showing a tree with collapsed nodes: `UMin.covering(v)` / `Covering(v)` returns the topmost member of the set that reaches `v`, O(log k)—with the collapsed nodes as a `UMin`, the visible row that contains `v`—and `next_in_q1(node)` / `NextInQ1(node)` returns the next node in Q1, the display order. `discard` now finds the member by binary search.

**The parent walk's home ground.** New page [`docs/parent-walk.md`](docs/parent-walk.md): the parent walk answers bottom-up questions (Enis Olgac's observation), at a cost that depends on the depth of the tree, not its size. It wins on shallow trees with as many writes as reads, and cannot answer top-down or order questions. The benchmarks now show this directly:
- dynamic updates with 1 and with 10 queries per insertion;
- static pre/post numbers at depths 100 and 1,000;
- a tree-view use case, in which every step inserts a leaf or collapses or expands a node, then finds the visible row of a random node and lists the next 20 visible rows, against a classical model with parent, child and sibling links.

Each dynamic measurement is the best of three runs, which removes the warm-up effect from the first row. Requested by Enis Olgac after reviewing the 1.7.0 benchmark reports.

Measured by Enis Olgac on his NUC (tables in `docs/parent-walk.md`): in the tree view, the classical model wins up to depth 100; from depth 1,000 on, `DTree` is ahead, by 36× at depth 10,000 in Python and 46× at depth 100,000 in C#. With ten queries per insertion, `DTree` leads the parent walk by up to 137× in Python (depth 10,000) and 458× in C# (depth 100,000).

**Benchmarks in the Python package.** `python -m dtree.bench` runs the full benchmark after `pip install dtree-encoding`, without a clone of the repository, and writes the report to `benchmarks/python/` in the current directory; inside a clone it still goes to the repository root. `python/benchmarks/bench.py` is now a thin wrapper around it. Suggested by Enis Olgac: users should be able to measure on their own machines.

- Benchmarks write a Markdown report for every run: `benchmarks/python/` and `benchmarks/csharp/` at the repository root, file name from date and time (e.g. `2026-10-17_14-18.md`; no colons, as Windows does not allow them in file names). The header records the DTree, Python or .NET version, the operating system, the processor and the command; `--note "…"` adds a remark such as the machine's state, `--no-save` skips the report. Suggested by Enis Olgac.
- The C# benchmarks now print numbers in the invariant format (10,000 and 0.013), like the Python ones, whatever the system's language settings.

## 1.6.0

**Node handles in Python.** As in C# since 1.3.0, `insert` returns a `DNode` handle, `get_node(name)` and `try_get_node(name)` give the handle of an existing node, and every method accepts a handle wherever it accepts a name (including the and/or queries). A handle refers directly to the node's positions in Q1 and Q2, so `can_reach` on handles is two position comparisons without any lookup by name; the idea of using addresses as ids comes from Enis Olgac's original implementation, and placing the positions on the vertices was his suggestion. Internally, parents and children are now kept as direct references, so queries by name also got faster (two dictionary lookups instead of six). The name-based API is unchanged.

**End of a subtree without the worst case** (Python and C#). A new child goes after the last node of its parent's subtree in Q1; that node was found by walking down the last children, which is O(depth) per insertion in adversarial shapes. Now a short walk (8 steps) handles ordinary trees as before, and beyond it the end remembered last time is reused when it validates in O(1) with DTree's own order (it lies in the subtree and its Q1 successor does not); otherwise the walk continues with path compression. Stale hints are detected, never used, so ancestors need no update when a subtree grows—the recursive update of delimiters that Enis Olgac had observed in earlier designs is avoided. Enis asked for a middle way between computing the end and storing it; the validated hint is Claude's design, chosen after measuring three variants (see the design notes). New public method `subtree_last(node)` / `SubtreeLast(node)`. The benchmarks gain a "top-down comb" shape (a chain of 3,000, then new leaves under the spine nodes from the top down), where the plain walk needs 4.5 million steps for 30,000 nodes.

**Wording.** "Set queries" are now called **and/or queries on the topology**, which says what they ask: whether a vertex reaches all (and) or some (or) of a set of vertices, or is reached by all or some of them. `docs/set-queries.md` moved to [`docs/and-or-queries.md`](docs/and-or-queries.md); the old file remains as a pointer. The term *topology* now appears in the first sentence of the README, the package descriptions on PyPI and NuGet, and their keywords (wording by Enis Olgac).

Tests: handles, and/or queries with handles, the top-down comb, and random sequences of inserts mixed with deletes and moves checked against the brute-force reference, once with the normal budget and once with the hint used on every insertion.

Measured on Enis Olgac's NUC (`bench.py`, `-- bench`), compared with the 1.4.1 runs on the same machine:

| | 1.4.1 | 1.6.0 |
| --- | ---: | ---: |
| Python `can_reach`, random tree of 100,000 nodes, by name | 1.4 µs | 0.9 µs |
| Python `can_reach`, by handle | — | 0.5 µs |
| C# `CanReach`, by name / by handle | 0.19 / 0.05 µs | 0.18 / 0.05 µs |
| Python, building the top-down comb of 100,000 nodes | — | 0.23 s (random: 0.34 s, chain: 0.43 s) |
| C#, building the top-down comb of 100,000 nodes | — | 0.18 s (random: 0.24 s, chain: 0.17 s) |
| Python dynamic step (insert + query, handles), depth 1,000 / 10,000 | 3.4 / 3.9 µs | 2.6 / 2.9 µs |

The top-down comb now builds as fast as the ordinary shapes; with the plain walk it would take about 4.5 million walk steps (3,000²/2 in its first round). In C#, which already had handles, the other figures are unchanged within measurement noise, as expected: the hint only matters in shapes like the comb. Two values in the Python run stand out as one-off disturbances (dynamic step at depth 100: 7.4 µs; static-numbers table, 1,000 nodes: 24 ms for DTree); the tables in `docs/and-or-queries.md` are from 1.4.1 and labeled so.

## 1.5.0

**Packages.** DTree is now installable from the package managers; the library itself is unchanged.

- Python: `pip install dtree-encoding` (PyPI), imported as `dtree`.
- C#: `dotnet add package DTree.Encoding` (NuGet), namespace `DirectedTrees`.
- The names carry the subject of the paper, the encoding of the topology. A new workflow (`.github/workflows/publish.yml`) tests, builds and uploads both packages whenever a GitHub release is published, next to the Zenodo archive; it checks that the package versions match the release tag.
- README: installation section and package badges; the Python README doubles as the PyPI page, the new `csharp/DTree.Core/README.md` as the NuGet page.

## 1.4.1

Documentation and benchmarks only; the library is unchanged.

- New benchmark for the dynamic case, insertions and queries alternating (`bench.py --dynamic`, `-- bench dynamic`): DTree against the parent walk over increasing depth, and against static pre/post numbers recomputed after each insertion. On Enis Olgac's NUC (C#, 100,000 nodes, one query per insertion; other processes running, so absolute times are indicative), a step costs DTree 1.6–1.9 µs at every depth; the parent walk takes 0.13 µs at depth 10 and 83 µs at depth 100,000. Static numbers need 2.5 s for 20,000 nodes, against 11 ms for DTree, and grow quadratically. Full tables: [`docs/set-queries.md`](docs/set-queries.md).
- [`docs/set-queries.md`](docs/set-queries.md): the simpler exact way of comparing with each element of a set (suggested by Enis Olgac), a paragraph on dynamic approaches in the literature (link-cut and Euler-tour trees, dynamic LCA, order maintenance), and the general applicability of DTree as the frame for the measurements.

## 1.4.0

**Set queries with constructed nodes** (Python and C#). A constructed node stands for a node set S: the minimum or maximum of each index over S, separately in Q1 and Q2; the two values usually belong to two different members. VMin and VMax take S as the target of reachability, UMin and UMax as the source. The idea and the names VMin and VMax are Enis Olgac's, from his presentation "Topology and Structure of Directed Graphs - Inducing a Subgraph" (ResearchGate, 2021); the naming by role with UMin and UMax is his as well. This release brings them to the tree library.

- `vmin(S).reaches_all(u)` / `VMin(S).ReachesAll(u)`: exact in O(1).
- `vmax(S).reaches_some(u)` / `VMax(S).ReachesSome(u)`: exact in O(log k); `may_reach_some` / `MayReachSome` is the O(1) filter (a node left of VMax may still reach no member).
- `umax(S).reached_by_all(v)` / `UMax(S).ReachedByAll(v)`: exact in O(1).
- `umin(S).reached_by_some(v)` / `UMin(S).ReachedBySome(v)`: exact in O(log k); `may_be_reached_by_some` / `MayBeReachedBySome` is the O(1) filter.
- The two exact "some" tests were added by Claude. `reaches_some` uses the contiguity of subtrees in Q1: the first member after u in Q1 is reached exactly when any member is. `reached_by_some` keeps the topmost members (no ancestor in S) in Q1 order; their subtrees are disjoint, so only the last one before v in Q1 needs testing.
- A constructed node stores its members, not positions. Insertions and renumbering keep the order of existing nodes, so it stays valid while the tree grows; after a deletion or a move it is recomputed on its next use.
- Tests check every answer against brute force, including counterexamples for both filters, nested members, and random sequences of inserts, deletes and moves.
- Benchmarks (Python and C#) compare with the parent walk of a classical tree, by tree depth and for all four set questions. On a tree of 100,000 nodes and depth 10,000, with a set of 1,000 nodes (Enis Olgac's NUC, C#):

| question | DTree | parent walk | factor |
| --- | ---: | ---: | ---: |
| u reaches v | 0.050 µs | 17.1 µs | 344× |
| u reaches all of S | 0.028 µs | 48.6 µs | 1,745× |
| u reaches some of S | 0.209 µs | 17,018 µs | 81,448× |
| all of S reach v | 0.029 µs | 63.9 µs | 2,173× |
| some of S reach v | 0.126 µs | 56.7 µs | 450× |

  DTree's times do not depend on depth; on shallow trees (depth 10) the parent walk is as fast or faster. Full tables for Python and C#: [`docs/set-queries.md`](docs/set-queries.md).

## 1.3.0

**Node handles in C#** (`DTree.Core`): `Insert` now returns a `DNode` handle, and every operation also accepts handles (`Insert(DNode, string)`, `CanReach(DNode, DNode)`, `Delete`, `DeleteSubtree`, `CutNPaste`, `IsRoot`, `IsLeaf`, `Depth`, …; `GetNode(name)` and `TryGetNode` give the handle of a named node). A handle refers directly to the node's positions in Q1 and Q2, so a reachability test on handles is two position comparisons with no lookup by name. Inside `DTree`, parents and children are kept as direct references, too; names are only looked up where a method receives a name. The idea of using addresses as ids comes from Enis Olgac's original implementation. Handles of deleted nodes, or of another tree, are rejected or reported as unreachable. The name-based API is unchanged.

Reachability on a random tree of 100,000 nodes, 1,000,000 queries (`dotnet run --project csharp/DTree.Tests -c Release -- bench 10000 100000`, same Windows PC as for 1.2.0):

| `CanReach` per call | 1.2.0 | 1.3.0 |
| --- | ---: | ---: |
| C#, with names | 0.369 µs | 0.181 µs |
| C#, with node handles | — | 0.085 µs |
| Python 1.2.0 / 1.3.0, with names (for comparison) | 1.4 µs | 1.4 µs |

With names, `CanReach` now does two dictionary lookups instead of six; with handles it does none, which makes it about 4× faster than in 1.2.0 and about 16× faster than the Python implementation. Building trees takes as long as in 1.2.0 (random tree of 100,000 nodes: 0.24 s), since every new node is still registered by name; renumbering counts are unchanged.

## 1.2.0

**C# implementation** (`csharp/DTree.Core`): a port of the Python 1.1.0 implementation with the same API in C# naming and the same rational (mediant) positions, stored as 64-bit numerator/denominator pairs and compared with 128-bit products. A test program (`csharp/DTree.Tests`) mirrors the Python test suite and includes the benchmark (`-- bench`). The automatic checks now also run the C# tests.

**Viewer on the new library:** the WPF viewer (`csharp/Tree.View`) now uses `DTree.Core` instead of the prototype. Invalid lines in a `.csx` file are reported and skipped instead of stopping the program. `DTree.Core` and `DTree.Tests` are part of `csharp/DTree.sln`. The original prototype (`src/Tree`) has been removed from the repository; it remains available in releases 1.0.0 and 1.1.0 and their Zenodo archives.

**Folder renamed:** the C# code moved from `src/` to `csharp/`.

**Title** aligned with the paper: "DTree—Topology and Structure of Directed Trees: An Incremental Encoding".

**Benchmark, Python and C#** (`python python/benchmarks/bench.py 10000 100000` and `dotnet run --project csharp/DTree.Tests -c Release -- bench 10000 100000`, trees of 100,000 nodes, both on the same Windows PC with Python 3.14.2 and .NET 9.0.21):

| shape | build time Python [s] | build time C# [s] | factor | renumberings Q1 / Q2, Python | renumberings Q1 / Q2, C# | positions moved per insertion, Python / C# |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| random | 0.45 | 0.235 | 1.9× | 0 / 0 | 0 / 0 | 0 / 0 |
| chain | 0.25 | 0.189 | 1.3× | 0 / 0 | 0 / 0 | 0 / 0 |
| star (root) | 0.21 | 0.107 | 2.0× | 0 / 0 | 0 / 0 | 0 / 0 |
| star (inner node) | 0.37 | 0.127 | 2.9× | 0 / 0 | 0 / 0 | 0 / 0 |
| alternating (worst case) | 0.56 | 0.294 | 1.9× | 0 / 2,172 | 0 / 3,447 | 3.83 / 4.44 |

| query on a random tree of 100,000 nodes | Python | C# | factor |
| --- | ---: | ---: | ---: |
| `can_reach` / `CanReach`, per call | 1.4 µs | 0.37 µs | 3.8× |

Both implementations renumber identically except in the alternating worst case: C# stores positions as 64-bit numerator/denominator pairs and therefore renumbers somewhat earlier (denominators up to 2^40, renumbered regions use k/2^20) than Python with its unbounded integers (2^64 and k/2^32). The C# figures match those predicted by running the Python implementation with the C# limits. Building a tree is dominated by dictionary lookups on node names in both languages, so C# gains less there than on reachability queries, which compare positions directly.

## 1.1.0

**Rational positions in `DList`** (Python). Positions in Q1 and Q2 are now fractions. A new node gets the mediant (a+c)/(b+d) of its two neighbors, so inserting normally moves no other node. Rational positions were Enis Olgac's idea; the mediant construction, the fallback renumbering and the measurements were done with Claude (Anthropic).

Benchmark (`python benchmarks/bench.py 10000 100000`, trees of 100,000 nodes, same machine):

| shape | renumberings Q1 / Q2, 1.0.0 | renumberings Q1 / Q2, 1.1.0 | positions moved per insertion, 1.0.0 → 1.1.0 |
| --- | ---: | ---: | ---: |
| random | 0 / 0 | 0 / 0 | 0 → 0 |
| chain | 0 / 0 | 0 / 0 | 0 → 0 |
| star (root) | 0 / 13,764 | 0 / 0 | 5.53 → 0 |
| star (inner node) | 13,035 / 13,763 | 0 / 0 | 10.78 → 0 |
| alternating (worst case) | 0 / 13,072 | 0 / 2,172 | 5.84 → 3.83 |

Largest numerator or denominator at 100,000 nodes: 17–18 bits for chains and stars, 35 bits for random trees, 60 bits for the alternating worst case. `can_reach` costs about the same (2.5 → 2.7 µs per call; two multiplications instead of one integer comparison).

Other changes since 1.0.0:

- `DList.index(v)` returns a `Fraction` (SOURCE and SINK: −∞ and +∞).
- `python/benchmarks/bench.py`, with an alternating worst-case shape, and the counters `DList.renumber_count` and `DList.renumber_moved`.
- New tests: stars without renumbering, the alternating worst case, and 20,000 random list operations against a plain Python list.
- README: Zenodo DOIs, paper reference, background on positions.

## 1.0.0

First public release: Python implementation (insert, delete, delete_subtree, cut_n_paste, queries), C# prototype with WPF viewer, API reference.
