// Tests of the walker along Q1 (Walk: Next, Prev, Skip, Up; Search) for DTree 3, EulerTree and the
// two-list DTree: every move checked against Q1, Subtree, GetParent, PathToRoot and CanReach on
// random trees, also after moves and deletions; ported from the Python tests/test_walk.py.

using Triordinal;
using Triordinal.DTree.Euler;

namespace DirectedTrees.Tests {

    internal static partial class Tests {

        /// <summary>What a walker test needs from a tree, for any of the three variants.</summary>
        private sealed record WalkOps<TNode>(
            Func<List<string>> Q1,
            Func<string, List<string>> Subtree,
            Func<string, string?> Parent,
            Func<string, List<string>> PathToRoot,
            Func<string, string, bool> CanReach,
            Func<Walker<TNode>> WalkRoot,
            Func<string, Walker<TNode>> WalkAt,
            Func<string, Func<TNode, bool>?, Func<TNode, bool>?, IEnumerable<string>> Search,
            Func<TNode, string> NameOf,
            Func<IEnumerable<string>, Func<TNode, bool>> ReachesSome,
            Func<TNode, string, bool> HandleReaches,
            Func<string, IEnumerable<string>, Func<TNode, bool>, IEnumerable<string>> SearchGoal) where TNode : class;

        private static void CheckWalker<TNode>(string label, WalkOps<TNode> t, Random rng) where TNode : class {
            var q1 = t.Q1();
            var pos = new Dictionary<string, int>();
            for (int i = 0; i < q1.Count; i++) pos[q1[i]] = i;
            Check(t.WalkRoot().ToList().SequenceEqual(q1), $"{label}: forward walk = Q1");
            var w = t.WalkAt(q1[^1]);
            var back = new List<string> { w.Node! };
            while (w.Prev() != null) back.Add(w.Node!);
            back.Reverse();
            Check(back.SequenceEqual(q1), $"{label}: backward walk = Q1 reversed");
            Check(w.Node == null && w.Next() == q1[0], $"{label}: before the first, Next is the first");
            foreach (var x in q1.OrderBy(_ => rng.Next()).Take(25)) {
                int p = pos[x];
                Check(t.WalkAt(x).Next() == (p + 1 < q1.Count ? q1[p + 1] : null), $"{label}: Next of {x}");
                Check(t.WalkAt(x).Prev() == (p > 0 ? q1[p - 1] : null), $"{label}: Prev of {x}");
                var block = t.Subtree(x);
                Check(q1.Skip(p).Take(block.Count).SequenceEqual(block), $"{label}: block of {x} = its subtree");
                int after = p + block.Count;
                Check(t.WalkAt(x).Skip() == (after < q1.Count ? q1[after] : null), $"{label}: Skip of {x}");
                var up = t.WalkAt(x);
                var parent = t.Parent(x);
                Check(up.Up() == parent && up.Node == (parent ?? x), $"{label}: Up of {x}");
                // Search: candidates through ReachesSome, a random keep set, and everything
                var cands = new HashSet<string>(q1.OrderBy(_ => rng.Next()).Take(new[] { 1, 3, 10 }[rng.Next(3)]));
                var some = t.ReachesSome(cands);
                var got = t.Search(x, h => cands.Contains(t.NameOf(h)) || some(h), h => cands.Contains(t.NameOf(h))).ToList();
                Check(got.SequenceEqual(block.Where(cands.Contains)), $"{label}: Search for candidates from {x}");
                got = t.SearchGoal(x, cands, h => cands.Contains(t.NameOf(h))).ToList();
                Check(got.SequenceEqual(block.Where(cands.Contains)), $"{label}: Search towards a constructed node from {x}");
                var keep = new HashSet<string>(q1.Where(_ => rng.NextDouble() < 0.7));
                got = t.Search(x, h => keep.Contains(t.NameOf(h)), null).ToList();
                var want = block.Where(v => {
                    var path = t.PathToRoot(v);
                    return path.Take(path.IndexOf(x) + 1).All(keep.Contains);
                });
                Check(got.SequenceEqual(want), $"{label}: Search with a keep set from {x}");
                Check(t.Search(x, null, null).SequenceEqual(block), $"{label}: Search without tests = block");
                var y = q1[rng.Next(q1.Count)];
                Check(t.HandleReaches(t.WalkAt(x).Handle!, y) == t.CanReach(x, y), $"{label}: handle reaches {y}");
            }
        }

        /// <summary>A long walk of random moves, each checked against Q1: the ends the walker carries
        /// must agree with the tree after any sequence of Next, Skip, Up and Prev.</summary>
        private static void CheckMoves<TNode>(string label, WalkOps<TNode> t, Random rng) where TNode : class {
            var q1 = t.Q1();
            var pos = new Dictionary<string, int>();
            for (int i = 0; i < q1.Count; i++) pos[q1[i]] = i;
            var w = t.WalkRoot();
            for (int step = 0; step < 300; step++) {
                var x = w.Node;
                if (x == null) { w = t.WalkAt(q1[rng.Next(q1.Count)]); continue; }
                double r = rng.NextDouble();
                int p = pos[x];
                if (r < 0.45) Check(w.Next() == (p + 1 < q1.Count ? q1[p + 1] : null), $"{label}: move Next at {x}");
                else if (r < 0.75) {
                    int after = p + t.Subtree(x).Count;
                    Check(w.Skip() == (after < q1.Count ? q1[after] : null), $"{label}: move Skip at {x}");
                } else if (r < 0.9) Check(w.Up() == t.Parent(x), $"{label}: move Up at {x}");
                else Check(w.Prev() == (p > 0 ? q1[p - 1] : null), $"{label}: move Prev at {x}");
            }
        }

        private static WalkOps<DNode> Ops3(DTree t) => new(
            () => t.Q1, t.Subtree, t.GetParent, t.PathToRoot, t.CanReach, t.Walk, t.Walk,
            (s, h, a) => t.Search(s, h, a), n => n.Name,
            c => { var vm = t.VMax(c); return vm.ReachesSome; }, (n, y) => t.CanReach(n, t.GetNode(y)),
            (s, c, a) => t.Search(s, t.VMax(c), a));

        private static WalkOps<TwoLists.DNode> Ops2(TwoLists.DTree t) => new(
            () => t.Q1.ToList(), t.Subtree, t.GetParent, t.PathToRoot, t.CanReach, t.Walk, t.Walk,
            (s, h, a) => t.Search(s, h, a), n => n.Name,
            c => { var vm = t.VMax(c); return vm.ReachesSome; }, (n, y) => t.CanReach(n, t.GetNode(y)),
            (s, c, a) => t.Search(s, t.VMax(c), a));

        private static void Grow(Action<string, string> insert, Action<string, string> before, Action<string, string> after,
                                 Func<string, List<string>> children, int n, Random rng) {
            insert("n0", "n1");                                           // the first call makes n0 the root
            var names = new List<string> { "n0", "n1" };
            for (int i = 2; i < n; i++) {
                var p = names[rng.Next(names.Count)];
                var kids = children(p);
                double r = rng.NextDouble();
                if (kids.Count > 0 && r < 0.25) before(kids[rng.Next(kids.Count)], $"n{i}");
                else if (kids.Count > 0 && r < 0.4) after(kids[rng.Next(kids.Count)], $"n{i}");
                else insert(p, $"n{i}");
                names.Add($"n{i}");
            }
        }

        private static void Change(Func<List<string>> q1, Func<string, string, bool> reach, Action<string, string> move,
                                   Action<string> delete, Action<string> deleteSubtree, Random rng) {
            for (int k = 0; k < 20; k++) {
                var nodes = q1();
                if (nodes.Count < 3) return;
                var x = nodes[1 + rng.Next(nodes.Count - 1)];
                if (rng.NextDouble() < 0.5) {
                    var targets = nodes.Where(y => y != x && !reach(x, y)).ToList();
                    move(x, targets[rng.Next(targets.Count)]);
                } else if (rng.NextDouble() < 0.5) deleteSubtree(x);
                else delete(x);
            }
        }

        public static void WalkerAllVariants() {
            int[] sizes = { 2, 3, 5, 30, 120 };
            foreach (var positions in new[] { Positions.Rational, Positions.Integer }) {
                for (int seed = 0; seed < 6; seed++) {
                    var rng = new Random(seed);
                    int n = sizes[rng.Next(sizes.Length)];
                    var t3 = new DTree("W", positions);
                    Grow((p, c) => t3.Insert(p, c), (s, c) => t3.InsertBefore(s, c), (s, c) => t3.InsertAfter(s, c), t3.Children, n, new Random(seed));
                    CheckWalker($"DTree 3.0 {positions} seed {seed}", Ops3(t3), rng);
                    CheckMoves($"DTree 3.0 {positions} seed {seed}", Ops3(t3), rng);
                    var e = new EulerTree("W", false, positions);
                    Grow((p, c) => e.Insert(p, c), (s, c) => e.InsertBefore(s, c), (s, c) => e.InsertAfter(s, c), e.Children, n, new Random(seed));
                    CheckWalker($"EulerTree {positions} seed {seed}", Ops2(e), rng);
                    CheckMoves($"EulerTree {positions} seed {seed}", Ops2(e), rng);
                    var t2 = new TwoLists.DTree("W", false, positions);
                    Grow((p, c) => t2.Insert(p, c), (s, c) => t2.InsertBefore(s, c), (s, c) => t2.InsertAfter(s, c), t2.Children, n, new Random(seed));
                    CheckWalker($"two lists {positions} seed {seed}", Ops2(t2), rng);
                    CheckMoves($"two lists {positions} seed {seed}", Ops2(t2), rng);
                }
            }
            for (int seed = 0; seed < 4; seed++) {
                var rng = new Random(100 + seed);
                var t3 = new DTree("W");
                Grow((p, c) => t3.Insert(p, c), (s, c) => t3.InsertBefore(s, c), (s, c) => t3.InsertAfter(s, c), t3.Children, 80, rng);
                Change(() => t3.Q1, t3.CanReach, t3.CutNPaste, t3.Delete, x => t3.DeleteSubtree(x), rng);
                CheckWalker($"DTree 3.0 after changes, seed {seed}", Ops3(t3), rng);
                    CheckMoves($"DTree 3.0 after changes, seed {seed}", Ops3(t3), rng);
                foreach (var (label, t2) in new (string, TwoLists.DTree)[] { ("EulerTree", new EulerTree("W")), ("two lists", new TwoLists.DTree("W")) }) {
                    Grow((p, c) => t2.Insert(p, c), (s, c) => t2.InsertBefore(s, c), (s, c) => t2.InsertAfter(s, c), t2.Children, 80, rng);
                    Change(() => t2.Q1.ToList(), t2.CanReach, t2.CutNPaste, t2.Delete, x => t2.DeleteSubtree(x), rng);
                    CheckWalker($"{label} after changes, seed {seed}", Ops2(t2), rng);
                    CheckMoves($"{label} after changes, seed {seed}", Ops2(t2), rng);
                }
            }
            // the ends a walker carries are dropped when the tree changes: a new sibling right after the
            // current vertex moves the end of its block
            for (int seed = 0; seed < 20; seed++) {
                var rng = new Random(seed);
                var t3 = new DTree("S");
                Grow((p, c) => t3.Insert(p, c), (s, c) => t3.InsertBefore(s, c), (s, c) => t3.InsertAfter(s, c), t3.Children, 60, rng);
                var t2 = new TwoLists.DTree("S");
                Grow((p, c) => t2.Insert(p, c), (s, c) => t2.InsertBefore(s, c), (s, c) => t2.InsertAfter(s, c), t2.Children, 60, new Random(seed));
                int steps = rng.Next(1, 40);
                var w3 = t3.Walk();
                var w2 = t2.Walk();
                for (int i = 0; i < steps; i++) { w3.Next(); w2.Next(); }
                if (w3.Node is string x3 && t3.GetParent(x3) != null) {
                    t3.InsertAfter(x3, "fresh");
                    Check(w3.Skip() == "fresh", $"DTree 3.0: Skip after a change, seed {seed}");
                }
                if (w2.Node is string x2 && t2.GetParent(x2) != null) {
                    t2.InsertAfter(x2, "fresh");
                    Check(w2.Skip() == "fresh", $"two lists: Skip after a change, seed {seed}");
                }
            }
            // a tree of one vertex
            var one = new DTree("O");
            one.Insert("r", "a");
            one.Delete("a");
            Check(one.Walk().ToList().SequenceEqual(new[] { "r" }) && one.Walk("r").Skip() == null && one.Walk("r").Up() == null,
                  "DTree 3.0: a tree of one vertex");
            Check(one.Search().SequenceEqual(new[] { "r" }), "DTree 3.0: Search in a tree of one vertex");
            var empty = new DTree("E");
            Check(empty.Walk().Node == null && !empty.Walk().Any() && !empty.Search().Any(), "DTree 3.0: an empty tree");
            var empty2 = new TwoLists.DTree("E");
            Check(empty2.Walk().Node == null && !empty2.Search().Any(), "two lists: an empty tree");
        }
    }
}
