import gzip
import json

import pytest

from webmall_skills.metaskill_webmall import agents
from webmall_skills.metaskill_webmall.agents import Proposal
from webmall_skills.metaskill_webmall.llm_io import PROTECTED, protect, restore, wrap_llm

DOC = "# Skill\nUse `<think>` then `</think>` before acting.\nRule two.\n"


def test_protect_restore_roundtrip():
    p = protect(DOC)
    assert "<think>" not in p and "</think>" not in p
    assert "[[THINK_OPEN]]" in p and "[[THINK_CLOSE]]" in p
    assert restore(p) == DOC
    assert restore(protect(DOC)) == DOC
    assert dict(PROTECTED)["<think>"] == "[[THINK_OPEN]]"


def test_raw_never_sees_tags_and_reply_is_restored():
    seen = []

    def raw(system, user, stage):
        seen.append((system, user, stage))
        return user

    out = wrap_llm(raw)("sys <think>", DOC, "st")
    assert all("<think>" not in s and "</think>" not in s for s in seen[0][:2])
    assert seen[0][2] == "st"
    assert out == DOC


def test_evolve_end_to_end_with_glm_like_fake():
    def glm(system, user, stage):
        assert "[[THINK_OPEN]]" in user
        doc = user.split("```markdown\n", 1)[1].split("\n```", 1)[0]
        return "```markdown\n" + doc + "\nExtra rule.\n```"

    def mangling(system, user, stage):
        # GLM garbles a literal tag; the wrapper must have removed it beforehand
        return glm(system.replace("<think>", "blah"), user.replace("<think>", "blah"), stage)

    llm = wrap_llm(mangling)
    prop = Proposal(target_section="x", change="add extra", rationale="r")
    new = agents.evolve(llm, "policy", DOC, prop)
    assert new is not None
    assert "`<think>` then `</think>`" in new
    assert new.rstrip().endswith("Extra rule.")


def test_log_lines(tmp_path):
    log = tmp_path / "sub" / "llm_calls.jsonl"
    llm = wrap_llm(lambda s, u, st: "reply <think>", log)
    assert llm("S <think>", "U </think>", "stage1") == "reply <think>"
    llm("S2", "U2", "stage2")
    rows = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 2
    r = rows[0]
    assert r["stage"] == "stage1"
    assert r["system"] == "S [[THINK_OPEN]]" and r["user"] == "U [[THINK_CLOSE]]"
    assert r["response"] == "reply <think>"
    assert r["ts"]


def test_log_response_is_raw_unrestored(tmp_path):
    log = tmp_path / "l.jsonl"
    wrap_llm(lambda s, u, st: "x [[THINK_OPEN]]", log)("s", "u", "st")
    assert json.loads(log.read_text().splitlines()[0])["response"] == "x [[THINK_OPEN]]"


def test_log_error_line_and_propagation(tmp_path):
    log = tmp_path / "l.jsonl"

    def boom(s, u, st):
        raise ValueError("bad <think>")

    with pytest.raises(ValueError):
        wrap_llm(boom, log)("s", "u <think>", "st")
    row = json.loads(log.read_text().splitlines()[0])
    assert row["stage"] == "st" and row["user"] == "u [[THINK_OPEN]]"
    assert row["error"].startswith("ValueError: bad")
    assert "response" not in row


def test_none_reply_is_empty_string_and_logged_as_none(tmp_path):
    log = tmp_path / "l.jsonl"
    assert wrap_llm(lambda s, u, st: None, log)("s", "u", "st") == ""
    assert json.loads(log.read_text().splitlines()[0])["response"] is None


def test_log_write_failure_does_not_lose_reply_or_mask_error(tmp_path, capsys):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    log = blocker / "sub" / "l.jsonl"      # parent is a file, so mkdir fails
    assert wrap_llm(lambda s, u, st: "ok <think>", log)("s", "u", "st") == "ok <think>"
    assert "warning" in capsys.readouterr().out.lower()

    def boom(s, u, st):
        raise ValueError("orig")

    with pytest.raises(ValueError, match="orig"):
        wrap_llm(boom, log)("s", "u", "st")
