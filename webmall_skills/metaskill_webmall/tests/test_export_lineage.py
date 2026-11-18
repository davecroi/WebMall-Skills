import json

import pytest

from webmall_skills.metaskill_webmall.config import META_FILES, META_KEYS
from webmall_skills.metaskill_webmall.export_lineage import export
from webmall_skills.metaskill_webmall.graph import (
    EvolutionGraph, IterationRecord, MetaUpdateRecord,
)

META0 = {k: f"text {k}" for k in META_KEYS}
META1 = dict(META0, pi="text pi v2 | changed")


def make_run(tmp_path):
    g = EvolutionGraph()
    g.add_root("skill0\n", META0, 0.50)
    g.add_child("n0000", 1, "skill0\nrule a\n", META0, 0.60, "ok", "tag-a",
                {"change": "add rule a\nwith | pipe " + "x" * 200}, [])
    g.add_child("n0000", 1, "skill0\n", META0, 0.50, "failed (no edit)", "tag-b", {}, [])
    g.add_child("n0001", 2, "skill0\nrule a\nrule b\n", META1, 0.70, "ok", "tag-c",
                {"change": "add rule b"}, ["n0002"])
    g.iterations.append(IterationRecord(1, "n0000", "tag-a", "an", 2, ["n0001", "n0002"], "done", None))
    g.meta_updates.append(MetaUpdateRecord("mu01", 2, "n0001", 0.05, "pi", "tag-mu", "an", 3, META0, META1))
    run = tmp_path / "run"
    run.mkdir()
    g.save(run / "graph.json")
    (run / "config.json").write_text(json.dumps({"iterations": 2}))
    (run / "best_skill.md").write_text("skill0\nrule a\nrule b\n")
    ledger = tmp_path / "ledger.json"
    ledger.write_text(json.dumps({"total_usd": 1.5}))
    return run, ledger


def tree(root):
    return {p.relative_to(root): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_export_layout_and_content(tmp_path):
    run, ledger = make_run(tmp_path)
    out = tmp_path / "out"
    export(run, out, ledger)
    assert (out / "SKILL.md").read_text() == "skill0\nrule a\nrule b\n"
    hist = (out / "HISTORY.md").read_text()
    assert "★" in hist and "mu01" in hist and "pi" in hist and "tag-mu" in hist
    assert "\\|" in hist and "x" * 121 not in hist and "failed (no edit)" in hist
    best_line = [ln for ln in hist.splitlines() if "n0003" in ln and ln.startswith("| n0003")][0]
    assert "★" in best_line
    assert "proposer.md" in hist and "analyzer.md" not in hist.split("Meta updates")[1]
    assert (out / "history" / "n0003.md").read_text() == "skill0\nrule a\nrule b\n"
    assert "+rule b" in (out / "history" / "n0003.diff").read_text()
    assert (out / "history" / "n0002.diff").read_text() == ""
    for name in META_FILES.values():
        assert (out / "meta" / "m0" / name).read_text()
    assert (out / "meta" / "mu01" / "proposer.md").read_text() == META1["pi"]
    for f in ("config.json", "graph.json", "split_manifest.json", "ledger.json"):
        assert (out / "run" / f).exists()
    assert "c4_metaskill_evolve.md" in (out / "README.md").read_text()
    readme = (out / "README.md").read_text()
    assert "skills/lite/SKILL.md" in readme and "skills/base" not in readme


def test_history_meta_column_and_evolved_count(tmp_path):
    run, ledger = make_run(tmp_path)
    g = EvolutionGraph.load(run / "graph.json")
    g.add_child("n0003", 3, "skill0\nrule a\nrule b\nrule c\n", dict(META0, pi="unknown"), 0.6,
                "ok", "tag-d", {"change": "c"}, [])
    g.iterations.append(IterationRecord(2, "n0001", "tag-c", "an", 1, ["n0003"], "done", "mu01"))
    g.iterations.append(IterationRecord(3, "n0003", "tag-d", "an", 1, ["n0004"], "done", None))
    g.save(run / "graph.json")
    out = tmp_path / "out"
    export(run, out, ledger)
    hist = (out / "HISTORY.md").read_text()

    def meta_of(nid):
        return [ln for ln in hist.splitlines() if ln.startswith(f"| {nid} ")][0].split("|")[9].strip()

    assert "| Meta |" in hist
    assert (meta_of("n0000"), meta_of("n0003"), meta_of("n0004")) == ("m0", "mu01", "?")
    # iterations: 1 (parent n0000, m0), 2 (n0001, m0), 3 (n0003, mu01)
    assert "Iterations run under an evolved meta-skill: 1 of 3" in hist



def test_export_deterministic_and_replaces_previous_export(tmp_path):
    run, ledger = make_run(tmp_path)
    a, b = tmp_path / "a", tmp_path / "b"
    export(run, a, ledger)
    export(run, b, ledger)
    export(run, b, ledger)          # re-export over an earlier export
    assert tree(a) == tree(b)


def test_export_refuses_foreign_out_dir(tmp_path):
    run, ledger = make_run(tmp_path)
    out = tmp_path / "precious"
    out.mkdir()
    (out / "notes.txt").write_text("keep")
    with pytest.raises(SystemExit):
        export(run, out, ledger)
    assert (out / "notes.txt").read_text() == "keep"


def test_export_gzips_llm_calls_log_if_present(tmp_path):
    run, ledger = make_run(tmp_path)
    out = tmp_path / "out"
    export(run, out, ledger)
    assert not (out / "run" / "llm_calls.jsonl.gz").exists()
    import gzip
    text = '{"stage": "a", "response": "\u00e4"}\n'
    (run / "llm_calls.jsonl").write_text(text, encoding="utf-8")
    export(run, out, ledger)
    assert gzip.decompress((out / "run" / "llm_calls.jsonl.gz").read_bytes()).decode("utf-8") == text
    export(run, tmp_path / "out2", ledger)
    assert (out / "run" / "llm_calls.jsonl.gz").read_bytes() == (tmp_path / "out2" / "run" / "llm_calls.jsonl.gz").read_bytes()
