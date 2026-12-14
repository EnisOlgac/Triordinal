"""next(v, qq) and prev(v, qq): index-style steps along Q1 (and Q2 in the two-list DTree), for DTree 3.0,
EulerTree and the two-list DTree."""

import unittest

from triordinal.dtree import DTree
from triordinal.dtree.euler import EulerTree
from triordinal.dtree.two_lists import DTree as DTree2

EDGES = [("start", "indoor"), ("start", "outdoor"), ("indoor", "reading"), ("indoor", "cooking"),
         ("outdoor", "hiking"), ("outdoor", "cycling"), ("hiking", "alps")]


def build(cls, **kw):
    t = cls("T", **kw)
    for p, c in EDGES:
        t.insert(p, c)
    return t


def steps(first, step):
    out, i = [], first
    while i is not None:
        out.append(i)
        i = step(i)
    return out


class NextPrevTest(unittest.TestCase):

    def test_q1_all_variants(self):
        for cls in (DTree, EulerTree, DTree2):
            for positions in ("rational", "integer"):
                with self.subTest(cls=cls.__name__, positions=positions):
                    t = build(cls, positions=positions)
                    q = list(t.q1)
                    self.assertEqual(steps(q[0], t.next), q)
                    self.assertEqual(steps(q[-1], t.prev), q[::-1])
                    h = t.get_node("hiking")
                    self.assertEqual((t.next(h), t.prev(h)), ("alps", "outdoor"))

    def test_q2_two_lists(self):
        for positions in ("rational", "integer"):
            t = build(DTree2, positions=positions)
            q = list(t.q2)
            self.assertEqual(steps(q[0], lambda v: t.next(v, 2)), q)
            self.assertEqual(steps(q[-1], lambda v: t.prev(v, qq=2)), q[::-1])

    def test_no_q2(self):
        for cls in (DTree, EulerTree):
            t = build(cls)
            with self.assertRaises(ValueError):
                t.next("start", 2)
            with self.assertRaises(ValueError):
                t.prev("start", 2)
        with self.assertRaises(ValueError):
            build(DTree2).next("start", 3)

    def test_is_left_of(self):
        for cls in (DTree, EulerTree, DTree2):
            for positions in ("rational", "integer"):
                t = build(cls, positions=positions)
                lists = [(1, list(t.q1))] + ([(2, list(t.q2))] if cls is DTree2 else [])
                for qq, q in lists:
                    for a in q:
                        for b in q:
                            left = q.index(a) < q.index(b)
                            self.assertEqual(t.is_left_of(a, b, qq), left, (cls.__name__, qq, a, b))
                            self.assertEqual(t.is_right_of(b, a, qq), left)
                self.assertTrue(t.is_left_of(t.get_node("start"), t.get_node("alps")))
                if cls is not DTree2:
                    with self.assertRaises(ValueError):
                        t.is_left_of("start", "alps", 2)

    def test_loops_with_indices(self):
        for cls in (DTree, EulerTree, DTree2):
            t = build(cls)
            out, i = [], t.root
            while i is not None:                       # leaves: i and i+1 not connected
                j = t.next(i)
                if j is None or not t.can_reach(i, j):
                    out.append(i)
                i = j
            self.assertEqual(out, ["reading", "cooking", "alps", "cycling"])
            i, k, pairs = t.next("indoor"), t.next("outdoor"), []
            while i is not None and k is not None and t.can_reach("indoor", i) and t.can_reach("outdoor", k):
                pairs.append((i, k))
                i, k = t.next(i), t.next(k)
            self.assertEqual(pairs, [("reading", "hiking"), ("cooking", "alps")])

    def test_after_changes(self):
        for cls in (DTree, EulerTree, DTree2):
            t = build(cls)
            t.cut_n_paste("hiking", "indoor")
            t.delete("cooking")
            q = list(t.q1)
            self.assertEqual(steps(q[0], t.next), q)
            self.assertEqual(steps(q[-1], t.prev), q[::-1])
        t = build(DTree2)
        t.cut_n_paste("hiking", "indoor")
        q = list(t.q2)
        self.assertEqual(steps(q[0], lambda v: t.next(v, 2)), q)


if __name__ == "__main__":
    unittest.main()
