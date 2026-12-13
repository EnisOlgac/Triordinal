# Walking Along the Tree: Iteration and the Navigated Walk

*New in 3.2.0, in DTree 3.0, EulerTree and DTree 2.x (two lists), Python and C#.*

Nothing in the encoding is traversed. A traversal follows the links of a tree: at every branching it chooses a link, and it has to remember where to return (a stack, recursion, or a climb along the parent links). The encoding never does that. Q1 is built by insertion: each new vertex is placed at a point known in advance, relative to its parent and its siblings. A depth-first search would list the vertices in the same pre-order, but its order depends on the order in which each vertex's successors are taken, and it is not incremental: it has to run again after a change, and other incremental methods need a traversal to find where a new vertex goes. Q1 is never produced by a search. Moving along the tree is therefore an iteration: from position *i* to *i* + 1, or to *i* − 1, with nothing to choose and nothing to return to. This is what other representations cannot give: a tree with parent, child and sibling links has to traverse; pre/post numbers need a traversal to be computed and again after every change; and incremental methods need a traversal to find where a new vertex goes. DTree builds Q1 by insertion at points known in advance, so it only iterates.

At every step, two things are known:

- **Whether *i* and *i* + 1 are connected.** *i* + 1 is *i*'s first kid exactly when *i* reaches *i* + 1; otherwise *i* is a leaf and *i* + 1 begins the next branch of one of *i*'s ancestors.
- **For any vertex *j* of the tree, not only the neighbours, whether *i* reaches *j*.** In DTree 2.x this is two comparisons (*i* precedes *j* in Q1 and in Q2); in DTree 3.0 and EulerTree it is a comparison of *j* with the end of *i*'s block.

So the goal guides every step: at each position the walk knows whether the goal can still be reached from there. This is the navigated walk. The path from a vertex *u* to a target *t*, for example, consists of the positions between *u* and *t* in Q1 that reach *t*, each found by one test.

Blocks (a vertex's subtree, which is the stretch of Q1 the vertex reaches) are derived from these tests; they are not what the iteration works on. Q1 is built once and stays; nothing is copied and no chain is built, and each walk goes along Q1 anew.

The walker below offers this iteration, `next` and `prev`, and on top of it two shortcuts that use the tree's own links: `skip`, which moves past the rest of a vertex's subtree in one move, and `up`, which moves to the parent. They are conveniences, not part of the iteration.

## Why not a depth-first order

A depth-first search over the tree a→b, a→c, b→d, c→e lists a b d c e: each vertex's subtree follows it as a block, so positions tell what reaches what. Now two edges are added, b→e and then c→d, so that e and d can each be reached in two ways:

- After b→e, the search reaches e through b first. The order becomes a b d e c if e is taken as b's last successor, or a b e d c if it is taken as the first. Either way, e has left c's block, and c, which still reaches e, now comes after it.
- After c→d, nothing in the order moves, because d is still reached through b first. But c now reaches d and e, and both lie before it.

After two changes, the positions no longer tell what reaches what, and the order depends on where each new edge was put among the successors: the same graph has several depth-first orders, none of them the order of the graph. A depth-first order is not canonical under changes. Keeping it locally instead of searching again soon gives an order that no search would produce.

DTree avoids this by construction. Every vertex has one parent and is placed at a point known in advance, so Q1 is determined by the tree and each vertex's kid order, and every vertex's block stays contiguous. Vertices reached in several ways, and cycles, are the subject of DGraph, planned in this repository, which will build and update its encoding of such graphs without traversal as well.

## The walker

`tree.walk(start)` (C# `Walk(start)`) gives a walker standing at `start`, the root by default.

| C# | Python | |
|---|---|---|
| `Walk()`, `Walk(string)`, `Walk(DNode)` | `walk(start=None)` | a walker at the root or at `start` |
| `string? Next()` | `next()` | one step forward in Q1: into the first kid, or past the block if there is none |
| `string? Prev()` | `prev()` | one step backward in Q1 |
| `string? Skip()` | `skip()` | past the current vertex's whole block: its subtree is never visited |
| `string? Up()` | `up()` | to the parent; null (`None`) at the root, where the walker stays |
| `string? Node`, `DNode? Handle` | `node`, `handle` | where the walker stands; null before the first or after the last vertex |
| `foreach (var v in walker)` | `for v in walker` | the vertices from the walker's place to the end of Q1 |

For `skip`, the walker keeps the ends of the blocks it has entered: entering a block adds the end of the new one, which is known from the right sibling or from the parent's end; leaving a block drops it. `Next` and `Skip` therefore cost O(1) amortized along a walk, without climbing to a delimiter (DTree 3.0) and without passing closing cells (EulerTree, DTree 2.x). Where an end is not known yet (the first move of a walker put on a vertex, or after `Prev`), it is computed once from the tree. A walker stays valid while the tree changes, as long as the vertex it stands on is not deleted: it notices the change and computes the ends it needs again.

## The navigated search

`tree.search(start, holds, accept)` (C# `Search(start, holds, accept)`) iterates along Q1 from start to the end of start's block (start included) and yields, in Q1 order, the vertices where `accept` is true. Where `holds` is false for a vertex, the search does not stop at the vertices of its subtree and continues after it in one move. A vertex is visited exactly when `holds` is true for every vertex on its path from start. Both default to always true, which gives the blind walk.

The goal can be given in two ways:

- **As a constructed node:** `tree.search(holds=tree.vmax(goals))` in Python, `Search(tree.VMax(goals), accept)` in C#. A block is entered exactly when it contains a goal, its own vertex included. The goals are kept in Q1 order and the walk only moves forward, so one pointer follows the walk; with the end of the block known to the walker, each step costs O(1) amortized.
- **As a test on a vertex:** any function of a handle: the answers given so far in a decision tree, an attribute, `tree.can_reach(h, x)`. Its cost is added at every vertex visited. A test that looks up the end of a block in the tree itself (as `VMax.ReachesSome` does) brings back the climb that the walker avoids: on a comb of 20,000 vertices, 1.46 s against 5.9 ms with the constructed goal (DTree 3.0, Python).

## Choosing

The choice is the user's, and so is the responsibility for it. As a guide:

1. **Is there something to prune?** The navigated search pays off when the goal rules out branches: answers to questions in a decision tree, attributes shared within a hierarchy, a set of targets that lie together. If every vertex has to be looked at anyway, the tree is not what the task needs; iterate Q1 directly (`q1`, or the blind walk).
2. **Is the target known?** If the goal is a known vertex, walk its ancestry with the parent links (`path_to_root`, `up`): that is a lookup, not a search, and costs its depth. The navigated search is for goals that are conditions.
3. **Can the goal be given as a constructed node?** Then give it so: it is the cheapest form. A test on single vertices is the general form, at its own cost per vertex.
4. **Which variant?** All three walk and search alike. DTree 3.0 is the smallest and the fastest to build; a walker put on a deep vertex in a long chain computes its first end by climbing, once. EulerTree and DTree 2.x keep closing cells and so find any block's end in one step, at more memory per vertex. See the [README](../README.md#comparison-with-prior-art) for building, queries and memory.

## Measurements

`python -m triordinal.dtree.bench_walk` (`--quick` for a few seconds). A search from the root, in µs per search, Python 3.13, best of three. Navigated means with a constructed goal; the blind walk visits every vertex; the chained form copies Q1 into a list and picks the goals out.

The main case is a tree built on purpose, as a decision tree or a taxonomy is: every vertex of the first four levels has ten kids, 11,111 vertices. The goals: one path (one answer per level), a group (the 100 leaves that share two answers, at levels 1 and 3), and 10 scattered vertices.

| goals | variant | navigated | visited | blind walk | chained (Q1 copy) |
|---|---|---|---|---|---|
| path (1) | DTree 3.0 | 35 | 41 | 3,155 | 479 |
| group (100) | DTree 3.0 | 95 | 221 | 3,326 | 497 |
| scattered (10) | DTree 3.0 | 103 | 251 | 3,379 | 505 |
| path (1) | EulerTree | 32 | 41 | 3,404 | 519 |
| group (100) | EulerTree | 114 | 221 | 3,488 | 535 |
| scattered (10) | EulerTree | 113 | 251 | 3,446 | 542 |
| path (1) | DTree 2.x | 33 | 41 | 3,448 | 521 |
| group (100) | DTree 2.x | 128 | 221 | 3,477 | 552 |
| scattered (10) | DTree 2.x | 125 | 251 | 4,431 | 733 |

In a random tree of 20,000 vertices, 10 scattered goals: 218 to 267 µs navigated (382 visited) against 9,238 to 11,075 blind and 1,832 to 2,929 chained.

Limit cases, where there is nothing to prune (20,000 vertices, 10 scattered goals): in a comb (a spine with a leaf at every spine vertex) the navigated search visits 16,318 vertices in 5.9 to 7.5 ms, in a star all 20,000 in 6.2 to 6.4 ms; the blind walk takes 6.4 to 8.2 ms, the Q1 copy 1.2 to 2.0 ms. Here a tight copy loop wins by a constant factor; the guide's first point applies.

A single step, in µs: `next` along a walk 0.3 to 0.6 per vertex, `up` 0.2 to 1.5. `skip` from a walker just put on a vertex costs about 1 to 2 in the hierarchy, random and star trees; in the comb it includes computing that vertex's first end (98 to 285).

## Example

```python
from triordinal.dtree import DTree

t = DTree("Q")
t.insert("start", "indoor")
t.insert("start", "outdoor")
t.insert("indoor", "reading")
t.insert("indoor", "cooking")
t.insert("outdoor", "hiking")
t.insert("outdoor", "cycling")

# the walker: forward, past a block, up
w = t.walk()
w.next()          # 'indoor'
w.skip()          # 'outdoor': indoor's block is passed whole
w.next()          # 'hiking'
w.up()            # 'outdoor'

# the navigated search: only the blocks that contain a goal are entered
goals = ["cycling"]
list(t.search(holds=t.vmax(goals), accept=lambda h: h.name in goals))   # ['cycling']

# with a test: the answers so far exclude the indoor branch
ruled_out = {"indoor"}
list(t.search(holds=lambda h: h.name not in ruled_out))   # ['start', 'outdoor', 'hiking', 'cycling']
```
