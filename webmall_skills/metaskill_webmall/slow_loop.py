"""C4 slow loop: the meta-skill update (Algorithm 2 of MetaSkill-Evolve, arXiv:2607.05297).

update_meta runs the same five agents, under the parent's meta-skill m (the policies before the
update), on a synthetic meta-failure trace built from the branch's recent history, and rewrites
the five policy files. It does not touch the graph; the caller appends the returned record and
commits the iteration with the new meta. Spec: webmall_skills/docs/c4_metaskill_evolve.md, "Slow loop".
"""
from __future__ import annotations

import json
import random
from dataclasses import asdict, replace
from pathlib import Path

from webmall_skills.metaskill_webmall import agents
from webmall_skills.metaskill_webmall.agents import Proposal
from webmall_skills.metaskill_webmall.config import LLM, META_FILES, META_KEYS, C4Config, MetaSkill
from webmall_skills.metaskill_webmall.fast_loop import IterationDraft
from webmall_skills.metaskill_webmall.graph import EvolutionGraph, MetaUpdateRecord

ROLES = {
    "psi": "Analyzer / diagnosis policy",
    "sigma": "Retriever / sharing policy",
    "alpha": "Allocator / allocation policy",
    "pi": "Proposer / edit-proposal policy",
    "epsilon": "Evolver / edit-executor policy",
}


def _dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def branch_window(graph: EvolutionGraph, draft: IterationDraft, horizon: int) -> list[dict]:
    """The draft's own iteration first, then up to horizon-1 committed iterations whose parent is
    on the draft parent's lineage, most recent first. Each entry:
    {iteration, parent, tag, analysis, children: [{delta, status, change}]}."""
    parent = draft.parent
    diag = draft.diagnosis
    kids = []
    for c in draft.children:
        if c.skill is None:
            delta, status = 0.0, "failed (no edit)"
        else:
            delta = c.val.utility - parent.utility
            if c.val.leaked:
                status = "rejected (test_leakage)"
            else:
                status = "archived" if delta > 0 else "not archived"
        kids.append({"delta": delta, "status": status,
                     "change": c.proposal.change if c.proposal else ""})
    window = [{"iteration": draft.iteration, "parent": parent.id, "tag": diag.tag if diag else "",
               "analysis": diag.analysis if diag else "", "children": kids}]
    lineage = set(graph.lineage(parent.id))
    past = [r for r in graph.iterations if r.parent in lineage and r.iteration != draft.iteration]
    past.sort(key=lambda r: -r.iteration)
    for r in past[:max(horizon - 1, 0)]:
        window.append({
            "iteration": r.iteration, "parent": r.parent, "tag": r.tag, "analysis": r.analysis,
            "children": [{"delta": graph.nodes[i].delta, "status": graph.nodes[i].status,
                          "change": graph.nodes[i].edit.get("change", "")} for i in r.children],
        })
    return window


def meta_productivity(window: list[dict]) -> float:
    deltas = [c["delta"] for e in window for c in e["children"]]
    return sum(deltas) / len(deltas) if deltas else 0.0


def meta_failure_trace(window: list[dict], productivity: float, meta: MetaSkill) -> str:
    parts = ["# Meta-failure trace",
             "The five policies below drive the system that improves a web-shopping skill. "
             "The recent iterations on this branch show how productive they were.",
             f"Mean utility change per child over the window (P-hat): {productivity:+.4f}", ""]
    for e in window:
        parts.append(f"## Iteration {e['iteration']} (parent {e['parent']})")
        parts.append(f"Failure tag: {e['tag']}\nAnalysis: {e['analysis']}")
        if not e["children"]:
            parts.append("No children.")
        for i, c in enumerate(e["children"], 1):
            parts.append(f"- child {i}: delta U {c['delta']:+.4f}, status {c['status']}, "
                         f"edit: {str(c['change'])[:300]}")
        parts.append("")
    parts.append("# The five policy files (text before this update)")
    for k in META_KEYS:
        parts.append(f"## {k}: {ROLES[k]} ({META_FILES[k]})\n{meta[k]}\n")
    return "\n".join(parts)


def update_meta(graph: EvolutionGraph, draft: IterationDraft, llm: LLM, cfg: C4Config,
                out_dir: Path, update_index: int, rng: random.Random
                ) -> tuple[MetaSkill, MetaUpdateRecord]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    parent = draft.parent
    m = dict(parent.meta)

    window = branch_window(graph, draft, cfg.meta_horizon)
    productivity = meta_productivity(window)
    trace = meta_failure_trace(window, productivity, m)
    (out_dir / "meta_failure_trace.txt").write_text(trace, encoding="utf-8")

    diagnosis = agents.analyze(llm, m["psi"], trace, list(META_KEYS), "c4_analyzer_meta")
    target = diagnosis.target
    if not diagnosis.target_valid or target not in META_KEYS:
        target = META_KEYS[(update_index - 1) % len(META_KEYS)]
    _dump(out_dir / "analyzer.json", {**asdict(diagnosis), "final_target": target,
                                      "productivity": productivity})
    diagnosis = replace(diagnosis, target=target)   # the Proposer must see the final target

    lineage = set(graph.lineage(parent.id))
    pool = list(graph.meta_updates)
    same_pool = [r for r in pool if r.parent in lineage]
    cross_pool = [r for r in pool if r.parent not in lineage]
    same = agents.rank_candidates(diagnosis.tag, same_pool, cfg.overfetch * cfg.l_same)
    cross: list = []
    if rng.random() < cfg.p_cross:
        cross = agents.rank_candidates(diagnosis.tag, cross_pool, cfg.overfetch * cfg.l_cross)
    ids = agents.retrieve(llm, m["sigma"], diagnosis, same, cross, cfg.l_same, cfg.l_cross,
                          "c4_retriever_meta")
    _dump(out_dir / "retriever.json", {"same": [r.id for r in same], "cross": [r.id for r in cross],
                                       "selected": ids})
    by_id = {r.id: r for r in pool}
    inspirations = [{"tag": by_id[i].tag, "delta": by_id[i].productivity,
                     "change": f"updated {by_id[i].target}"} for i in ids if i in by_id]

    recent = [c["delta"] for e in window for c in e["children"]]
    k_m = agents.allocate(llm, m["alpha"], recent, diagnosis.analysis, cfg.k_max, cfg.k_init,
                          "c4_allocator_meta")
    k_m = max(1, min(k_m, cfg.k_max))
    _dump(out_dir / "allocator.json", {"k": k_m, "recent_deltas": recent})

    files = dict(m)
    history: dict[str, list[Proposal]] = {j: [] for j in META_KEYS}   # same-file proposals, earlier rounds
    failure_text = (f"Most implicated component: {target} ({ROLES[target]})\n\n{trace}")
    for rnd in range(1, k_m + 1):
        proposals: dict[str, dict | None] = {}
        for j in META_KEYS:
            document = (f"Most implicated component: {target} ({ROLES[target]})\n"
                        f"File being edited: {j} ({ROLES[j]})\n\n{files[j]}")
            proposal = agents.propose(llm, m["pi"], document, diagnosis, failure_text, inspirations,
                                      list(history[j]), "c4_proposer_meta")
            proposals[j] = asdict(proposal) if proposal else None
            if proposal is None:
                continue
            history[j].append(proposal)
            text = agents.evolve(llm, m["epsilon"], files[j], proposal, "c4_evolver_meta")
            if text is not None:
                files[j] = text
        _dump(out_dir / f"round{rnd}" / "proposals.json", proposals)
        for j in META_KEYS:
            (out_dir / f"round{rnd}" / META_FILES[j]).write_text(files[j], encoding="utf-8")

    record = MetaUpdateRecord(f"mu{update_index:02d}", draft.iteration, parent.id, productivity,
                              target, diagnosis.tag, diagnosis.analysis, k_m, m, dict(files))
    return dict(files), record
