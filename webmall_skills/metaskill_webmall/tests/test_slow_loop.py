import json
import random

from webmall_skills.metaskill_webmall.agents import Proposal
from webmall_skills.metaskill_webmall.agents import Diagnosis
from webmall_skills.metaskill_webmall.config import META_KEYS, load_config
from webmall_skills.metaskill_webmall.fast_loop import Child, IterationDraft
from webmall_skills.metaskill_webmall.graph import EvolutionGraph, IterationRecord, MetaUpdateRecord
from webmall_skills.metaskill_webmall.rollouts import ValResult
from webmall_skills.metaskill_webmall.slow_loop import (branch_window, meta_failure_trace,
                                                        meta_productivity, update_meta)


def meta(tag="m"):
    return {k: f"{tag}-{k} " + "policy text\n" * 10 for k in META_KEYS}


def add_iter(g, parent, it, utils):
    ids = []
    for u in utils:
        n = g.add_child(parent, it, f"skill-{it}-{u}", meta(), u, "ok", f"tag{it}",
                        {"change": f"edit{it}"}, [])
        ids.append(n.id)
    g.iterations.append(IterationRecord(it, parent, f"tag{it}", f"an{it}", len(utils), ids, "done", None))
    return ids


def setup():
    """root(0.5) -> a(0.6, it1) -> [b(0.7, it2)]; root -> c(0.4, it1, other branch)."""
    g = EvolutionGraph()
    root = g.add_root("S", meta(), 0.5)
    a, c = [g.add_child(root.id, 1, f"s{u}", meta(), u, "ok", "t", {}, []) for u in (0.6, 0.4)]
    g.iterations.append(IterationRecord(1, root.id, "t1", "a1", 2, [a.id, c.id], "done", None))
    return g, root, a, c


def draft_for(g, parent, it, utils, failed=0):
    pr = Proposal("S", "ch", "r")
    kids = [Child(f"x{u}", pr, ValResult(u, [], False), []) for u in utils]
    kids += [Child(None, None, None, []) for _ in range(failed)]
    return IterationDraft(it, parent, Diagnosis("tg", "an", "skill"), len(kids), kids, "done")


def test_window_is_branch_local_and_includes_current():
    g, root, a, c = setup()
    # iteration 1 children a (on lineage? parent=root yes) and c share parent root: record parent root is on lineage of a.
    add_iter(g, c.id, 2, [0.9])          # parent c: not on lineage of a
    d = draft_for(g, a, 3, [0.65])
    w = branch_window(g, d, 5)
    its = {e["iteration"] for e in w}
    assert its == {1, 3}                 # it2 (other branch) excluded
    cur = [e for e in w if e["iteration"] == 3][0]
    assert abs(cur["children"][0]["delta"] - 0.05) < 1e-9
    past = [e for e in w if e["iteration"] == 1][0]
    assert sorted(round(ch["delta"], 3) for ch in past["children"]) == [-0.1, 0.1]


def test_window_respects_horizon():
    g, root, a, c = setup()
    add_iter(g, a.id, 2, [0.7])
    d = draft_for(g, a, 3, [0.65])
    assert {e["iteration"] for e in branch_window(g, d, 2)} == {3, 2}


def test_productivity_counts_failed_children_as_zero():
    g, root, a, c = setup()
    d = draft_for(g, a, 2, [0.7], failed=1)   # deltas 0.1, 0
    w = branch_window(g, d, 1)
    assert abs(meta_productivity(w) - 0.05) < 1e-9
    assert meta_productivity([]) == 0.0
    statuses = [ch["status"] for ch in w[0]["children"]]
    assert "failed (no edit)" in statuses
    assert "archived" in statuses and "ok" not in statuses


def test_window_labels_non_improving_child_not_archived():
    g, root, a, c = setup()
    w = branch_window(g, draft_for(g, a, 2, [0.5]), 1)
    assert w[0]["children"][0]["status"] == "not archived"


def test_trace_names_roles_and_policies():
    g, root, a, c = setup()
    w = branch_window(g, draft_for(g, a, 2, [0.7]), 2)
    t = meta_failure_trace(w, 0.123, meta())
    for role in ("Analyzer", "Retriever", "Allocator", "Proposer", "Evolver"):
        assert role in t
    for k in META_KEYS:
        assert f"m-{k} " in t
    assert "0.123" in t and "tg" in t


class FakeLLM:
    def __init__(self, target="psi", k=2, evolve_none=(), selected=()):
        self.target, self.k, self.evolve_none, self.selected = target, k, set(evolve_none), selected
        self.calls = []

    def __call__(self, system, user, stage):
        self.calls.append((stage, system, user))
        if stage == "c4_analyzer_meta":
            return json.dumps({"tag": "meta tag", "analysis": "MA", "target": self.target})
        if stage == "c4_retriever_meta":
            return json.dumps({"selected": list(self.selected)})
        if stage == "c4_allocator_meta":
            return json.dumps({"k": self.k})
        if stage == "c4_proposer_meta":
            return json.dumps({"target_section": "S", "change": f"change{len(self.of('c4_proposer_meta'))}",
                               "rationale": "r"})
        if stage == "c4_evolver_meta":
            doc = user.split("```markdown\n", 1)[1].split("\n```", 1)[0]
            if any(f"m-{k} " in doc and k in self.evolve_none for k in META_KEYS):
                return "no fence"
            return f"```markdown\n{doc}\nedited{len(self.of('c4_evolver_meta'))}\n```"
        raise AssertionError(stage)

    def of(self, stage):
        return [c for c in self.calls if c[0] == stage]


def run(g, d, llm, tmp_path, idx=1, seed=0):
    cfg = load_config()
    return update_meta(g, d, llm, cfg, tmp_path / "mu", idx, random.Random(seed))


def test_round_robin_fallback_when_target_is_skill(tmp_path):
    g, root, a, c = setup()
    d = draft_for(g, a, 2, [0.7])
    llm = FakeLLM(target="skill", k=1)
    _, rec = run(g, d, llm, tmp_path, idx=2)
    pu = llm.of("c4_proposer_meta")[0][2]
    assert "Target: psi" not in pu and "Target: sigma" in pu
    assert rec.target == "sigma" and rec.id == "mu02" and rec.parent == a.id
    _, rec = run(g, d, FakeLLM(target="pi", k=1), tmp_path, idx=2)
    assert rec.target == "pi"


def test_all_five_files_edited_and_children_accumulate(tmp_path):
    g, root, a, c = setup()
    d = draft_for(g, a, 2, [0.7])
    llm = FakeLLM(k=2)
    before = dict(a.meta)
    after, rec = run(g, d, llm, tmp_path)
    assert rec.k == 2 and len(llm.of("c4_proposer_meta")) == 10
    assert all(after[k] != before[k] for k in META_KEYS)
    assert all(after[k].count("edited") == 2 for k in META_KEYS)
    assert rec.meta_before == before and rec.meta_after == after
    # round-2 proposer for psi sees the round-1 text of psi
    p2 = llm.of("c4_proposer_meta")[5][2]
    assert "edited" in p2 and "Most implicated component: psi" in p2
    # agents run under the parent's meta, not the evolving files
    assert before["psi"] in llm.of("c4_analyzer_meta")[0][1]
    assert before["pi"] in llm.of("c4_proposer_meta")[7][1]
    for k in (1, 2):
        assert (tmp_path / f"mu/round{k}/analyzer.md").exists()
    assert (tmp_path / "mu/meta_failure_trace.txt").exists()
    assert (tmp_path / "mu/analyzer.json").exists()
    # earlier proposals of the same round passed for diversity
    # earlier = same file's proposals from previous rounds only
    props = llm.of("c4_proposer_meta")
    assert all("Earlier proposals" not in props[i][2] for i in range(5))
    assert all("Earlier proposals" in props[i][2] for i in range(5, 10))


def test_failed_evolve_keeps_file(tmp_path):
    g, root, a, c = setup()
    d = draft_for(g, a, 2, [0.7])
    after, rec = run(g, d, FakeLLM(k=1, evolve_none=("alpha",)), tmp_path)
    assert after["alpha"] == a.meta["alpha"]
    assert after["psi"] != a.meta["psi"]


def test_clamps_k_and_does_not_mutate_graph(tmp_path):
    g, root, a, c = setup()
    d = draft_for(g, a, 2, [0.7])
    n_nodes, n_it, n_mu = len(g.nodes), len(g.iterations), len(g.meta_updates)
    _, rec = run(g, d, FakeLLM(k=9), tmp_path)
    assert rec.k == load_config().k_max
    assert (len(g.nodes), len(g.iterations), len(g.meta_updates)) == (n_nodes, n_it, n_mu)


def test_retrieval_uses_same_branch_meta_updates(tmp_path):
    g, root, a, c = setup()
    g.meta_updates.append(MetaUpdateRecord("mu01", 1, root.id, 0.1, "psi", "meta tag", "x", 1,
                                           meta(), meta()))
    d = draft_for(g, a, 2, [0.7])
    llm = FakeLLM(k=1, selected=["mu01"])
    run(g, d, llm, tmp_path)
    assert "mu01" in llm.of("c4_retriever_meta")[0][2]
    assert "updated psi" in llm.of("c4_proposer_meta")[0][2]


def test_all_children_failed_and_zero_children(tmp_path):
    g, root, a, c = setup()
    d = draft_for(g, a, 2, [], failed=2)
    _, rec = run(g, d, FakeLLM(k=1), tmp_path / "f")
    assert rec.productivity == 0.0
    d0 = IterationDraft(2, a, None, 0, [], "all_passed")
    _, rec0 = run(g, d0, FakeLLM(k=1), tmp_path / "z")
    assert rec0.productivity == 0.0 and rec0.id == "mu01"
