// Tests of Next(v, qq) and Prev(v, qq), the index-style steps along Q1 (and Q2 in the two-list DTree),
// for DTree 3, EulerTree and the two-list DTree; ported from the Python tests/test_next_prev.py.

using Triordinal;
using Triordinal.DTree.Euler;

namespace DirectedTrees.Tests {

    internal static partial class Tests {

        private static readonly (string P, string C)[] NextPrevEdges = {
            ("start", "indoor"), ("start", "outdoor"), ("indoor", "reading"), ("indoor", "cooking"),
            ("outdoor", "hiking"), ("outdoor", "cycling"), ("hiking", "alps"),
        };

        private static List<string> StepAll(string? first, Func<string, string?> step) {
            var out_ = new List<string>();
            for (var i = first; i != null; i = step(i)) out_.Add(i);
            return out_;
        }

        public static void NextPrevAllVariants() {
            foreach (var positions in new[] { Positions.Rational, Positions.Integer }) {
                var t3 = new DTree("T", positions);
                foreach (var (p, c) in NextPrevEdges) t3.Insert(p, c);
                var q = t3.Q1;
                Check(StepAll(q[0], v => t3.Next(v)).SequenceEqual(q), $"DTree 3.0 {positions}: Next along Q1");
                Check(StepAll(q[^1], v => t3.Prev(v)).SequenceEqual(Enumerable.Reverse(q)), $"DTree 3.0 {positions}: Prev along Q1");
                var h = t3.GetNode("hiking");
                Check(t3.Next(h)?.Name == "alps" && t3.Prev(h)?.Name == "outdoor", $"DTree 3.0 {positions}: handles");
                Throws<ArgumentException>(() => t3.Next("start", 2), "DTree 3.0: no Q2");

                var e = new EulerTree("T", false, positions);
                foreach (var (p, c) in NextPrevEdges) e.Insert(p, c);
                var qe = e.Q1.ToList();
                Check(StepAll(qe[0], v => e.Next(v)).SequenceEqual(qe), $"EulerTree {positions}: Next along Q1");
                Check(StepAll(qe[^1], v => e.Prev(v)).SequenceEqual(Enumerable.Reverse(qe)), $"EulerTree {positions}: Prev along Q1");
                Throws<ArgumentException>(() => e.Prev("start", 2), "EulerTree: no Q2");

                var t2 = new TwoLists.DTree("T", false, positions);
                foreach (var (p, c) in NextPrevEdges) t2.Insert(p, c);
                var q1 = t2.Q1.ToList();
                var q2 = t2.Q2.ToList();
                Check(StepAll(q1[0], v => t2.Next(v)).SequenceEqual(q1), $"two lists {positions}: Next along Q1");
                Check(StepAll(q1[^1], v => t2.Prev(v)).SequenceEqual(Enumerable.Reverse(q1)), $"two lists {positions}: Prev along Q1");
                Check(StepAll(q2[0], v => t2.Next(v, 2)).SequenceEqual(q2), $"two lists {positions}: Next along Q2");
                Check(StepAll(q2[^1], v => t2.Prev(v, 2)).SequenceEqual(Enumerable.Reverse(q2)), $"two lists {positions}: Prev along Q2");
                Throws<ArgumentException>(() => t2.Next("start", 3), "two lists: qq 3");

                // leaves: i and i+1 not connected
                var leaves = new List<string>();
                for (var i = t3.Root; i != null; ) {
                    var j = t3.Next(i);
                    if (j == null || !t3.CanReach(i, j)) leaves.Add(i);
                    i = j;
                }
                Check(leaves.SequenceEqual(new[] { "reading", "cooking", "alps", "cycling" }), $"DTree 3.0 {positions}: leaves by i and i+1");
            }
            // after moves and deletions
            var t = new DTree("M");
            foreach (var (p, c) in NextPrevEdges) t.Insert(p, c);
            t.CutNPaste("hiking", "indoor");
            t.Delete("cooking");
            Check(StepAll(t.Q1[0], v => t.Next(v)).SequenceEqual(t.Q1), "DTree 3.0: Next after changes");
            var u = new TwoLists.DTree("M");
            foreach (var (p, c) in NextPrevEdges) u.Insert(p, c);
            u.CutNPaste("hiking", "indoor");
            u.Delete("cooking");
            Check(StepAll(u.Q2.First(), v => u.Next(v, 2)).SequenceEqual(u.Q2), "two lists: Next along Q2 after changes");
        }
    }
}
