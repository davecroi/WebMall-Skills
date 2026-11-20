"""Val rollout cache keyed by (skill text hash, task id, repeat).

Lets the base-skill val baseline from step 0 be reused by C3 and C4. Only val
rollouts are cached; train rollouts are always fresh.

The key does not contain the target model, so each model needs its own cache directory. With
`model` set, a new cache records it in MODEL and later runs with another model are refused.
Caches created before MODEL existed (all GLM-5.3-Flash or older) are accepted only for
LEGACY_MODEL and left unmarked.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path


LEGACY_MODEL = "z-ai/glm-5.3-flash"


class CacheModelMismatch(RuntimeError):
    pass


class RolloutCache:
    def __init__(self, root: Path, model: str | None = None):
        self.root = Path(root)
        if model:
            self._check_model(model)

    def _check_model(self, model: str) -> None:
        marker = self.root / "MODEL"
        if marker.exists():
            recorded = marker.read_text(encoding="utf-8").strip()
            if recorded != model:
                raise CacheModelMismatch(
                    f"rollout cache {self.root} holds {recorded} rollouts, not {model}; "
                    "use a separate cache_dir per target model")
            return
        if self.root.exists() and any(p.is_dir() for p in self.root.iterdir()):
            if model != LEGACY_MODEL:
                raise CacheModelMismatch(
                    f"rollout cache {self.root} has no MODEL marker (pre-dates it, "
                    f"{LEGACY_MODEL} or older); use a new cache_dir for {model}")
            return
        self.root.mkdir(parents=True, exist_ok=True)
        marker.write_text(model + "\n", encoding="utf-8")

    @staticmethod
    def skill_key(skill_text: str | None) -> str:
        if not skill_text:
            return "noskill"
        return hashlib.sha256(skill_text.encode("utf-8")).hexdigest()

    def _path(self, skill_text, task_id: str, repeat: int) -> Path:
        return self.root / self.skill_key(skill_text) / task_id / f"r{repeat}.json"

    def get(self, skill_text, task_id: str, repeat: int) -> dict | None:
        p = self._path(skill_text, task_id, repeat)
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

    def put(self, skill_text, task_id: str, repeat: int, record: dict) -> None:
        p = self._path(skill_text, task_id, repeat)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + ".tmp")
        tmp.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, p)
