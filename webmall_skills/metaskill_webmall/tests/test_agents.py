from types import SimpleNamespace as NS

from webmall_skills.metaskill_webmall.agents import (
    Diagnosis, Proposal, allocate, analyze, evolve, propose, rank_candidates, retrieve,
)
from webmall_skills.metaskill_webmall.config import META_KEYS


class FakeLLM:
    def __init__(self, reply):
        self.reply = reply
        self.calls = []

    def __call__(self, system, user, stage):
        self.calls.append((system, user, stage))
        return self.reply


def item(i, tag, delta=0.1):
    return NS(id=i, tag=tag, delta=delta, edit={"change": f"change {i}"})


def test_policy_is_in_system_prompt():
    llm = FakeLLM('{"tag": "t", "analysis": "a", "target": "psi"}')
    analyze(llm, "POLICY-XYZ", "trace", list(META_KEYS))
    system, _, stage = llm.calls[0]
    assert "## Your policy" in system and "POLICY-XYZ" in system and stage == "c4_analyzer"


def test_analyze_fallback_on_garbage():
    opts = ["A", "B"]
    d = analyze(FakeLLM("no json"), "p", "trace", opts)
    assert d == Diagnosis("unclassified failure", "no json", "A", False)


def test_analyze_forces_target_into_options():
    llm = FakeLLM('{"tag": "x " , "analysis": "a", "target": "skill"}')
    d = analyze(llm, "p", "trace", list(META_KEYS))
    assert d.target == "psi" and d.target_valid is False
    long_tag = " ".join(f"w{i}" for i in range(30))
    llm = FakeLLM('```json\n{"tag": "%s", "analysis": "a", "target": "pi"}\n```' % long_tag)
    d = analyze(llm, "p", "trace", list(META_KEYS))
    assert d.target == "pi" and d.target_valid is True and len(d.tag.split()) == 15


def test_analyze_truncates_long_failure_from_middle():
    llm = FakeLLM("{}")
    analyze(llm, "p", "S" * 50000 + "M" * 50000 + "E" * 50000, ["A"])
    user = llm.calls[0][1]
    assert len(user) < 70000 and user.count("S") > 1000 and user.count("E") > 1000
    assert "M" * 1000 not in user


def test_rank_candidates_jaccard():
    a = item("n0001", "search query too broad")
    b = item("n0002", "checkout form skipped")
    c = item("n0003", "checkout form skipped")
    out = rank_candidates("checkout form not filled", [a, c, b], 2)
    assert [x.id for x in out] == ["n0002", "n0003"]
    assert rank_candidates("x", [a, b], 1)[0].id == "n0001"  # tie -> lower id


def test_retrieve_drops_unknown_ids_and_caps():
    same = [item("n1", "t"), item("n2", "t"), item("n3", "t")]
    cross = [item("n4", "t"), item("n5", "t")]
    llm = FakeLLM('{"selected": ["n2", "n9999", "n4", "n1", "n3", "n5"]}')
    out = retrieve(llm, "p", Diagnosis("t", "a", "x"), same, cross, 2, 1)
    assert out == ["n2", "n4", "n1"]
    assert llm.calls[0][2] == "c4_retriever" and "n9999" not in llm.calls[0][1]


def test_retrieve_fallback_uses_first_of_pools():
    same = [item("n1", "t"), item("n2", "t")]
    cross = [item("n4", "t"), item("n5", "t")]
    out = retrieve(FakeLLM("garbage"), "p", Diagnosis("t", "a", "x"), same, cross, 1, 2)
    assert out == ["n1", "n4", "n5"]


def test_allocate_clamps_and_falls_back():
    assert allocate(FakeLLM('{"k": 7}'), "p", [0.1], "a", 2, 2) == 2
    assert allocate(FakeLLM('{"k": 0}'), "p", [0.1], "a", 2, 2) == 1
    assert allocate(FakeLLM("garbage"), "p", [], "a", 2, 1) == 1
    assert allocate(FakeLLM('{"k": "x"}'), "p", [], "a", 2, 2) == 2


def test_propose_none_on_empty_change_and_diversity_hint():
    d = Diagnosis("t", "a", "sec")
    llm = FakeLLM('{"target_section": "S", "change": "  ", "rationale": "r"}')
    assert propose(llm, "p", "doc", d, "fail", [], []) is None
    assert "different" not in llm.calls[0][1]
    p = Proposal("S", "c", "r")
    llm = FakeLLM('{"target_section": "S2", "change": "do x", "rationale": "r"}')
    out = propose(llm, "p", "doc", d, "fail", [{"tag": "q", "change": "z"}], [p])
    assert out == Proposal("S2", "do x", "r")
    assert "different" in llm.calls[0][1] and llm.calls[0][2] == "c4_proposer"
    assert propose(FakeLLM("junk"), "p", "doc", d, "f", [], []) is None


def test_evolver_rejects_noop_and_truncation():
    doc = "# Skill\n" + "line of text here\n" * 20
    prop = Proposal("S", "c", "r")
    fence = lambda t: f"```markdown\n{t}\n```"
    assert evolve(FakeLLM(fence(doc.strip())), "p", doc, prop) is None
    assert evolve(FakeLLM(fence(doc[: len(doc) * 4 // 10])), "p", doc, prop) is None
    assert evolve(FakeLLM("no fence"), "p", doc, prop) is None
    assert evolve(FakeLLM(fence("   ")), "p", doc, prop) is None
    new = doc + "extra rule\n"
    llm = FakeLLM("Here:\n" + fence(new))
    assert evolve(llm, "p", doc, prop) == new.strip()
    assert llm.calls[0][2] == "c4_evolver"


def test_allocate_overflow_falls_back():
    assert allocate(FakeLLM('{"k": Infinity}'), "p", [], "a", 2, 1) == 1
    assert allocate(FakeLLM('{"k": 1e999}'), "p", [], "a", 2, 1) == 1


def test_retrieve_accepts_id_prefix():
    same = [item("n0001", "t")]
    out = retrieve(FakeLLM('{"selected": [" id=n0001 "]}'), "p", Diagnosis("t", "a", "x"), same, [], 1, 1)
    assert out == ["n0001"]


def test_propose_handles_none_delta():
    llm = FakeLLM('{"change": "c"}')
    out = propose(llm, "p", "doc", Diagnosis("t", "a", "s"), "f", [{"tag": "q", "delta": None, "change": "z"}], [])
    assert out is not None


DOC = "# Skill\n" + "line of text here\n" * 20
PROP = Proposal("S", "c", "r")
NEW = DOC + "extra rule\n"


def ev(reply):
    return evolve(FakeLLM(reply), "p", DOC, PROP)


def test_evolver_fence_variants():
    assert ev(f"```\n{NEW}```") == NEW.strip()
    assert ev(f"```Markdown\n{NEW}```") == NEW.strip()
    assert ev(f"```MD\n{NEW}```") == NEW.strip()
    assert ev(f"```markdown\n{NEW}```".replace("\n", "\r\n")) == NEW.strip()


def test_evolver_unclosed_fence_is_none():
    assert ev(f"```markdown\n{NEW}") is None


def test_evolver_trailing_explanation_not_included():
    out = ev(f"```markdown\n{NEW}```\nNote:\n```python\nx = 1\n```\n")
    assert out == NEW.strip() and "x = 1" not in out


def test_evolver_inner_code_block_preserved():
    inner = "# Skill\n" + "line of text here\n" * 20 + "```bash\nls -la\n```\nafter\n"
    out = evolve(FakeLLM(f"```markdown\n{inner}```"), "p", DOC, PROP)
    assert out == inner.strip()
    assert evolve(FakeLLM(f"```markdown\n{inner}"), "p", DOC, PROP) is None
