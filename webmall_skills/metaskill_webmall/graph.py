"""C4 evolution graph: nodes, iteration records, archive, Eq. 3/4 frontier selection, persistence.

Spec: webmall_skills/docs/c4_metaskill_evolve.md (MetaSkill-Evolve, arXiv:2607.05297, Sec. 3.3).
"""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

from webmall_skills.metaskill_webmall.config import MetaSkill


@dataclass
class Node:
    id: str
    parent: str | None
    iteration: int                      # 0 = root
    skill: str
    meta: MetaSkill
    utility: float
    delta: float = 0.0                  # utility - parent utility (0.0 for the root)
    status: str = "root"                # root | archived | not archived | rejected (test_leakage) | failed (no edit)
    tag: str = ""
    edit: dict = field(default_factory=dict)
    inspirations: list[str] = field(default_factory=list)
    times_selected: int = 0


@dataclass
class IterationRecord:
    iteration: int
    parent: str
    tag: str
    analysis: str
    k: int
    children: list[str]
    outcome: str                        # done | all_passed
    meta_update: str | None = None      # id of the MetaUpdateRecord


@dataclass
class MetaUpdateRecord:
    id: str                             # mu01, mu02, ...
    iteration: int
    parent: str
    productivity: float
    target: str                         # a META_KEYS value
    tag: str
    analysis: str
    k: int
    meta_before: MetaSkill
    meta_after: MetaSkill


class EvolutionGraph:
    def __init__(self) -> None:
        self.nodes: dict[str, Node] = {}
        self.iterations: list[IterationRecord] = []
        self.meta_updates: list[MetaUpdateRecord] = []

    def _next_id(self) -> str:
        return f"n{len(self.nodes):04d}"

    def add_root(self, skill: str, meta: MetaSkill, utility: float) -> Node:
        node = Node(id=self._next_id(), parent=None, iteration=0, skill=skill, meta=dict(meta),
                    utility=utility, delta=0.0, status="root")
        self.nodes[node.id] = node
        return node

    def add_child(self, parent_id: str, iteration: int, skill: str, meta: MetaSkill, utility: float,
                  status: str, tag: str, edit: dict, inspirations: list[str]) -> Node:
        parent = self.nodes[parent_id]
        delta = utility - parent.utility
        if status == "ok":
            status = "archived" if delta > 0 else "not archived"
        node = Node(id=self._next_id(), parent=parent_id, iteration=iteration, skill=skill,
                    meta=dict(meta), utility=utility, delta=delta, status=status, tag=tag,
                    edit=dict(edit), inspirations=list(inspirations))
        self.nodes[node.id] = node
        return node

    def children(self, node_id: str) -> list[Node]:
        return [n for n in self.nodes.values() if n.parent == node_id]

    def archive(self) -> list[Node]:
        return [n for n in self.nodes.values() if n.status in ("root", "archived")]

    def productivity(self, node_id: str) -> float:
        """Eq. 3: mean delta over all children (0.0 if none)."""
        kids = self.children(node_id)
        return sum(c.delta for c in kids) / len(kids) if kids else 0.0

    def novelty(self, node_id: str) -> float:
        return 1.0 / (1.0 + self.nodes[node_id].times_selected)

    def score(self, node_id: str, eta: tuple[float, float, float]) -> float:
        """Eq. 4: eta1 * U + eta2 * P + eta3 * N."""
        return (eta[0] * self.nodes[node_id].utility
                + eta[1] * self.productivity(node_id)
                + eta[2] * self.novelty(node_id))

    def frontier(self, eta: tuple[float, float, float], size: int) -> list[Node]:
        ranked = sorted(self.archive(), key=lambda n: (-self.score(n.id, eta), n.id))
        return ranked[:size]

    def select_parent(self, eta: tuple[float, float, float], size: int) -> Node:
        node = self.frontier(eta, size)[0]
        node.times_selected += 1
        return node

    def lineage(self, node_id: str) -> list[str]:
        chain: list[str] = []
        cur: str | None = node_id
        while cur is not None:
            chain.append(cur)
            cur = self.nodes[cur].parent
        return chain[::-1]

    def same_branch(self, node_id: str) -> list[Node]:
        """Ancestors of node_id (lineage without itself) plus its direct children."""
        ids = set(self.lineage(node_id)[:-1]) | {c.id for c in self.children(node_id)}
        return [self.nodes[i] for i in sorted(ids)]

    def cross_branch(self, node_id: str) -> list[Node]:
        same = {n.id for n in self.same_branch(node_id)}
        return [n for n in self.nodes.values()
                if n.parent is not None and n.id != node_id and n.id not in same]

    def best(self) -> Node:
        return min(self.archive(), key=lambda n: (-n.utility, n.id))

    def completed_iterations(self) -> int:
        return len(self.iterations)

    def save(self, path: Path) -> None:
        path = Path(path)
        payload = {
            "nodes": [asdict(n) for n in self.nodes.values()],
            "iterations": [asdict(r) for r in self.iterations],
            "meta_updates": [asdict(m) for m in self.meta_updates],
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        os.replace(str(tmp), str(path))

    @classmethod
    def load(cls, path: Path) -> "EvolutionGraph":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        g = cls()
        for d in data["nodes"]:
            g.nodes[d["id"]] = Node(**d)
        g.iterations = [IterationRecord(**d) for d in data["iterations"]]
        g.meta_updates = [MetaUpdateRecord(**d) for d in data["meta_updates"]]
        return g
