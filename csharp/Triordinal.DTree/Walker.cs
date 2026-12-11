using System.Collections;
using Triordinal;

namespace DirectedTrees {

    /// <summary>
    /// A cursor on Q1 that the user moves: forward or backward, into a block or past it, to the
    /// parent. Get one from <c>tree.Walk(start)</c> (DTree, EulerTree, the two-list DTree).
    /// </summary>
    /// <remarks>
    /// At every step the user can ask the tree where the goal lies (<c>tree.CanReach(w.Handle, goal)</c>,
    /// a constructed node, or any test) and choose the next move. Nothing is copied: the walker stands
    /// on a cell of Q1 and follows its links; Q1 is built once and stays. <see cref="Next"/>,
    /// <see cref="Prev"/> and <see cref="Up"/> are single steps; <see cref="Skip"/> goes to the cell
    /// after the block: in DTree 3 the vertex's delimiter (its right sibling, or its parent's
    /// delimiter), in EulerTree and the two-list DTree one jump past the closing cell, then past the
    /// closing cells that end at the same place. A walker stays valid while the tree changes, as long
    /// as the vertex it stands on is not deleted.
    /// </remarks>
    public sealed class Walker<TNode> : IEnumerable<string> where TNode : class {
        private DList.Cell _cell;
        private readonly DList.Cell _first;
        private readonly DList.Cell _last;
        private readonly Func<TNode, DList.Cell> _after;     // handle -> the first cell after its block
        private readonly Func<TNode, DList.Cell> _cellOf;    // handle -> its cell in Q1
        private readonly Func<TNode, TNode?> _parent;

        internal Walker(DList.Cell cell, DList.Cell first, DList.Cell last, Func<TNode, DList.Cell> after,
                        Func<TNode, DList.Cell> cellOf, Func<TNode, TNode?> parent) {
            _cell = cell;
            _first = first;
            _last = last;
            _after = after;
            _cellOf = cellOf;
            _parent = parent;
        }

        private bool Off => _cell == _first || _cell == _last;

        /// <summary>The name of the vertex the walker stands on; null before the first or after the last.</summary>
        public string? Node => Off ? null : _cell.Name;

        /// <summary>The handle of the vertex the walker stands on; null before the first or after the last.</summary>
        public TNode? Handle => Off ? null : (TNode?)_cell.Node;

        private string? Forward(DList.Cell c) {
            while (c != _last && c.Name == null) c = c.Next!;          // closing cells carry no name
            _cell = c;
            return Node;
        }

        /// <summary>One step forward in Q1; the new vertex's name, or null after the last.</summary>
        public string? Next() => _cell == _last ? null : Forward(_cell.Next!);

        /// <summary>One step backward in Q1; the new vertex's name, or null before the first.</summary>
        public string? Prev() {
            if (_cell == _first) return null;
            var c = _cell.Prev!;
            while (c != _first && c.Name == null) c = c.Prev!;
            _cell = c;
            return Node;
        }

        /// <summary>Past the current vertex's whole block; the name of the vertex after it in Q1, or null.</summary>
        public string? Skip() {
            var h = Handle;
            return h == null ? null : Forward(_after(h));
        }

        /// <summary>To the parent; its name, or null at the root (the walker stays there).</summary>
        public string? Up() {
            var h = Handle;
            var p = h == null ? null : _parent(h);
            if (p == null) return null;
            _cell = _cellOf(p);
            return Node;
        }

        /// <summary>The vertices from the walker's place to the end of Q1, moving the walker.</summary>
        public IEnumerator<string> GetEnumerator() {
            for (var n = Node; n != null; n = Next()) yield return n;
        }

        IEnumerator IEnumerable.GetEnumerator() => GetEnumerator();

        public override string ToString() => $"Walker(at {Node ?? "null"})";

        /// <summary>
        /// The navigated walk: the vertices of the start's block (start included) where accept is
        /// true, in Q1 order, entering a vertex's block only if holds is true; every other block is
        /// skipped whole. A vertex is visited exactly when holds is true for it and for every vertex
        /// between the start and it on its path.
        /// </summary>
        internal static IEnumerable<string> Search(Walker<TNode> w, Func<TNode, bool>? holds, Func<TNode, bool>? accept) {
            var start = w.Handle;
            if (start == null) yield break;
            var stop = new Walker<TNode>(w._cell, w._first, w._last, w._after, w._cellOf, w._parent);
            stop.Skip();
            var end = stop._cell;                                       // the first cell after the start's block
            while (w._cell != end) {
                var h = w.Handle!;
                if (holds != null && !holds(h)) {
                    w.Skip();                                           // the goal is not in this block
                    continue;
                }
                if (accept == null || accept(h)) yield return w._cell.Name!;
                w.Next();
            }
        }
    }
}
