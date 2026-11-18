import random

import pytest

from webmall_skills.metaskill_webmall.config import load_config
from webmall_skills.paths import resolve
from webmall_skills.metaskill_webmall.rollouts import (Rollouts, make_adapter, train_batch_ids,
                                                       utility)
from webmall_skills.skillopt_webmall.leakage import build_test_blocklist
from webmall_skills.skillopt_webmall.tests.test_adapter import outcome
from webmall_skills.skillopt_webmall.trajectory import StepView
from webmall_skills.split.make_split import SPLIT_V2_DIR, load_items


@pytest.fixture
def fake_rollouts(tmp_path):
    calls = []

    def run_fn(task_ids, skill_text, skill_name, study_dir, n_jobs):
        calls.append(list(task_ids))
        return {t: tmp_path / "exp" / t for t in task_ids}

    cfg = load_config()
    a = make_adapter(cfg, out_root=tmp_path, run_fn=run_fn, outcome_fn=lambda d, t: outcome(t, 0.5),
                     steps_fn=lambda d: [StepView(0, "u", "t", "", "click('1')", "", "TREE")],
                     cache_dir=str(tmp_path / "cache"), budget_ledger=str(tmp_path / "ledger.json"))
    r = Rollouts(a, cfg)
    r.calls = calls
    return r


def test_utility_mixed():
    assert utility([{"hard": 1, "soft": 1.0}, {"hard": 0, "soft": 0.5}], 0.04) == pytest.approx(
        0.96 * 0.5 + 0.04 * 0.75)


def test_train_batches_cover_all_26_in_two_iterations_and_mix_categories():
    items = load_items("train", SPLIT_V2_DIR)
    a, b = (train_batch_ids(items, i, 13, 42) for i in (1, 2))
    assert len(a) == len(b) == 13 and set(a) | set(b) == {i["id"] for i in items}
    assert len({i["category"] for i in items if i["id"] in a}) == 11
    assert train_batch_ids(items, 3, 13, 42) == a


def test_val_uses_all_21_tasks_and_cache(fake_rollouts, tmp_path):
    v = fake_rollouts.val("skill A", tmp_path / "v1")
    assert len(v.results) == 21 and not v.leaked
    assert v.utility == pytest.approx(0.04 * 0.5)   # cr=0, f1=0.5
    n = len(fake_rollouts.calls)
    fake_rollouts.val("skill A", tmp_path / "v2")
    assert len(fake_rollouts.calls) == n


def test_val_flags_leak(fake_rollouts, tmp_path):
    slug = sorted(build_test_blocklist(SPLIT_V2_DIR).slugs)[0]
    v = fake_rollouts.val(f"Prefer /product/{slug}/ when in doubt.", tmp_path / "v")
    assert v.leaked and v.utility == 0.0 and fake_rollouts.calls == []


def test_worst_and_all_passed():
    rng = random.Random(0)
    rs = [{"task_id": "a", "hard": 1, "soft": 1.0}, {"task_id": "b", "hard": 0, "soft": 0.5},
          {"task_id": "c", "hard": 0, "soft": 0.2}]
    assert Rollouts.worst(rs, rng)["task_id"] == "c"
    assert Rollouts.worst([rs[0]], rng) is None


def test_train_and_failure_trace(fake_rollouts, tmp_path):
    res = fake_rollouts.train("skill A", 1, tmp_path / "t")
    assert len(res) == 13
    trace = fake_rollouts.failure_trace(tmp_path / "t", res[0]["task_id"])
    assert trace.startswith("USER: Task:") and "ASSISTANT:" in trace and "SYSTEM:" in trace


def test_make_adapter_uses_overridden_ledger_and_cache(fake_rollouts, tmp_path):
    a = fake_rollouts.adapter
    assert tmp_path in a.budget.ledger_path.parents
    assert tmp_path in a.cache.root.parents


def test_make_adapter_defaults_to_h11_cache(tmp_path):
    c = load_config()
    a = make_adapter(c, out_root=tmp_path, budget_ledger=str(tmp_path / "ledger.json"))
    assert a.cache.root == resolve(c.cache_dir) and a.cache.root.name == "rollout_cache_h12"


def test_worst_ignores_env_errors():
    rng = random.Random(0)
    rs = [{"task_id": "a", "hard": 1, "soft": 1.0},
          {"task_id": "b", "hard": 0, "soft": 0.0, "env_error": True},
          {"task_id": "c", "hard": 0, "soft": 0.3, "env_error": False}]
    assert Rollouts.worst(rs, rng)["task_id"] == "c"
    assert Rollouts.worst([rs[0], rs[1]], rng) is None
