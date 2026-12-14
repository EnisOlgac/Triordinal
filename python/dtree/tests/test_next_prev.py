import pytest
from triordinal.dtree import DTree
from triordinal.dtree.euler import EulerTree
from triordinal.dtree.two_lists import DTree as DTree2

EDGES = [("start","indoor"),("start","outdoor"),("indoor","reading"),("indoor","cooking"),("outdoor","hiking"),("outdoor","cycling"),("hiking","alps")]

def build(cls, **kw):
    t = cls("T", **kw)
    for p, c in EDGES:
        t.insert(p, c)
    return t

def walk(t, qq, back=False):
    seq = list(t.q1) if qq == 1 else list(t.q2)
    i = seq[-1] if back else seq[0]
    out = []
    while i is not None:
        out.append(i)
        i = t.prev(i, qq) if back else t.next(i, qq)
    return out, seq

@pytest.mark.parametrize("cls", [DTree, EulerTree, DTree2])
@pytest.mark.parametrize("positions", ["rational", "integer"])
def test_next_prev_q1(cls, positions):
    t = build(cls, positions=positions)
    fwd, seq = walk(t, 1)
    assert fwd == seq
    back, _ = walk(t, 1, back=True)
    assert back == seq[::-1]
    h = t.get_node("hiking")
    assert t.next(h) == "alps" and t.prev(h) == "outdoor"

@pytest.mark.parametrize("positions", ["rational", "integer"])
def test_next_prev_q2(positions):
    t = build(DTree2, positions=positions)
    fwd, seq = walk(t, 2)
    assert fwd == seq
    back, _ = walk(t, 2, back=True)
    assert back == seq[::-1]

@pytest.mark.parametrize("cls", [DTree, EulerTree])
def test_no_q2(cls):
    t = build(cls)
    with pytest.raises(ValueError):
        t.next("start", 2)
    with pytest.raises(ValueError):
        t.prev("start", 2)

def test_bad_qq():
    t = build(DTree2)
    with pytest.raises(ValueError):
        t.next("start", 3)

def test_loops_with_indices():
    for cls in (DTree, EulerTree, DTree2):
        t = build(cls)
        # leaves: i and i+1 not connected
        out, i = [], t.root
        while i is not None:
            j = t.next(i)
            if j is None or not t.can_reach(i, j):
                out.append(i)
            i = j
        assert out == ["reading", "cooking", "alps", "cycling"]
        # two indices at once: i through indoor's subtree, k through outdoor's
        i, k, pairs = "indoor", "outdoor", []
        while i is not None and k is not None and (i == "indoor" or t.can_reach("indoor", i)) and (k == "outdoor" or t.can_reach("outdoor", k)):
            pairs.append((i, k)); i, k = t.next(i), t.next(k)
        assert pairs == [("indoor","outdoor"),("reading","hiking"),("cooking","alps")]

def test_after_changes():
    for cls in (DTree, EulerTree, DTree2):
        t = build(cls)
        t.cut_n_paste("hiking", "indoor")
        fwd, seq = walk(t, 1)
        assert fwd == seq
        t.delete("cooking")
        fwd, seq = walk(t, 1)
        assert fwd == seq
