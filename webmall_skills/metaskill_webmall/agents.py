"""The five C4 pipeline agents: Analyzer, Retriever, Allocator, Proposer, Evolver.

Each agent is one LLM call. The system prompt is a fixed frame (role plus exact JSON
output format) with the evolvable policy text appended under ``## Your policy``.
Every agent falls back to a documented default on malformed output.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from skillopt.utils import extract_json

from webmall_skills.metaskill_webmall.config import LLM

if TYPE_CHECKING:  # pragma: no cover
    from webmall_skills.metaskill_webmall.graph import Node  # noqa: F401

MAX_FAILURE_CHARS = 60_000
MAX_TAG_WORDS = 15
MIN_LENGTH_RATIO = 0.5


@dataclass
class Diagnosis:
    tag: str
    analysis: str
    target: str
    target_valid: bool = True   # False if the model's own target was not in target_options


@dataclass
class Proposal:
    target_section: str
    change: str
    rationale: str


ANALYZER_FRAME = """You are the Analyzer in a skill-evolution system. A web-shopping agent follows a \
Markdown skill document while it works on tasks in a set of online shops. You are shown a failed \
or imperfect run (trajectory and evaluation) and must diagnose why it went wrong, tag the failure \
with a short reusable label, and name the part of the system that should be edited.

Reply with a single JSON object and nothing else:
{"tag": "<failure tag, at most 15 words>", "analysis": "<diagnosis grounded in the trajectory>", \
"target": "<exactly one of the allowed targets>"}"""

RETRIEVER_FRAME = """You are the Retriever in a skill-evolution system. Given a diagnosed failure and \
a pool of earlier edits (inspirations), select the ones most useful for proposing the next edit. \
Candidates are split into same-branch (edits on this skill's own lineage) and cross-branch pools. \
Each candidate shows its id, failure tag, utility change (delta U) and a summary of the edit.

Reply with a single JSON object and nothing else:
{"selected": ["<candidate id>", ...]}
Use only ids from the candidate lists, most relevant first."""

ALLOCATOR_FRAME = """You are the Allocator in a skill-evolution system. You decide K, the number of \
child skills to propose from the selected parent in this iteration, given the recent utility \
changes and the latest diagnosis.

Reply with a single JSON object and nothing else:
{"k": <integer between 1 and K_max>, "rationale": "<one sentence>"}"""

PROPOSER_FRAME = """You are the Proposer in a skill-evolution system. Given the current skill document, \
a diagnosed failure and inspirations from earlier edits, you propose exactly one concrete, local \
edit to the document that would prevent this class of failure.

Reply with a single JSON object and nothing else:
{"target_section": "<section of the document to change>", "change": "<the concrete edit: what text is \
added, replaced or removed>", "rationale": "<why this addresses the cause>"}"""

EVOLVER_FRAME = """You are the Evolver in a skill-evolution system. You apply one proposed edit to the \
current document and return the complete updated document.

Reply with the full edited document inside a single ```markdown fenced block and nothing else \
outside the fence. Never return a diff or a fragment."""


def _system(frame: str, policy: str) -> str:
    return f"{frame}\n\n## Your policy\n\n{policy}"


def _clip(text: str, limit: int = MAX_FAILURE_CHARS) -> str:
    """Cut from the middle, keeping the start and the end (the evaluation)."""
    if len(text) <= limit:
        return text
    head = limit // 2
    tail = limit - head
    return f"{text[:head]}\n\n[... {len(text) - limit} characters omitted ...]\n\n{text[-tail:]}"


def _json(text: str) -> dict:
    try:
        obj = extract_json(text)
    except Exception:
        obj = None
    return obj if isinstance(obj, dict) else {}


def analyze(llm: LLM, policy: str, failure: str, target_options: list[str],
            stage: str = "c4_analyzer") -> Diagnosis:
    user = (
        f"## Allowed targets\n{', '.join(target_options)}\n\n"
        f"## Failed run\n{_clip(failure)}\n\n"
        "Diagnose the failure and reply with the JSON object."
    )
    raw = llm(_system(ANALYZER_FRAME, policy), user, stage)
    obj = _json(raw)
    tag = obj.get("tag")
    analysis = obj.get("analysis")
    if not (isinstance(tag, str) and tag.strip() and isinstance(analysis, str) and analysis.strip()):
        return Diagnosis("unclassified failure", (raw or "")[:2000], target_options[0], False)
    target = obj.get("target")
    valid = target in target_options
    if not valid:
        target = target_options[0]
    return Diagnosis(" ".join(tag.split()[:MAX_TAG_WORDS]), analysis.strip(), target, valid)


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"\w+", (text or "").lower()))


def rank_candidates(tag: str, nodes: list, n: int) -> list:
    """Top ``n`` items by token-Jaccard similarity of tags; ties go to the lower id."""
    q = _tokens(tag)

    def sim(node) -> float:
        t = _tokens(node.tag)
        union = q | t
        return len(q & t) / len(union) if union else 0.0

    return sorted(nodes, key=lambda x: (-sim(x), x.id))[: max(0, n)]


def _delta(item) -> float:
    d = getattr(item, "delta", None)
    return d if d is not None else getattr(item, "productivity", 0.0)


def _summary(item) -> str:
    edit = getattr(item, "edit", None)
    if edit and edit.get("change"):
        return str(edit["change"])
    return str(getattr(item, "target", ""))


def _line(item) -> str:
    return f"- id={item.id} | tag: {item.tag} | delta U: {_delta(item):+.3f} | edit: {_summary(item)[:300]}"


def retrieve(llm: LLM, policy: str, diagnosis: Diagnosis, same: list, cross: list,
             l_same: int, l_cross: int, stage: str = "c4_retriever") -> list[str]:
    user = (
        f"## Diagnosis\nTag: {diagnosis.tag}\nAnalysis: {diagnosis.analysis}\n\n"
        f"## Same-branch candidates (select at most {l_same})\n"
        + ("\n".join(_line(x) for x in same) or "(none)")
        + f"\n\n## Cross-branch candidates (select at most {l_cross})\n"
        + ("\n".join(_line(x) for x in cross) or "(none)")
        + "\n\nReply with the JSON object."
    )
    obj = _json(llm(_system(RETRIEVER_FRAME, policy), user, stage))
    sel = obj.get("selected")
    if not isinstance(sel, list):
        return [x.id for x in same[:l_same]] + [x.id for x in cross[:l_cross]]
    same_ids = {x.id for x in same}
    cross_ids = {x.id for x in cross}
    out: list[str] = []
    n_same = n_cross = 0
    for i in sel:
        if not isinstance(i, str):
            continue
        i = i.strip()
        if i.lower().startswith("id="):
            i = i[3:].strip()
        if i in out:
            continue
        if i in same_ids and n_same < l_same:
            n_same += 1
        elif i in cross_ids and n_cross < l_cross:
            n_cross += 1
        else:
            continue
        out.append(i)
    return out


def allocate(llm: LLM, policy: str, recent_deltas: list[float], analysis: str,
             k_max: int, k_default: int, stage: str = "c4_allocator") -> int:
    hist = ", ".join(f"{d:+.3f}" for d in recent_deltas) or "(no history yet)"
    user = (
        f"## Recent utility changes (oldest first)\n{hist}\n\n"
        f"## Latest diagnosis\n{analysis}\n\n"
        f"K_max = {k_max}. Reply with the JSON object."
    )
    obj = _json(llm(_system(ALLOCATOR_FRAME, policy), user, stage))
    k = obj.get("k")
    if isinstance(k, bool) or not isinstance(k, (int, float, str)):
        return k_default
    try:
        k = int(float(k))
    except (TypeError, ValueError, OverflowError):
        return k_default
    return max(1, min(k_max, k))


def propose(llm: LLM, policy: str, document: str, diagnosis: Diagnosis, failure: str,
            inspirations: list[dict], earlier: list[Proposal],
            stage: str = "c4_proposer") -> Proposal | None:
    parts = [
        f"## Current skill document\n{document}",
        f"## Diagnosis\nTag: {diagnosis.tag}\nAnalysis: {diagnosis.analysis}\nTarget: {diagnosis.target}",
        f"## Failed run\n{_clip(failure, 20_000)}",
    ]
    if inspirations:
        lines = []
        for ins in inspirations:
            lines.append(
                f"- tag: {ins.get('tag', '')} | delta U: {(ins.get('delta') or 0.0):+.3f} | "
                f"edit: {str(ins.get('change', ''))[:400]}"
            )
        parts.append("## Inspirations (earlier edits)\n" + "\n".join(lines))
    if earlier:
        lines = [f"- [{p.target_section}] {p.change[:400]}" for p in earlier]
        parts.append(
            "## Earlier proposals for this parent\n" + "\n".join(lines)
            + "\n\nTake an intervention angle different from these proposals "
              "(for example a different section, or a rule instead of a reordering)."
        )
    parts.append("Propose one edit and reply with the JSON object.")
    obj = _json(llm(_system(PROPOSER_FRAME, policy), "\n\n".join(parts), stage))
    change = obj.get("change")
    if not (isinstance(change, str) and change.strip()):
        return None
    section = obj.get("target_section")
    rationale = obj.get("rationale")
    return Proposal(
        section.strip() if isinstance(section, str) else "",
        change.strip(),
        rationale.strip() if isinstance(rationale, str) else "",
    )


_OPEN = re.compile(r"^```(?:markdown|md)?\s*$", re.IGNORECASE)
_INNER_OPEN = re.compile(r"^```\S")


def _extract_fenced(raw: str) -> str | None:
    """Body of the first outer fence, honouring nested code blocks; None if unclosed."""
    lines = raw.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    start = next((i for i, ln in enumerate(lines) if _OPEN.match(ln.strip())), None)
    if start is None:
        return None
    depth = 0
    for j in range(start + 1, len(lines)):
        t = lines[j].strip()
        if t == "```":
            if depth == 0:
                return "\n".join(lines[start + 1:j])
            depth -= 1
        elif _INNER_OPEN.match(t):
            depth += 1
    return None


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def evolve(llm: LLM, policy: str, document: str, proposal: Proposal,
           stage: str = "c4_evolver") -> str | None:
    user = (
        f"## Current document\n```markdown\n{document}\n```\n\n"
        f"## Proposed edit\nSection: {proposal.target_section}\nChange: {proposal.change}\n"
        f"Rationale: {proposal.rationale}\n\n"
        "Return the complete edited document in one ```markdown fenced block."
    )
    raw = llm(_system(EVOLVER_FRAME, policy), user, stage) or ""
    body = _extract_fenced(raw)
    if body is None:
        return None
    new = body.strip()
    if not new:
        return None
    if _sha(new) == _sha(document) or _sha(new) == _sha(document.strip()):
        return None
    if len(new) < MIN_LENGTH_RATIO * len(document.strip()):
        return None
    return new
