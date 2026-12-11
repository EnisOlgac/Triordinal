"""Walking along Q1: a cursor that the user moves, forward or backward, into a block or past it.

``tree.walk(start)`` gives a :class:`Walker` standing at ``start`` (default: the root). It moves
along the tree's Q1 (pre-order, kids left to right) one step at a time, and at every step the user
can ask the tree where the goal lies (``tree.can_reach(w.handle, goal)``, a constructed node, or
any test) and decide the next move:

* ``next()``: one step forward in Q1, into the current vertex's first kid if it has one;
* ``prev()``: one step backward in Q1;
* ``skip()``: past the current vertex's whole block, so its subtree is never visited;
* ``up()``: to the parent.

Nothing is copied: the walker stands on a cell of Q1 and follows its links. Q1 is built once and
stays; a walk is a navigated iteration on it, not a chain rebuilt for each question. Every move is O(1)
(amortized over a walk): the walker carries the ends of the blocks it stands in (for the current
vertex and each vertex above it on the way down), so ``skip`` jumps to a known cell, and leaving
several blocks at once costs one step per block left, each block being entered once. Only a walker
that starts in the middle of a tree, or after ``prev`` or a change to the tree, learns the end of
its current block once by the tree's own rule (DTree 3: the delimiter climb of ``core``; EulerTree
and the two-list DTree: past the closing cells).

``tree.search(start, holds, accept)`` is the navigated walk outward from ``start`` (default: the
root): it yields, in Q1 order within start's block, the vertices where ``accept(v)`` is true, and
enters a vertex's block only if ``holds(v)`` says the goal may lie in it; every other block is
skipped whole, never visited. ``holds`` can be any test on a handle: ``tree.can_reach(v, x)`` for a
known vertex, the answers given so far in a decision tree (so that a question contracts to the
branches still open), or any other test. A constructed node ``tree.vmax(candidates)`` passed itself
as ``holds`` means "the block holds a candidate" (the vertex itself included): the search then
keeps a pointer into the candidates, sorted by Q1, that only moves forward with the walk, and
compares positions with the end of the block, which the walker already knows, so each test is O(1)
amortized, with no climbing and no binary search.
A blind walk visits every vertex; a navigated one visits the blocks that may hold the goal.

For the path between two known vertices, the parent links are the faster tool (``path_to_root``):
a vertex already carries its path, while a walk towards it tests sibling after sibling.

A walker stays valid while the tree changes, as long as the vertex it stands on is not deleted.
"""

from __future__ import annotations

from typing import Callable, Iterator, Optional


class Walker:
    """A cursor on Q1. Use ``tree.walk(start)``; see the module docstring.

    The walker carries the ends of the blocks it has entered (``_ends``: the first vertex cell after
    the block of the current vertex, of its parent, ..., as far as the walk has come from). Entering a
    block pushes the end of the new vertex's block (its right sibling, or the parent's end, already
    known); leaving a block pops. So ``next`` and ``skip`` are O(1) amortized, without climbing and
    without passing closing cells. An end not known yet (after ``prev``, or at a walker's first
    move from where it was put) is computed once from the tree."""

    __slots__ = ("_tree", "_cell", "_first", "_last", "_cell_of", "_first_child", "_sib_end",
                 "_climb", "_lt", "_q", "_seen", "_ends")

    def __init__(self, tree, cell, q, cell_of: Callable, first_child: Callable, sib_end: Callable,
                 climb: Callable, lt: Callable) -> None:
        self._tree = tree
        self._cell = cell
        self._q = q                         # the DList of Q1: its change count tells if ends are stale
        self._first = q.first
        self._last = q.last
        self._cell_of = cell_of             # handle -> its cell in Q1
        self._first_child = first_child     # handle -> the cell of its first kid, or None
        self._sib_end = sib_end             # handle -> the cell after its block if that is not its parent's end, else None
        self._climb = climb                 # handle -> the cell after its block, computed from the tree
        self._lt = lt                       # cell, cell -> lies strictly left
        self._seen = q.changes
        self._ends: list = []

    def _sync(self) -> None:
        if self._seen != self._q.changes:   # the tree changed: the known ends may be stale
            self._ends.clear()
            self._seen = self._q.changes

    def _end(self):
        """The cell after the current vertex's block (a vertex cell, or the last marker)."""
        self._sync()
        ends = self._ends
        if not ends:
            ends.append(self._climb(self._cell.node))
        return ends[-1]

    @property
    def node(self) -> Optional[str]:
        """The name of the vertex the walker stands on; None before the first or after the last."""
        c = self._cell
        return None if c is self._first or c is self._last else c.name

    @property
    def handle(self):
        """The handle of the vertex the walker stands on; None before the first or after the last."""
        c = self._cell
        return None if c is self._first or c is self._last else c.node

    def next(self) -> Optional[str]:
        """One step forward in Q1; returns the new vertex's name, or None after the last."""
        c = self._cell
        if c is self._last:
            return None
        if c is self._first:
            c = c.next
            while c is not self._last and c.name is None:
                c = c.next
            self._cell = c
            self._ends.clear()
            return self.node
        k = self._first_child(c.node)
        if k is None:
            return self._leave()
        e = self._end()
        self._cell = k
        s = self._sib_end(k.node)
        self._ends.append(e if s is None else s)
        return self.node

    def _leave(self) -> Optional[str]:
        e = self._end()
        ends = self._ends
        ends.pop()
        while ends and ends[-1] is e:                  # the blocks that end there too
            ends.pop()
        self._cell = e
        if e is not self._last:
            s = self._sib_end(e.node)
            if s is None:
                s = ends[-1] if ends else self._climb(e.node)
            ends.append(s)
        return self.node

    def prev(self) -> Optional[str]:
        """One step backward in Q1; returns the new vertex's name, or None before the first."""
        if self._cell is self._first:
            return None
        c = self._cell.prev
        while c is not self._first and c.name is None:
            c = c.prev
        self._cell = c
        self._ends.clear()
        return self.node

    def skip(self) -> Optional[str]:
        """Past the current vertex's whole block; returns the name of the vertex after it in Q1,
        or None if the block reaches the end of Q1."""
        if self.handle is None:
            return None
        return self._leave()

    def up(self) -> Optional[str]:
        """To the parent; returns its name, or None at the root (the walker stays there)."""
        h = self.handle
        p = None if h is None else h.parent
        if p is None:
            return None
        self._sync()
        if self._ends:
            self._ends.pop()
        self._cell = self._cell_of(p)
        return self.node

    def __iter__(self) -> Iterator[str]:
        """The vertices from the walker's place to the end of Q1, moving the walker."""
        name = self.node
        while name is not None:
            yield name
            name = self.next()

    def __repr__(self) -> str:
        return f"Walker(at {self.node!r})"


def search(tree, start=None, holds=None, accept: Optional[Callable] = None) -> Iterator[str]:
    """The navigated walk: the vertices of start's block (start included) where ``accept(handle)`` is
    true, in Q1 order, entering a vertex's block only if ``holds`` is true for it (both default to
    always true). A vertex is visited exactly when ``holds`` is true for it and for every vertex
    between start and it on its path; every other block is skipped as a whole.

    ``holds`` is a test on a handle, or a constructed node ``tree.vmax(goals)``: then a block is
    entered exactly when it contains a goal (its vertex included). With a constructed node the test
    costs O(1) amortized per step: the goals are kept in Q1 order, the walk moves forward, so one
    pointer follows the walk, and the end of the current block is already known to the walker."""
    w = tree.walk(start)
    cell = w._cell
    if cell is w._first or cell is w._last:
        return
    stop = w._end()                                    # the cell after start's block
    goals = holds._q1_cells() if hasattr(holds, "_q1_cells") else None
    first_child, sib_end, lt, last = w._first_child, w._sib_end, w._lt, w._last
    ends = [stop]                                      # ends[-1]: the cell after the current block
    i, ng = 0, (0 if goals is None else len(goals))
    # The walk of Walker.next and Walker.skip, written out on the cells (the tree must not change
    # while a search runs, as with any iteration).
    while True:
        h = cell.node
        e = ends[-1]
        if goals is not None:
            while i < ng and lt(goals[i], cell):
                i += 1
            ok = i < ng and (goals[i] is cell or e is last or lt(goals[i], e))
        else:
            ok = holds is None or holds(h)
        if ok:
            if accept is None or accept(h):
                yield h.name
            k = first_child(h)
            if k is not None:                          # into the block
                s = sib_end(k.node)
                ends.append(e if s is None else s)
                cell = k
                continue
        ends.pop()                                     # past the block
        while ends and ends[-1] is e:
            ends.pop()
        if e is stop:
            return
        cell = e
        s = sib_end(e.node)
        ends.append(ends[-1] if s is None else s)
