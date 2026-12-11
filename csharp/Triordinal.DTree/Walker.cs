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
        private readonly DList _q;                              // Q1: its change count tells when the ends are stale
        private readonly DList.Cell _first;
        private readonly DList.Cell _last;
        private readonly Func<TNode, DList.Cell> _cellOf;      // handle -> its cell in Q1
        private readonly Func<TNode, DList.Cell?> _firstChild; // handle -> the cell of its first kid, or null
        private readonly Func<TNode, DList.Cell?> _sibEnd;     // handle -> the cell after its block, null if that is the parent's end
        private readonly Func<TNode, DList.Cell> _climb;       // handle -> the cell after its block, computed from the tree
        private readonly Func<TNode, TNode?> _parent;
        private readonly List<DList.Cell> _ends = new();       // the cell after the current block, its parent's, ...
        private long _seen;

        internal Walker(DList.Cell cell, DList q, Func<TNode, DList.Cell> cellOf, Func<TNode, DList.Cell?> firstChild,
                        Func<TNode, DList.Cell?> sibEnd, Func<TNode, DList.Cell> climb, Func<TNode, TNode?> parent) {
            _cell = cell;
            _q = q;
            _first = q.FirstCell;
            _last = q.LastCell;
            _cellOf = cellOf;
            _firstChild = firstChild;
            _sibEnd = sibEnd;
            _climb = climb;
            _parent = parent;
            _seen = q.Changes;
        }

        private bool Off => _cell == _first || _cell == _last;

        /// <summary>The name of the vertex the walker stands on; null before the first or after the last.</summary>
        public string? Node => Off ? null : _cell.Name;

        /// <summary>The handle of the vertex the walker stands on; null before the first or after the last.</summary>
        public TNode? Handle => Off ? null : (TNode?)_cell.Node;

        private void Sync() {
            if (_seen == _q.Changes) return;
            _ends.Clear();                                     // the tree changed: the known ends may be stale
            _seen = _q.Changes;
        }

        /// <summary>The cell after the current vertex's block (a vertex's cell, or the last marker).</summary>
        private DList.Cell End() {
            Sync();
            if (_ends.Count == 0) _ends.Add(_climb((TNode)_cell.Node!));
            return _ends[^1];
        }

        /// <summary>One step forward in Q1; the new vertex's name, or null after the last.</summary>
        public string? Next() {
            var c = _cell;
            if (c == _last) return null;
            if (c == _first) {
                c = c.Next!;
                while (c != _last && c.Name == null) c = c.Next!;
                _cell = c;
                _ends.Clear();
                return Node;
            }
            var k = _firstChild((TNode)c.Node!);
            if (k == null) return Leave();
            var e = End();
            _cell = k;
            _ends.Add(_sibEnd((TNode)k.Node!) ?? e);
            return Node;
        }

        private string? Leave() {
            var e = End();
            _ends.RemoveAt(_ends.Count - 1);
            while (_ends.Count > 0 && _ends[^1] == e) _ends.RemoveAt(_ends.Count - 1);   // the blocks that end there too
            _cell = e;
            if (e != _last) _ends.Add(_sibEnd((TNode)e.Node!) ?? (_ends.Count > 0 ? _ends[^1] : _climb((TNode)e.Node!)));
            return Node;
        }

        /// <summary>One step backward in Q1; the new vertex's name, or null before the first.</summary>
        public string? Prev() {
            if (_cell == _first) return null;
            var c = _cell.Prev!;
            while (c != _first && c.Name == null) c = c.Prev!;
            _cell = c;
            _ends.Clear();
            return Node;
        }

        /// <summary>Past the current vertex's whole block; the name of the vertex after it in Q1, or null.</summary>
        public string? Skip() => Off ? null : Leave();

        /// <summary>To the parent; its name, or null at the root (the walker stays there).</summary>
        public string? Up() {
            var h = Handle;
            var p = h == null ? null : _parent(h);
            if (p == null) return null;
            Sync();
            if (_ends.Count > 0) _ends.RemoveAt(_ends.Count - 1);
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
        /// true, in Q1 order, entering a vertex's block only if it may hold the goal; every other block
        /// is skipped whole. The goal is either a test on a handle (holds) or the members of a
        /// constructed node in Q1 order (goals): then a block is entered exactly when it contains a
        /// member, at O(1) amortized per step, one pointer following the walk. The tree must not change
        /// while a search runs, as with any iteration.
        /// </summary>
        internal static IEnumerable<string> Search(Walker<TNode> w, IReadOnlyList<DList.Cell>? goals,
                                                   Func<TNode, bool>? holds, Func<TNode, bool>? accept) {
            if (w.Off) yield break;
            var cell = w._cell;
            var stop = w.End();                                 // the cell after the start's block
            var last = w._last;
            var ends = new List<DList.Cell> { stop };
            int i = 0, ng = goals?.Count ?? 0;
            while (true) {
                var h = (TNode)cell.Node!;
                var e = ends[^1];
                bool ok;
                if (goals != null) {
                    while (i < ng && DList.Less(goals[i], cell)) i++;
                    ok = i < ng && (goals[i] == cell || e == last || DList.Less(goals[i], e));
                } else ok = holds == null || holds(h);
                if (ok) {
                    if (accept == null || accept(h)) yield return cell.Name!;
                    var k = w._firstChild(h);
                    if (k != null) {                            // into the block
                        ends.Add(w._sibEnd((TNode)k.Node!) ?? e);
                        cell = k;
                        continue;
                    }
                }
                ends.RemoveAt(ends.Count - 1);                  // past the block
                while (ends.Count > 0 && ends[^1] == e) ends.RemoveAt(ends.Count - 1);
                if (e == stop) yield break;
                cell = e;
                ends.Add(w._sibEnd((TNode)e.Node!) ?? ends[^1]);
            }
        }
    }
}
