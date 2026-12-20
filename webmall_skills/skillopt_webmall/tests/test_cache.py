from webmall_skills.skillopt_webmall.cache import RolloutCache


def test_roundtrip_and_misses(tmp_path):
    c = RolloutCache(tmp_path)
    assert c.get("skill A", "T1", 0) is None
    c.put("skill A", "T1", 0, {"f1": 0.5})
    assert c.get("skill A", "T1", 0) == {"f1": 0.5}
    assert c.get("skill A", "T1", 1) is None          # other repeat
    assert c.get("skill A", "T2", 0) is None          # other task
    assert c.get("skill A.", "T1", 0) is None         # one-character change
    assert RolloutCache(tmp_path).get("skill A", "T1", 0) == {"f1": 0.5}  # persisted


def test_noskill_key(tmp_path):
    c = RolloutCache(tmp_path)
    c.put(None, "T1", 0, {"f1": 0.1})
    assert RolloutCache.skill_key(None) == "noskill"
    assert c.get(None, "T1", 0) == {"f1": 0.1}
    assert c.get("", "T1", 0) == {"f1": 0.1}


def test_put_is_atomic_and_leaves_no_tmp(tmp_path):
    c = RolloutCache(tmp_path)
    c.put("skill A", "T1", 0, {"f1": 0.5})
    c.put("skill A", "T1", 0, {"f1": 0.7})
    assert c.get("skill A", "T1", 0) == {"f1": 0.7}
    assert [p for p in tmp_path.rglob("*") if p.is_file() and p.suffix != ".json"] == []


def test_new_cache_records_its_model_and_refuses_another(tmp_path):
    import pytest
    from webmall_skills.skillopt_webmall.cache import CacheModelMismatch

    root = tmp_path / "cache"
    RolloutCache(root, model="qwen/qwen3.7-flash").put("s", "T1", 0, {"f1": 1.0})
    assert (root / "MODEL").read_text().strip() == "qwen/qwen3.7-flash"
    assert RolloutCache(root, model="qwen/qwen3.7-flash").get("s", "T1", 0) == {"f1": 1.0}
    with pytest.raises(CacheModelMismatch):
        RolloutCache(root, model="z-ai/glm-5.3-flash")


def test_unmarked_legacy_cache_is_glm_only_and_stays_unmarked(tmp_path):
    import pytest
    from webmall_skills.skillopt_webmall.cache import LEGACY_MODEL, CacheModelMismatch

    RolloutCache(tmp_path).put("s", "T1", 0, {"f1": 1.0})   # pre-marker cache
    assert RolloutCache(tmp_path, model=LEGACY_MODEL).get("s", "T1", 0) == {"f1": 1.0}
    assert not (tmp_path / "MODEL").exists()
    with pytest.raises(CacheModelMismatch):
        RolloutCache(tmp_path, model="qwen/qwen3.7-flash")
