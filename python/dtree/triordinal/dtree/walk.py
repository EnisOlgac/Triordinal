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
stays; a walk is a navigated iteration on it, not a chain rebuilt for each question. ``next``,
``prev`` and ``up`` are single steps. ``skip`` goes to the cell after the block: in DTree 3 that is
the vertex's delimiter (its right sibling, or the delimiter of its parent: the climb described in
the module docstring of ``core``); in EulerTree and the two-list DTree it is one jump past the
closing cell.

``tree.search(start, holds, accept)`` is the navigated walk outward from ``start`` (default: the
root): it yields, in Q1 order within start's block, the vertices where ``accept(v)`` is true, and
enters a vertex's block only if ``holds(v)`` says the goal may lie in it; every other block is
skipped whole, never visited. ``holds`` can be any test on a handle: ``tree.can_reach(v, x)`` for a
known vertex, a constructed node (``tree.vmax(candidates).reaches_some`` for "any of these"), or the
answers given so far in a decision tree, so that a question contracts to the branches still open.
A blind walk visits every vertex; a navigated one visits the blocks that may hold the goal.

For the path between two known vertices, the parent links are the faster tool (``path_to_root``):
a vertex already carries its path, while a walk towards it tests sibling after sibling.

A walker stays valid while the tree changes, as long as the vertex it stands on is not deleted.
"""

from __future__ import annotations

from typing import Callable, Iterator, Optional


class Walker:
    """A cursor on Q1. Use ``tree.walk(start)``; see the module docstring."""

    __slots__ = ("_tree", "_cell", "_first", "_last", "_after", "_cell_of")

    def __init__(self, tree, cell, first, last, after_block: Callable, cell_of: Callable) -> None:
        self._tree = tree
        self._cell = cell
        self._first = first
        self._last = last
        self._after = after_block       # handle -> the first cell after its block in Q1
        self._cell_of = cell_of         # handle -> its cell in Q1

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

    def _forward(self, c) -> Optional[str]:
        while c is not self._last and c.name is None:      # closing cells carry no name
            c = c.next
        self._cell = c
        return self.node

    def next(self) -> Optional[str]:
        """One step forward in Q1; returns the new vertex's name, or None after the last."""
        if self._cell is self._last:
            return None
        return self._forward(self._cell.next)

    def prev(self) -> Optional[str]:
        """One step backward in Q1; returns the new vertex's name, or None before the first."""
        if self._cell is self._first:
            return None
        c = self._cell.prev
        while c is not self._first and c.name is None:
            c = c.prev
        self._cell = c
        return self.node

    def skip(self) -> Optional[str]:
        """Past the current vertex's whole block; returns the name of the vertex after it in Q1,
        or None if the block reaches the end of Q1."""
        h = self.handle
        if h is None:
            return None
        return self._forward(self._after(h))

    def up(self) -> Optional[str]:
        """To the parent; returns its name, or None at the root (the walker stays there)."""
        h = self.handle
        p = None if h is None else h.parent
        if p is None:
            return None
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


def search(tree, start=None, holds: Optional[Callable] = None, accept: Optional[Callable] = None) -> Iterator[str]:
    """The navigated walk: the vertices of start's block (start included) where ``accept(handle)`` is
    true, in Q1 order, entering a vertex's block only if ``holds(handle)`` is true (both default to
    always true). A vertex is visited exactly when ``holds`` is true for it and for every vertex
    between start and it on its path; every other block is skipped as a whole."""
    w = tree.walk(start)
    if w.handle is None:
        return
    stop = tree.walk(w.handle)
    stop.skip()
    end = stop._cell                                   # the first cell after start's block
    while w._cell is not end:
        h = w.handle
        if holds is not None and not holds(h):
            w.skip()                                   # the goal is not in this block: pass it whole
            continue
        if accept is None or accept(h):
            yield h.name
        w.next()
