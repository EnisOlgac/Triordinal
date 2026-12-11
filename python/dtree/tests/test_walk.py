"""The walker along Q1 (walk, next, prev, skip, up, search) for DTree 3, EulerTree and the
two-list DTree: every move checked against Q1, subtree, can_reach and path_to_root on random trees,
also after moves and deletions."""

import random
import unittest

from triordinal.dtree import DTree
from triordinal.dtree.euler import EulerTree
from triordinal.dtree.two_lists import DTree as TwoListDTree

VARIANTS = (("DTree", DTree), ("EulerTree", EulerTree), ("two lists", TwoListDTree))


def random_tree(cls, n, rng, positions="rational"):
    t = cls("T", positions=positions)
    t.insert("n0", "n1")                 # the first call makes n0 the root
    names = ["n0", "n1"]
    for i in range(2, n):
        p = rng.choice(names)
        r = rng.random()
        kids = t.children(p)
        if kids and r < 0.25:
            t.insert_before(rng.choice(kids), f"n{i}")
        elif kids and r < 0.4:
            t.insert_after(rng.choice(kids), f"n{i}")
        else:
            t.insert(p, f"n{i}")
        names.append(f"n{i}")
    return t


class TestWalk(unittest.TestCase):

    def check_tree(self, t, rng, label):
        q1 = t.q1
        pos = {x: i for i, x in enumerate(q1)}
        # forward and backward over everything
        self.assertEqual(list(t.walk()), q1, label)
        w = t.walk(q1[-1])
        back = [w.node]
        while w.prev() is not None:
            back.append(w.node)
        self.assertEqual(back, q1[::-1], label)
        self.assertIsNone(w.node)
        self.assertEqual(w.next(), q1[0])
        for x in rng.sample(q1, min(len(q1), 25)):
            # next / prev are neighbours in Q1
            w = t.walk(x)
            self.assertEqual(w.next(), q1[pos[x] + 1] if pos[x] + 1 < len(q1) else None, label)
            w = t.walk(x)
            self.assertEqual(w.prev(), q1[pos[x] - 1] if pos[x] > 0 else None, label)
            # skip lands just after the block, which is x's subtree
            block = t.subtree(x)
            self.assertEqual(q1[pos[x]:pos[x] + len(block)], block, label)
            w = t.walk(x)
            after = pos[x] + len(block)
            self.assertEqual(w.skip(), q1[after] if after < len(q1) else None, label)
            # up is the parent, and None at the root (staying there)
            w = t.walk(x)
            parent = t.get_parent(x)
            self.assertEqual(w.up(), parent, label)
            self.assertEqual(w.node, parent if parent is not None else x, label)
            # search: a vertex is visited iff holds is true on its path from x; accept filters
            cands = set(rng.sample(q1, min(len(q1), rng.choice((1, 3, 10)))))
            vm = t.vmax(sorted(cands))
            reach_some = getattr(vm, "reaches_some")
            got = list(t.search(x, holds=lambda h: h.name in cands or reach_some(h),
                                accept=lambda h: h.name in cands))
            self.assertEqual(got, [v for v in block if v in cands], label)
            got = list(t.search(x, holds=vm, accept=lambda h: h.name in cands))
            self.assertEqual(got, [v for v in block if v in cands], label)
            keep = {v for v in q1 if rng.random() < 0.7}
            got = list(t.search(x, holds=lambda h: h.name in keep))
            want = [v for v in block if all(a in keep for a in t.path_to_root(v)[:t.path_to_root(v).index(x) + 1])]
            self.assertEqual(got, want, label)
            self.assertEqual(list(t.search(x)), block, label)
            # the walker's handle answers can_reach like the name
            y = rng.choice(q1)
            w = t.walk(x)
            self.assertEqual(t.can_reach(w.handle, y), t.can_reach(x, y), label)

    def check_moves(self, t, rng, label):
        """A long walk of random moves, each checked against Q1: the ends the walker carries
        must agree with the tree after any sequence of next, skip, up and prev."""
        q1 = t.q1
        pos = {x: i for i, x in enumerate(q1)}
        w = t.walk()
        for _ in range(300):
            x = w.node
            if x is None:
                w = t.walk(rng.choice(q1))
                continue
            r = rng.random()
            if r < 0.45:
                want = q1[pos[x] + 1] if pos[x] + 1 < len(q1) else None
                self.assertEqual(w.next(), want, label)
            elif r < 0.75:
                after = pos[x] + len(t.subtree(x))
                self.assertEqual(w.skip(), q1[after] if after < len(q1) else None, label)
            elif r < 0.9:
                p = t.get_parent(x)
                self.assertEqual(w.up(), p, label)
            else:
                self.assertEqual(w.prev(), q1[pos[x] - 1] if pos[x] > 0 else None, label)

    def test_random_trees(self):
        for name, cls in VARIANTS:
            for positions in ("rational", "integer"):
                for seed in range(8):
                    rng = random.Random(seed)
                    t = random_tree(cls, rng.choice((2, 3, 5, 30, 120)), rng, positions)
                    self.check_tree(t, rng, f"{name} {positions} seed {seed}")
                    self.check_moves(t, rng, f"{name} {positions} seed {seed}")

    def test_after_changes(self):
        for name, cls in VARIANTS:
            for seed in range(6):
                rng = random.Random(100 + seed)
                t = random_tree(cls, 80, rng)
                for _ in range(20):
                    q1 = t.q1
                    if len(q1) < 3:
                        break
                    x = rng.choice(q1[1:])
                    if rng.random() < 0.5:
                        targets = [y for y in q1 if y != x and not t.can_reach(x, y)]
                        t.cut_n_paste(x, rng.choice(targets))
                    else:
                        t.delete_subtree(x) if rng.random() < 0.5 else t.delete(x)
                self.check_tree(t, rng, f"{name} after changes, seed {seed}")
                self.check_moves(t, rng, f"{name} after changes, seed {seed}")

    def test_walker_survives_changes_elsewhere(self):
        for name, cls in VARIANTS:
            t = random_tree(cls, 40, random.Random(7))
            x = t.q1[10]
            w = t.walk(x)
            for i in range(20):
                t.insert("n0", f"new{i}")
            self.assertEqual(w.node, x, name)
            q1 = t.q1
            self.assertEqual(w.next(), q1[q1.index(x) + 1], name)

    def test_carried_ends_after_a_change(self):
        """The walker remembers block ends while it walks; a change to the tree must not leave it
        with a stale one (a new sibling right after the current vertex moves its block's end)."""
        for name, cls in VARIANTS:
            for seed in range(20):
                rng = random.Random(seed)
                t = random_tree(cls, 60, rng)
                w = t.walk()
                for _ in range(rng.randrange(1, 40)):
                    if w.next() is None:
                        break
                x = w.node
                if x is None or t.get_parent(x) is None:
                    continue
                t.insert_after(x, "fresh")
                q1 = t.q1
                after = q1.index(x) + len(t.subtree(x))
                self.assertEqual(q1[after], "fresh", name)
                self.assertEqual(w.skip(), "fresh", name)
                self.assertEqual(w.skip(), q1[after + 1 + len(t.subtree("fresh")) - 1] if after + 1 < len(q1) else None, name)

    def test_empty_and_single(self):
        for name, cls in VARIANTS:
            t = cls("E")
            w = t.walk()
            self.assertIsNone(w.node, name)
            self.assertEqual(list(w), [], name)
            t.insert("r", "a")
            t.delete("a")                    # a tree of one vertex
            self.assertEqual(list(t.walk()), ["r"], name)
            w = t.walk("r")
            self.assertIsNone(w.skip(), name)
            w = t.walk("r")
            self.assertIsNone(w.up(), name)
            self.assertEqual(w.node, "r", name)
            self.assertEqual(list(t.search("r")), ["r"], name)
            self.assertEqual(list(t.search()), ["r"], name)


if __name__ == "__main__":
    unittest.main()
