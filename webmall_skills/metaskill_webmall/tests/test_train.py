import json
from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest

from webmall_skills.metaskill_webmall.config import META_KEYS, load_config, load_meta
from webmall_skills.metaskill_webmall.graph import EvolutionGraph
from webmall_skills.metaskill_webmall.rollouts import Rollouts, ValResult, make_adapter
from webmall_skills.metaskill_webmall.tests.test_fast_loop import FakeRollouts as FastRollouts
from webmall_skills.metaskill_webmall import train as train_mod
from webmall_skills.metaskill_webmall.train import provenance as real_provenance
from webmall_skills.metaskill_webmall.train import run, run_and_stop, with_retries
from webmall_skills.paths import resolve
from webmall_skills.skillopt_webmall.budget import BudgetExceeded
from webmall_skills.skillopt_webmall.tests.test_adapter import outcome
from webmall_skills.skillopt_webmall.trajectory import StepView


class FakeLLM:
    """Canned reply per stage for both loops; evolver replies append a counter line."""

    def __init__(self):
        self.calls = []
        self.n = 0

    def __call__(self, system, user, stage):
        self.calls.append(stage)
        if stage in ("c4_analyzer", "c4_analyzer_meta"):
            return json.dumps({"tag": "tag", "analysis": "A", "target": "psi" if "meta" in stage else "skill"})
        if stage in ("c4_retriever", "c4_retriever_meta"):
            return json.dumps({"selected": []})
        if stage in ("c4_allocator", "c4_allocator_meta"):
            return json.dumps({"k": 1})
        if stage in ("c4_proposer", "c4_proposer_meta"):
            return json.dumps({"target_section": "S", "change": "c", "rationale": "r"})
        if stage in ("c4_evolver", "c4_evolver_meta"):
            doc = user.split("```markdown\n", 1)[1].split("\n```", 1)[0]
            self.n += 1
            return f"```markdown\n{doc}\nextra {self.n}\n```"
        raise AssertionError(stage)


class Rolls(FastRollouts):
    def __init__(self, interrupt_at=None, budget_at=None):
        super().__init__()
        self.interrupt_at, self.budget_at = interrupt_at, budget_at
        self.adapter = type("A", (), {"budget": type("B", (), {"saves": 0, "save": lambda s: setattr(s, "saves", s.saves + 1)})()})()

    def val(self, skill, out_dir):
        if self.interrupt_at and f"it{self.interrupt_at:02d}" in str(out_dir):
            self.interrupt_at = None
            raise KeyboardInterrupt
        if self.budget_at and f"it{self.budget_at:02d}" in str(out_dir):
            raise BudgetExceeded("over budget")
        v = super().val(skill, out_dir)
        return ValResult(0.5 + 0.01 * skill.count("extra"), [], False)


@pytest.fixture(autouse=True)
def fake_provenance(monkeypatch):
    monkeypatch.setattr(train_mod, "provenance", lambda: {"repo_commit": "abc", "started_at": "t0"})


def cfg():
    return replace(load_config(), iterations=5, meta_horizon=2, k_max=1, k_init=1)


def test_five_iterations_meta_updates_after_2_and_4(tmp_path):
    ro = Rolls()
    assert run_and_stop(cfg(), tmp_path, FakeLLM(), ro) == 0
    g = EvolutionGraph.load(tmp_path / "graph.json")
    assert g.completed_iterations() == 5
    assert [r.iteration for r in g.meta_updates] == [2, 4]
    assert (tmp_path / "best_skill.md").read_text() == g.best().skill
    conf = json.loads((tmp_path / "config.json").read_text())
    assert conf["iterations"] == 5 and conf["provenance"]["repo_commit"] == "abc"
    assert (tmp_path / "meta_updates/mu01").is_dir() and (tmp_path / "iterations/it05").is_dir()
    assert EvolutionGraph.load(tmp_path / "graph.json").completed_iterations() == 5
    assert ro.adapter.budget.saves == 1


def test_children_of_iteration_2_carry_updated_meta(tmp_path):
    g = run(cfg(), tmp_path, FakeLLM(), Rolls())
    rec2 = g.iterations[1]
    mu = g.meta_updates[0]
    assert rec2.children and all(g.nodes[c].meta == mu.meta_after for c in rec2.children)
    rec1 = g.iterations[0]
    assert all(g.nodes[c].meta == g.nodes[rec1.parent].meta for c in rec1.children)


def test_resume_redoes_unfinished_iteration_only(tmp_path):
    ro = Rolls(interrupt_at=3)
    with pytest.raises(KeyboardInterrupt):
        run(cfg(), tmp_path, FakeLLM(), ro)
    assert EvolutionGraph.load(tmp_path / "graph.json").completed_iterations() == 2
    ro2 = Rolls()
    g = run(cfg(), tmp_path, FakeLLM(), ro2)
    assert g.completed_iterations() == 5
    assert sorted({c[1] for c in ro2.train_calls}) == [3, 4, 5]
    counts = Counter(r.parent for r in g.iterations)
    assert all(n.times_selected == counts.get(n.id, 0) for n in g.nodes.values())


def test_budget_stop_writes_best_skill(tmp_path):
    ro = Rolls(budget_at=2)
    assert run_and_stop(cfg(), tmp_path, FakeLLM(), ro) == 3
    assert EvolutionGraph.load(tmp_path / "graph.json").completed_iterations() == 1
    assert (tmp_path / "best_skill.md").exists() and ro.adapter.budget.saves == 1
    ok = Rolls()
    assert run_and_stop(cfg(), tmp_path / "ok", FakeLLM(), ok) == 0


def test_root_val_reuses_cache(tmp_path):
    c = replace(cfg(), iterations=0)
    calls = []

    def run_fn(task_ids, skill_text, skill_name, study_dir, n_jobs):
        calls.append(list(task_ids))
        return {t: tmp_path / "exp" / t for t in task_ids}

    kw = dict(run_fn=run_fn, outcome_fn=lambda d, t: outcome(t, 0.5),
              steps_fn=lambda d: [StepView(0, "u", "t", "", "click('1')", "", "TREE")],
              cache_dir=str(tmp_path / "cache"), budget_ledger=str(tmp_path / "ledger.json"))
    text = resolve(c.skill_init).read_text(encoding="utf-8")
    pre = Rollouts(make_adapter(c, out_root=tmp_path / "pre", **kw), c)
    pre.val(text, tmp_path / "prefill")
    n = len(calls)
    assert n > 0
    ro = Rollouts(make_adapter(c, out_root=tmp_path / "o", **kw), c)
    g = run(c, tmp_path / "o", FakeLLM(), ro)
    assert len(calls) == n
    assert g.nodes["n0000"].utility == pytest.approx(0.04 * 0.5)


def test_run_and_stop_saves_budget_on_error_and_interrupt(tmp_path):
    class Boom(Rolls):
        def val(self, skill, out_dir):
            raise RuntimeError("boom")

    ro = Boom()
    with pytest.raises(RuntimeError):
        run_and_stop(cfg(), tmp_path, FakeLLM(), ro)
    assert ro.adapter.budget.saves == 1
    ro2 = Rolls(interrupt_at=1)
    with pytest.raises(KeyboardInterrupt):
        run_and_stop(cfg(), tmp_path / "k", FakeLLM(), ro2)
    assert ro2.adapter.budget.saves == 1


def test_with_retries_fails_twice_then_succeeds():
    calls, sleeps = [], []

    def fn():
        calls.append(1)
        if len(calls) < 3:
            raise ValueError("flaky")
        return "ok"

    assert with_retries(fn, (60, 120, 300), sleeps.append) == "ok"
    assert len(calls) == 3 and sleeps == [60, 120]


def test_with_retries_reraises_after_last_attempt_and_not_keyboard_interrupt():
    sleeps, calls = [], []

    def always():
        calls.append(1)
        raise ValueError("down")

    with pytest.raises(ValueError):
        with_retries(always, (60, 120, 300), sleeps.append)
    assert len(calls) == 4 and sleeps == [60, 120, 300]

    def interrupted():
        raise KeyboardInterrupt

    sleeps.clear()
    with pytest.raises(KeyboardInterrupt):
        with_retries(interrupted, (60,), sleeps.append)
    assert sleeps == []


def test_retry_defaults_are_injectable():
    assert train_mod.RETRY_DELAYS == (60, 120, 300) and callable(train_mod._sleep)


def test_config_json_provenance_and_resume_diff(tmp_path, capsys):
    run(replace(cfg(), iterations=0), tmp_path, FakeLLM(), Rolls())
    first = json.loads((tmp_path / "config.json").read_text())
    assert first["provenance"] == {"repo_commit": "abc", "started_at": "t0"}
    # same config on resume: nothing new
    run(replace(cfg(), iterations=0), tmp_path, FakeLLM(), Rolls())
    assert not list(tmp_path.glob("config_resume_*.json"))
    # changed config: config_resume_1, then _2
    run(replace(cfg(), iterations=0, seed=7), tmp_path, FakeLLM(), Rolls())
    assert "warning" in capsys.readouterr().out
    r1 = json.loads((tmp_path / "config_resume_1.json").read_text())
    assert r1["seed"] == 7 and "provenance" in r1
    run(replace(cfg(), iterations=0, seed=8), tmp_path, FakeLLM(), Rolls())
    assert (tmp_path / "config_resume_2.json").exists()
    assert json.loads((tmp_path / "config.json").read_text())["seed"] == first["seed"]


def test_real_provenance_shape():
    p = real_provenance()
    assert {"repo_commit", "agentlab_commit", "browsergym_commit", "started_at"} <= p.keys()
    assert p["optimizer_temperature"] is None and "provider default" in p["optimizer_temperature_note"]
    assert p["repo_commit"] is None or len(p["repo_commit"]) == 40


def test_redone_meta_update_dir_is_cleaned(tmp_path):
    stale = tmp_path / "meta_updates" / "mu01" / "stale.txt"
    stale.parent.mkdir(parents=True)
    stale.write_text("old")
    run(cfg(), tmp_path, FakeLLM(), Rolls())
    assert not stale.exists() and (tmp_path / "meta_updates/mu01/meta_failure_trace.txt").exists()
