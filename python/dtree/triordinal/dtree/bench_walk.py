"""Benchmark of the walker along Q1 in DTree 3.0, EulerTree and DTree 2.x (two lists), Python.

    python -m triordinal.dtree.bench_walk [--quick]

Shapes: a random tree, a "comb" (a right spine with a leaf first kid at every spine vertex, the
worst case of DTree 3.0's delimiter climb) and a star. Per operation, in microseconds (best of
three): a full forward walk per vertex, prev per step, skip from random vertices, up per step,
against copying Q1 (q1) per vertex; and a search for 10 random candidates from the root, navigated
(entering a block only if VMax(candidates).reaches_some says one may lie in it) against blind (every
vertex visited), with the number of vertices each one visits.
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
    t.insert("v0", "v1")
    names = ["v0", "v1"]
    if shape == "random":
        for i in range(2, n):
            t.insert(rng.choice(names), f"v{i}")
            names.append(f"v{i}")
    elif shape == "comb":
        spine = "v0"
        i = 2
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


def main() -> None:
    quick = "--quick" in sys.argv
    n = 5_000 if quick else 20_000
    k = 300 if quick else 2_000
    rows = []
    for shape in ("random", "comb", "star"):
        for name, cls in KINDS:
            rng = random.Random(1)
            t, names = build(cls, shape, n, rng)
            nv = len(t.q1)
            starts = [rng.choice(names) for _ in range(k)]
            goals = [rng.choice(names) for _ in range(k)]
            walk_all = best(lambda: sum(1 for _ in t.walk()))
            copy_all = best(lambda: len(t.q1))

            def prev_all():
                w = t.walk(t.q1[-1])
                while w.prev() is not None:
                    pass
            prev = best(prev_all)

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
            cands = set(rng.sample(names, 10))
            vm = t.vmax(sorted(cands))
            visited = [0]

            def holds(h):
                visited[0] += 1
                return h.name in cands or vm.reaches_some(h)
            nav_found = list(t.search(holds=holds, accept=lambda h: h.name in cands))
            nav_visits = visited[0]
            blind_found = [v for v in t.walk() if v in cands]
            assert nav_found == blind_found
            nav = best(lambda: list(t.search(holds=lambda h: h.name in cands or vm.reaches_some(h),
                                             accept=lambda h: h.name in cands)))
            blind = best(lambda: [v for v in t.walk() if v in cands])
            rows.append((shape, name, nv, walk_all / nv * 1e6, copy_all / nv * 1e6, prev / nv * 1e6,
                         skip / k * 1e6, up / up_steps * 1e6, nav * 1e6, nav_visits, blind * 1e6, nv))
            print(f"  {shape} {name} done", file=sys.stderr, flush=True)
    head = ("shape", "variant", "vertices", "walk/vertex", "q1 copy/vertex", "prev/step", "skip",
            "up/step", "search, navigated", "visited", "search, blind", "visited")
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for r in rows:
        print(f"| {r[0]} | {r[1]} | {r[2]:,} | " + " | ".join(f"{x:.2f}" for x in r[3:8]) +
              f" | {r[8]:.0f} | {r[9]:,} | {r[10]:.0f} | {r[11]:,} |")
    print("\nTimes in microseconds, Python " + sys.version.split()[0] + ("; --quick" if quick else ""))


if __name__ == "__main__":
    main()
