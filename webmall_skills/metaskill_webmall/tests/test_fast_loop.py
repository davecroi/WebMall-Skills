import json
import random
from dataclasses import replace
from pathlib import Path

from webmall_skills.metaskill_webmall.config import META_KEYS, load_config
from webmall_skills.metaskill_webmall.fast_loop import commit_iteration, run_iteration
from webmall_skills.metaskill_webmall.graph import EvolutionGraph
from webmall_skills.metaskill_webmall.rollouts import Rollouts, ValResult

PARENT = "# Skill\n" + "base rule\n" * 30
E1 = (PARENT + "extra 1\n").strip()
E2 = (PARENT + "extra 2\n").strip()


class FakeRollouts:
    def __init__(self, utils=None, leaky=(), all_pass=False):
        self.utils = utils or {}
        self.leaky = set(leaky)
        self.all_pass = all_pass
        self.val_calls = []
        self.train_calls = []

    def train(self, skill, iteration, out_dir):
        self.train_calls.append((skill, iteration, Path(out_dir)))
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        if self.all_pass:
            return [{"task_id": "t1", "hard": 1, "soft": 1.0}]
        return [{"task_id": "t1", "hard": 1, "soft": 1.0}, {"task_id": "t2", "hard": 0, "soft": 0.1}]

    def val(self, skill, out_dir):
        self.val_calls.append((skill, Path(out_dir)))
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        return ValResult(0.0 if skill in self.leaky else self.utils.get(skill, 0.5), [], skill in self.leaky)

    worst = staticmethod(Rollouts.worst)

    @staticmethod
    def failure_trace(out_dir, task_id):
        return f"TRACE of {task_id}"


class FakeLLM:
    """Canned reply per stage; the evolver returns PARENT + a counter-specific line."""

    def __init__(self, k=2, selected=(), evolve_same=False):
        self.k = k
        self.selected = list(selected)
        self.evolve_same = evolve_same
        self.calls = []
        self.n_evolve = 0

    def __call__(self, system, user, stage):
        self.calls.append((stage, user))
        if stage == "c4_analyzer":
            return json.dumps({"tag": "checkout form skipped", "analysis": "A", "target": "skill"})
        if stage == "c4_retriever":
            return json.dumps({"selected": self.selected})
        if stage == "c4_allocator":
            return json.dumps({"k": self.k})
        if stage == "c4_proposer":
            n = sum(1 for s, _ in self.calls if s == "c4_proposer")
            return json.dumps({"target_section": "S", "change": f"change {n}", "rationale": "r"})
        if stage == "c4_evolver":
            self.n_evolve += 1
            body = PARENT if self.evolve_same else PARENT + f"extra {self.n_evolve}\n"
            return f"```markdown\n{body}```"
        raise AssertionError(stage)

    def user_of(self, stage, idx=0):
        return [u for s, u in self.calls if s == stage][idx]


def meta(tag="m"):
    return {k: f"{tag}-{k}" for k in META_KEYS}


def setup(utility=0.5):
    g = EvolutionGraph()
    root = g.add_root(PARENT, meta(), utility)
    return g, root


def cfg():
    return load_config()


def run(g, parent, rollouts, llm, tmp_path, rng=None, config=None, iteration=1):
    return run_iteration(g, parent, iteration, rollouts, llm, config or cfg(), tmp_path / "it1",
                         rng or random.Random(0))


def test_k_children_from_same_parent_scored_on_val(tmp_path):
    g, root = setup()
    ro = FakeRollouts({E1: 0.55, E2: 0.6})
    d = run(g, root, ro, FakeLLM(k=2), tmp_path)
    assert d.k == 2 and len(d.children) == 2 and len(ro.val_calls) == 2
    assert ro.train_calls[0][0] == PARENT and ro.train_calls[0][1] == 1
    rec = commit_iteration(g, d, meta("new"), None)
    kids = [g.nodes[i] for i in rec.children]
    assert [k.parent for k in kids] == [root.id, root.id]
    assert d.outcome == "done" and rec.k == 2 and rec.tag == "checkout form skipped"
    assert g.iterations == [rec] and rec.parent == root.id
    assert (tmp_path / "it1/analyzer.json").exists() and (tmp_path / "it1/retriever.json").exists()
    assert (tmp_path / "it1/allocator.json").exists()
    assert (tmp_path / "it1/children/k1/proposal.json").exists()
    assert ro.val_calls[0][1] == tmp_path / "it1/children/k1/val"


def test_run_iteration_does_not_mutate_graph(tmp_path):
    g, root = setup()
    ro = FakeRollouts({E1: 0.55, E2: 0.6})
    run(g, root, ro, FakeLLM(k=2), tmp_path)
    assert len(g.nodes) == 1 and g.iterations == [] and root.times_selected == 0


def test_children_archived_only_if_better_than_parent(tmp_path):
    g, root = setup(0.5)
    ro = FakeRollouts({E1: 0.55, E2: 0.5})
    d = run(g, root, ro, FakeLLM(k=2), tmp_path)
    rec = commit_iteration(g, d, meta(), None)
    assert [g.nodes[i].status for i in rec.children] == ["archived", "not archived"]


def test_all_passed_iteration_has_no_children(tmp_path):
    g, root = setup()
    ro = FakeRollouts(all_pass=True)
    llm = FakeLLM()
    d = run(g, root, ro, llm, tmp_path)
    assert d.outcome == "all_passed" and d.children == [] and d.diagnosis is None and d.k == 0
    assert llm.calls == [] and ro.val_calls == []
    rec = commit_iteration(g, d, meta(), None)
    assert rec.outcome == "all_passed" and rec.children == [] and len(g.nodes) == 1


def test_failed_edit_costs_no_rollouts(tmp_path):
    g, root = setup()
    ro = FakeRollouts()
    d = run(g, root, ro, FakeLLM(k=1, evolve_same=True), tmp_path)
    assert ro.val_calls == [] and d.children[0].skill is None and d.children[0].proposal is not None
    rec = commit_iteration(g, d, meta(), None)
    n = g.nodes[rec.children[0]]
    assert n.status == "failed (no edit)" and n.utility == root.utility and n.delta == 0.0
    assert n.skill == root.skill and n.edit["change"] == "change 1"


def test_leaky_child_labelled_and_not_archived(tmp_path):
    g, root = setup()
    ro = FakeRollouts(leaky={E1})
    d = run(g, root, ro, FakeLLM(k=1), tmp_path)
    rec = commit_iteration(g, d, meta(), None)
    n = g.nodes[rec.children[0]]
    assert n.status == "rejected (test_leakage)" and n.utility == 0.0
    assert n not in g.archive()


def test_cross_branch_pool_only_with_probability(tmp_path):
    g, root = setup()
    # one same-branch child and two cross-branch nodes under another root-child
    a = g.add_child(root.id, 1, "sa", meta(), 0.6, "ok", "checkout form", {"change": "ca"}, [])
    b = g.add_child(root.id, 1, "sb", meta(), 0.7, "ok", "checkout form", {"change": "cb"}, [])
    c = g.add_child(b.id, 2, "sc", meta(), 0.8, "ok", "checkout form", {"change": "cc"}, [])
    # parent a (R10): same branch = ancestors {root} + own children (none); cross = b, c
    assert {n.id for n in g.cross_branch(a.id)} == {b.id, c.id}
    class Half:
        def random(self):
            return 0.5
        def choice(self, xs):
            return xs[0]
    llm = FakeLLM(k=1)
    run(g, a, FakeRollouts({E1: 0.5}), llm, tmp_path, rng=Half())
    user = llm.user_of("c4_retriever")
    assert c.id not in user and root.id not in user
    class Low:
        def random(self):
            return 0.1
        def choice(self, xs):
            return xs[0]
    llm = FakeLLM(k=1)
    run(g, a, FakeRollouts({E1: 0.5}), llm, tmp_path, rng=Low())
    user = llm.user_of("c4_retriever")
    assert c.id in user and root.id not in user


def test_children_carry_meta_for_children(tmp_path):
    g, root = setup()
    ro = FakeRollouts({E1: 0.55, E2: 0.6})
    d = run(g, root, ro, FakeLLM(k=2), tmp_path)
    new = meta("new")
    rec = commit_iteration(g, d, new, "mu01")
    assert all(g.nodes[i].meta == new for i in rec.children)
    assert root.meta == meta() and rec.meta_update == "mu01"


def test_inspirations_recent_deltas_and_sequential_proposals(tmp_path):
    g, root = setup()
    old = g.add_child(root.id, 1, "s1", meta(), 0.6, "ok", "checkout form skipped", {"change": "OLDCHANGE"}, [])
    ro = FakeRollouts({E1: 0.7, E2: 0.7})
    llm = FakeLLM(k=2, selected=[old.id])
    d = run(g, root, ro, llm, tmp_path)
    assert all(c.inspirations == [old.id] for c in d.children)
    assert "OLDCHANGE" in llm.user_of("c4_proposer", 0)
    assert "change 1" in llm.user_of("c4_proposer", 1)
    assert "+0.100" in llm.user_of("c4_allocator")


def test_rerun_clears_stale_out_dir(tmp_path):
    g, root = setup()
    stale = tmp_path / "it1/children/k1/val"
    stale.mkdir(parents=True)
    (stale / "leakage_report.json").write_text("{}")
    run(g, root, FakeRollouts(all_pass=True), FakeLLM(), tmp_path)
    assert not stale.exists()
