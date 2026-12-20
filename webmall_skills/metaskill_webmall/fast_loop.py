"""C4 fast loop: one task-skill iteration (Algorithm 1 of MetaSkill-Evolve, arXiv:2607.05297).

run_iteration does everything up to and including the val scoring of the children and does not
touch the graph; commit_iteration (after the optional slow loop) writes the children and the
IterationRecord. Spec: webmall_skills/docs/c4_metaskill_evolve.md, "Fast loop".
"""
from __future__ import annotations

import json
import random
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path

from webmall_skills.metaskill_webmall import agents
from webmall_skills.metaskill_webmall.agents import Diagnosis, Proposal
from webmall_skills.metaskill_webmall.config import LLM, C4Config, MetaSkill
from webmall_skills.metaskill_webmall.graph import EvolutionGraph, IterationRecord, Node
from webmall_skills.metaskill_webmall.rollouts import Rollouts, ValResult

RECENT_DELTAS = 4


@dataclass
class Child:
    skill: str | None               # None: no proposal or the Evolver produced no valid edit
    proposal: Proposal | None
    val: ValResult | None
    inspirations: list[str]


@dataclass
class IterationDraft:
    iteration: int
    parent: Node
    diagnosis: Diagnosis | None
    k: int
    children: list[Child]
    outcome: str                    # done | all_passed


def _dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def _recent_deltas(graph: EvolutionGraph, parent: Node) -> list[float]:
    kids: list[Node] = []
    for nid in graph.lineage(parent.id):
        kids.extend(graph.children(nid))
    kids.sort(key=lambda n: n.id)
    return [n.delta for n in kids][-RECENT_DELTAS:]


def run_iteration(graph: EvolutionGraph, parent: Node, iteration: int, rollouts: Rollouts,
                  llm: LLM, cfg: C4Config, out_dir: Path, rng: random.Random) -> IterationDraft:
    out_dir = Path(out_dir)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    skill, meta = parent.skill, parent.meta

    results = rollouts.train(skill, iteration, out_dir / "train")
    worst = rollouts.worst(results, rng)
    if worst is None:
        return IterationDraft(iteration, parent, None, 0, [], "all_passed")
    failure = rollouts.failure_trace(out_dir / "train", worst["task_id"])

    diagnosis = agents.analyze(llm, meta["psi"], failure, ["skill"])
    _dump(out_dir / "analyzer.json", {**asdict(diagnosis), "task_id": worst["task_id"]})

    same = agents.rank_candidates(
        diagnosis.tag, [n for n in graph.same_branch(parent.id) if n.parent is not None],
        cfg.overfetch * cfg.l_same)
    cross: list[Node] = []
    if rng.random() < cfg.p_cross:
        cross = agents.rank_candidates(diagnosis.tag, graph.cross_branch(parent.id),
                                       cfg.overfetch * cfg.l_cross)
    ids = agents.retrieve(llm, meta["sigma"], diagnosis, same, cross, cfg.l_same, cfg.l_cross)
    _dump(out_dir / "retriever.json", {"same": [n.id for n in same], "cross": [n.id for n in cross],
                                       "selected": ids})
    inspirations = [{"tag": graph.nodes[i].tag, "delta": graph.nodes[i].delta,
                     "change": graph.nodes[i].edit.get("change", "")} for i in ids]

    recent = _recent_deltas(graph, parent)
    k = agents.allocate(llm, meta["alpha"], recent, diagnosis.analysis, cfg.k_max, cfg.k_init)
    _dump(out_dir / "allocator.json", {"k": k, "recent_deltas": recent})

    children: list[Child] = []
    earlier: list[Proposal] = []
    for n in range(1, k + 1):
        kdir = out_dir / "children" / f"k{n}"
        proposal = agents.propose(llm, meta["pi"], skill, diagnosis, failure, inspirations, earlier)
        _dump(kdir / "proposal.json", asdict(proposal) if proposal else None)
        text = None
        val = None
        if proposal is not None:
            earlier.append(proposal)
            text = agents.evolve(llm, meta["epsilon"], skill, proposal)
        if text is not None:
            (kdir / "skill.md").write_text(text, encoding="utf-8")
            val = rollouts.val(text, kdir / "val")
        children.append(Child(text, proposal, val, list(ids)))
    return IterationDraft(iteration, parent, diagnosis, k, children, "done")


def commit_iteration(graph: EvolutionGraph, draft: IterationDraft, meta_for_children: MetaSkill,
                     meta_update_id: str | None) -> IterationRecord:
    parent = draft.parent
    diag = draft.diagnosis
    tag = diag.tag if diag else ""
    ids: list[str] = []
    for c in draft.children:
        edit = asdict(c.proposal) if c.proposal else {}
        if c.skill is None:
            skill, utility, status = parent.skill, parent.utility, "failed (no edit)"
        else:
            skill, utility = c.skill, c.val.utility
            status = "rejected (test_leakage)" if c.val.leaked else "ok"
        node = graph.add_child(parent.id, draft.iteration, skill, meta_for_children, utility,
                               status, tag, edit, c.inspirations)
        ids.append(node.id)
    record = IterationRecord(draft.iteration, parent.id, tag, diag.analysis if diag else "",
                             draft.k, ids, draft.outcome, meta_update_id)
    graph.iterations.append(record)
    return record
