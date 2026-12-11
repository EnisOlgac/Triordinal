"""Benchmark of the walker along Q1 in DTree 3.0, EulerTree and DTree 2.x (two lists), Python.

    python -m triordinal.dtree.bench_walk [--quick]

Shapes:

* hierarchy: a tree built on purpose, as a decision tree or a taxonomy is: every vertex of the first
  four levels has ten kids (an answer per kid), 11,111 vertices;
* random: kids attached to random vertices;
* comb: a right spine with a leaf first kid at every spine vertex (the deepest tree);
* star: one root with every other vertex as its kid (the flattest tree).

Moves, per operation in microseconds (best of three): a forward walk per vertex, skip, up per step.

Searches from the root, each with the vertices it visits:

* navigated, constructed goal: ``search(holds=tree.vmax(goals))``; the goals are kept in Q1 order
  and one pointer follows the walk, the end of each block is carried by the walker;
* navigated, test: ``search(holds=lambda h: h.name in goals or vm.reaches_some(h))``, an arbitrary
  test on each vertex (here one that looks up the end of the block in the tree);
* blind: every vertex walked, the goals picked out;
* chained: a copy of Q1 (``tree.q1``), the goals picked out.

Goals: in the hierarchy, (path) one leaf, the answer to four questions; (group) the 100 leaves
that share two answers, at levels 1 and 3; (scattered) 10 random vertices. In the other shapes,
10 random vertices.
"""

from __future__ import annotations

import gc
import random
import sys
import time

from triordinal.dtree import DTree
from triordinal.dtree.euler import EulerTree
from triordinal.dtree.two_lists import DTree as DTree2

KINDS = (("DTree 3.0", DTree), ("EulerTree", EulerTree), ("DTree 2.x (two lists)", DTree2))


def build(cls, shape, n, rng):
    t = cls("W")
    if shape == "hierarchy":
        t.insert("r", "r0")
        names, level = ["r", "r0"], ["r"]
        for _ in range(4):
            nxt = []
            for p in level:
                for a in range(10):
                    c = f"{p}{a}"
                    if c != "r0":
                        t.insert(p, c)
                        names.append(c)
                    nxt.append(c)
            level = nxt
        return t, names
    t.insert("v0", "v1")
    names = ["v0", "v1"]
    if shape == "random":
        for i in range(2, n):
            t.insert(rng.choice(names), f"v{i}")
            names.append(f"v{i}")
    elif shape == "comb":
        spine, i = "v0", 2
        while i + 1 < n:
            t.insert(spine, f"v{i}")          # a leaf first kid
            t.insert(spine, f"v{i + 1}")      # the next spine vertex
            names += [f"v{i}", f"v{i + 1}"]
            spine = f"v{i + 1}"
            i += 2
    else:                                     # star
        for i in range(2, n):
            t.insert("v0", f"v{i}")
            names.append(f"v{i}")
    return t, names


def best(fn, runs=3):
    out = []
    for _ in range(runs):
        gc.collect()
        t0 = time.perf_counter()
        fn()
        out.append(time.perf_counter() - t0)
    return min(out)


def goal_sets(shape, names, rng):
    if shape == "hierarchy":
        leaves = [v for v in names if len(v) == 5]
        return [("path", {"r3141"}),
                ("group", {v for v in leaves if v[1] == "2" and v[3] == "7"}),
                ("scattered", set(rng.sample(names, 10)))]
    return [("scattered", set(rng.sample(names, 10)))]


def main() -> None:
    quick = "--quick" in sys.argv
    n = 5_000 if quick else 20_000
    k = 300 if quick else 2_000
    moves, searches = [], []
    for shape in ("hierarchy", "random", "comb", "star"):
        for name, cls in KINDS:
            rng = random.Random(1)
            t, names = build(cls, shape, n, rng)
            nv = len(t.q1)
            starts = [rng.choice(names) for _ in range(k)]
            walk_all = best(lambda: sum(1 for _ in t.walk()))

            def skips():
                for s in starts:
                    t.walk(s).skip()
            skip = best(skips)

            def ups():
                c = 0
                for s in starts[:200]:
                    w = t.walk(s)
                    while w.up() is not None:
                        c += 1
                return c
            up_steps = max(1, ups())
            up = best(ups)
            moves.append((shape, name, nv, walk_all / nv * 1e6, skip / k * 1e6, up / up_steps * 1e6))
            for gname, goals in goal_sets(shape, names, rng):
                vm = t.vmax(sorted(goals))
                want = [v for v in t.q1 if v in goals]
                count = [0]

                def counted(h):
                    count[0] += 1
                    return h.name in goals or vm.reaches_some(h)
                assert list(t.search(holds=counted, accept=lambda h: h.name in goals)) == want
                visits = count[0]
                assert list(t.search(holds=vm, accept=lambda h: h.name in goals)) == want
                nav = best(lambda: list(t.search(holds=vm, accept=lambda h: h.name in goals)))
                test = best(lambda: list(t.search(holds=lambda h: h.name in goals or vm.reaches_some(h),
                                                  accept=lambda h: h.name in goals)))
                blind = best(lambda: [v for v in t.walk() if v in goals])
                chained = best(lambda: [v for v in t.q1 if v in goals])
                searches.append((shape, gname, len(goals), name, nav * 1e6, test * 1e6, visits,
                                 blind * 1e6, chained * 1e6, nv))
            print(f"  {shape} {name} done", file=sys.stderr, flush=True)
    print("Moves (µs per operation)\n")
    head = ("shape", "variant", "vertices", "walk/vertex", "skip", "up/step")
    print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for r in moves:
        print(f"| {r[0]} | {r[1]} | {r[2]:,} | " + " | ".join(f"{x:.2f}" for x in r[3:]) + " |")
    print("\nSearches from the root (µs per search)\n")
    head = ("shape", "goals", "variant", "navigated, constructed goal", "navigated, test", "visited",
            "blind walk", "chained (Q1 copy)", "visited")
    print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for r in searches:
        print(f"| {r[0]} | {r[1]} ({r[2]}) | {r[3]} | {r[4]:,.0f} | {r[5]:,.0f} | {r[6]:,} | "
              f"{r[7]:,.0f} | {r[8]:,.0f} | {r[9]:,} |")
    print("\nPython " + sys.version.split()[0] + ("; --quick" if quick else ""))


if __name__ == "__main__":
    main()
