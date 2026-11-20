import pytest

from webmall_skills.metaskill_webmall.config import META_KEYS, load_config, load_meta, write_meta
from webmall_skills.paths import resolve


def test_c4_yaml_matches_spec():
    c = load_config()
    assert (c.model, c.iterations, c.meta_horizon, c.k_max, c.k_init) == ("z-ai/glm-5.3-flash", 5, 2, 2, 2)
    assert c.eta == (1.0, 0.5, 0.25) and c.frontier_size == 3
    assert (c.p_cross, c.l_same, c.l_cross, c.overfetch) == (0.2, 3, 2, 3)
    assert (c.train_batch_size, c.seed, c.gate_mixed_weight) == (13, 42, 0.04)
    assert c.skill_init == "webmall_skills/skills/lite/SKILL.md"
    assert c.split_dir == "webmall_skills/split/split_v2"
    assert (c.budget_usd, c.budget_ledger) == (15.0, "skillopt_results/c4_ledger.json")
    assert c.cache_dir == "skillopt_results/rollout_cache_h12"
    assert (c.price_input_per_m, c.price_output_per_m, c.n_jobs) == (0.04, 0.10, 5)


def test_overrides_and_unknown_key():
    assert load_config(overrides={"iterations": 1}).iterations == 1
    with pytest.raises(KeyError):
        load_config(overrides={"nope": 1})


def test_k_init_must_lie_in_range():
    with pytest.raises(ValueError):
        load_config(overrides={"k_init": 3})   # k_init > k_max


def test_meta_init_has_five_nonempty_policies(tmp_path):
    meta = load_meta(resolve(load_config().meta_init_dir))
    assert set(meta) == set(META_KEYS) and all(len(t) > 200 for t in meta.values())
    write_meta(meta, tmp_path)
    assert load_meta(tmp_path) == meta


def test_qwen_config_differs_from_c4_only_in_model_ledger_cache_and_prices():
    from webmall_skills.metaskill_webmall.config import C4_CONFIG
    glm = load_config()
    qwen = load_config(C4_CONFIG.with_name("c4_qwen37.yaml"))
    changed = {k for k in glm.__dataclass_fields__ if getattr(glm, k) != getattr(qwen, k)}
    assert changed == {"model", "budget_ledger", "cache_dir", "price_input_per_m", "price_output_per_m"}
    assert qwen.model == "qwen/qwen3.7-flash"
    assert qwen.cache_dir == "skillopt_results/rollout_cache_qwen37_h12"
    assert (qwen.price_input_per_m, qwen.price_output_per_m) == (0.03, 0.13)
