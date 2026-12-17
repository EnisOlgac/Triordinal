# Walking Along Q1: Iteration and the Navigated Walk

*New in 3.2.0, in DTree 3.0, EulerTree and DTree 2.x (two lists), Python and C#; `next`, `prev`, `is_left_of` and `is_right_of` with `qq` new in 3.3.0.*

Nothing in the encoding is traversed. A traversal follows the links of a tree: at every branching it chooses a link, and it has to remember where to return (a stack, recursion, or a climb along the parent links). The encoding never does that.

Q1 is not produced by a search. A depth-first search also gives a pre-order, but it is generated from the links in one run, with the order of each vertex's successors chosen by whoever runs it, and it ranks the vertices by their place in the sequence of that run. Inserting a vertex at a fixed place in such an order changes the rank of every vertex after it, and where the position lies depends on the subtree before it, which only a traversal finds. So after a change the order has to be generated again or patched; patched twice, its ranks are no longer what a new search would give, and the order stops being canonical.

Q1 is built by insertion instead: each new vertex is placed when it is inserted, at a point known in advance relative to its parent and its siblings, with a position between its neighbours' positions, and no other vertex's position changes. A position is relative, the number a cell carries, not an absolute place in the sequence ([Positions](../README.md#positions)): the order of two positions is the order of the vertices, and a vertex's place in the sequence is never needed; it could be found only by counting from the beginning. Q1 is determined by the tree and each vertex's kid order.

No traversal is needed, neither at creation, nor at an update, nor in retrieval: building and changing Q1 places vertices at points known in advance, and every question is answered by comparing positions or by iterating along Q1. Moving along the tree is therefore an iteration along a projection of it, Q1 (or Q2 in the two-list DTree): from a vertex *i* to the next one, *i* + 1, or the previous one, *i* − 1, in that projection, with nothing to choose and nothing to return to. A tree itself has no absolute ranking and no next vertex; next and previous are taken in a projection. That holds for a traversal as well: the order in which it visits the vertices is a projection of the tree, not the tree. This is what other representations cannot give: a tree with parent, child and sibling links has to traverse; pre/post numbers need a traversal to be computed and again after every change; and incremental methods need a traversal to find where a new vertex goes. DTree builds Q1 by insertion at points known in advance, so it only iterates.

Everything on this page is stated in a projection: Q1 unless Q2 is named. At every step along Q1, two things are known:

- **Whether *i* and *i* + 1 are connected in Q1.** *i* + 1 is *i*'s first kid (left to right) exactly when *i* reaches *i* + 1; otherwise *i* is a leaf and *i* + 1 begins the next branch of one of *i*'s ancestors.
- **For any vertex *j* of the tree, not only the neighbours, whether *i* reaches *j*.** In DTree 2.x this is two comparisons (*i* precedes *j* in Q1 and in Q2); in DTree 3.0 and EulerTree it is a comparison of *j* with the end of *i*'s block.

So the goal guides every step: at each step the walk knows whether the goal can still be reached from there. This is the navigated walk. The path from a vertex *u* to a target *t*, for example, consists of the positions between *u* and *t* in Q1 that reach *t*, each found by one test.

Blocks (a vertex's subtree, which is the stretch of Q1 the vertex reaches) are derived from these tests; they are not what the iteration works on. Q1 is built once and stays; nothing is copied and no chain is built, and each walk goes along Q1 anew.

The walker below offers this iteration along Q1, `next` and `prev`, and on top of it two shortcuts that use the tree's own links: `skip`, which moves past the rest of a vertex's subtree in one move, and `up`, which moves to the parent. They are conveniences, not part of the iteration.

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

## Tree operations as loops

Because moving along the tree is an iteration along a projection, tree operations are written as plain loops, the way one writes loops over the indices of an array. `t.next(v)` and `t.prev(v)` (C# `Next`, `Prev`) give the vertex after or before `v` in the projection Q1, or None at the end: one step, O(1). The order is the projection's, not the tree's, which has none. Any number of such indices can be held at once, `i`, `j` and `k`, and a reachability test takes the place where an array loop would compare indices; where only the order matters, `t.is_left_of(i, j)` and `t.is_right_of(i, j)` compare two positions directly. No recursion, no stack and no parent links are involved. In the two-list DTree, an optional parameter `qq` selects the list: `t.next(v, qq=2)` steps along Q2. DTree 3.0 and EulerTree keep only Q1.

The examples use the tree from the example at the end of this page, with one more vertex, `alps` under `hiking`; Q1 is start, indoor, reading, cooking, outdoor, hiking, alps, cycling.

The leaves: *i* is a leaf exactly when *i* and the next vertex in Q1, *i* + 1, are not connected.

```python
def leaves(t):
    out, i = [], t.root
    while i is not None:
        j = t.next(i)
        if j is None or not t.can_reach(i, j):
            out.append(i)
        i = j
    return out

leaves(t)                              # ['reading', 'cooking', 'alps', 'cycling']
```

The subtree of *u*, and where the next branch begins in Q1: step from *u* along Q1 while *u* reaches the next vertex.

```python
def subtree(t, u):
    out, j = [u], t.next(u)
    while j is not None and t.can_reach(u, j):
        out.append(j)
        j = t.next(j)
    return out, j                      # j: the next branch, None at the end

subtree(t, "indoor")                   # (['indoor', 'reading', 'cooking'], 'outdoor')
```

The path from *u* to a target *k*: the vertices between them in Q1 that reach *k*.

```python
def path(t, u, k):
    out, i = [u], t.next(u)
    while i is not None and i != k:
        if t.can_reach(i, k):
            out.append(i)
        i = t.next(i)
    return out + [k]

path(t, "start", "alps")               # ['start', 'outdoor', 'hiking', 'alps']
```

Two indices at once: *i* runs along Q1 through the subtree of `indoor`, *k* through the subtree of `outdoor`, side by side.

```python
i, k, pairs = t.next("indoor"), t.next("outdoor"), []
while i is not None and k is not None and t.can_reach("indoor", i) and t.can_reach("outdoor", k):
    pairs.append((i, k))
    i, k = t.next(i), t.next(k)

pairs                                  # [('reading', 'hiking'), ('cooking', 'alps')]
```

In the two-list DTree the same loops run along Q2 with `qq=2`, where kids come right to left: there *i* + 1 is *i*'s last kid exactly when *i* reaches it. These loops pass every vertex between their ends; where a goal rules out branches, the navigated search below passes them in one move.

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
4. **Which variant?** All three walk and search along Q1 alike; only the two-list DTree also steps along Q2. DTree 3.0 is the smallest and the fastest to build; a walker put on a deep vertex in a long chain computes its first end by climbing, once. EulerTree and DTree 2.x keep closing cells and so find any block's end in one step, at more memory per vertex. See the [README](../README.md#comparison-with-prior-art) for building, queries and memory.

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
