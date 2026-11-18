import pytest

from webmall_skills.metaskill_webmall.config import META_KEYS
from webmall_skills.metaskill_webmall.graph import (
    EvolutionGraph, IterationRecord, MetaUpdateRecord,
)

META = {k: f"text {k}" for k in META_KEYS}


def g3():
    g = EvolutionGraph()
    g.add_root("skill0", META, 0.50)
    g.add_child("n0000", 1, "skill1", META, 0.60, "ok", "t1", {"change": "a"}, [])
    g.add_child("n0000", 1, "skill2", META, 0.45, "ok", "t2", {"change": "b"}, [])
    g.add_child("n0001", 2, "skill3", META, 0.70, "ok", "t3", {"change": "c"}, ["n0002"])
    return g


def test_archive_rule_is_delta_against_own_parent():
    g = g3()
    assert {n.id for n in g.archive()} == {"n0000", "n0001", "n0003"}
    assert g.nodes["n0002"].status == "not archived"
    assert g.nodes["n0002"].delta == pytest.approx(-0.05)


def test_productivity_is_mean_child_delta():
    g = g3()
    assert g.productivity("n0000") == pytest.approx((0.10 - 0.05) / 2)
    assert g.productivity("n0003") == 0.0


def test_score_eq4_and_novelty_cooling():
    g = g3()
    g.nodes["n0001"].times_selected = 1
    assert g.novelty("n0001") == 0.5
    assert g.score("n0001", (1.0, 0.5, 0.25)) == pytest.approx(0.60 + 0.5 * 0.10 + 0.25 * 0.5)


def test_select_parent_takes_top_of_frontier_and_counts():
    g = g3()
    p = g.select_parent((1.0, 0.5, 0.25), 3)
    assert p.id == "n0003" and p.times_selected == 1
    assert g.score("n0000", (1.0, 0.5, 0.25)) == pytest.approx(0.7625)


def test_status_passthrough_for_leak_and_failed():
    g = g3()
    a = g.add_child("n0000", 3, "s", META, 0.0, "rejected (test_leakage)", "t", {}, [])
    b = g.add_child("n0000", 3, "s", META, 0.0, "failed (no edit)", "t", {}, [])
    assert a.status == "rejected (test_leakage)" and b.status == "failed (no edit)"
    assert a.id not in {n.id for n in g.archive()} and b.id not in {n.id for n in g.archive()}
    c = g.add_child("n0000", 3, "s", META, 0.9, "failed (no edit)", "t", {}, [])
    assert c.status == "failed (no edit)"


def test_branches():
    g = g3()
    expected = {
        "n0003": ({"n0000", "n0001"}, {"n0002"}),
        "n0002": ({"n0000"}, {"n0001", "n0003"}),
        "n0001": ({"n0000", "n0003"}, {"n0002"}),
    }
    for nid, (same, cross) in expected.items():
        assert {n.id for n in g.same_branch(nid)} == same
        assert {n.id for n in g.cross_branch(nid)} == cross
    for nid in g.nodes:
        same = {n.id for n in g.same_branch(nid)}
        cross = {n.id for n in g.cross_branch(nid)}
        assert not same & cross and nid not in cross
    assert g.lineage("n0003") == ["n0000", "n0001", "n0003"]


def test_frontier_ties_by_lower_id():
    g = EvolutionGraph()
    g.add_root("s", META, 0.5)
    g.add_child("n0000", 1, "a", META, 0.6, "ok", "t", {}, [])
    g.add_child("n0000", 2, "b", META, 0.6, "ok", "t", {}, [])
    assert [n.id for n in g.frontier((1.0, 0.0, 0.0), 3)] == ["n0001", "n0002", "n0000"]
    assert g.best().id == "n0001"


def test_best_and_roundtrip(tmp_path):
    g = g3()
    g.nodes["n0001"].times_selected = 2
    g.iterations.append(IterationRecord(1, "n0000", "tag", "an", 2, ["n0001", "n0002"], "done", "mu01"))
    g.meta_updates.append(MetaUpdateRecord("mu01", 2, "n0000", 0.025, "psi", "tag", "an", 2, META, META))
    assert g.best().id == "n0003"
    assert g.completed_iterations() == 1
    p = tmp_path / "graph.json"
    g.save(p)
    h = EvolutionGraph.load(p)
    assert h.nodes == g.nodes and h.iterations == g.iterations and h.meta_updates == g.meta_updates
    assert h.nodes["n0001"].times_selected == 2
    assert not (tmp_path / "graph.json.tmp").exists()
