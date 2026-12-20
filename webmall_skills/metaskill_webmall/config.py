"""C4 (MetaSkill-Evolve) settings and the meta-skill container.

Spec: webmall_skills/docs/c4_metaskill_evolve.md. Config paths are relative to the repo root.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, fields
from pathlib import Path

import yaml

from webmall_skills.paths import PACKAGE_DIR

META_KEYS = ("psi", "sigma", "alpha", "pi", "epsilon")
META_FILES: dict[str, str] = {
    "psi": "analyzer.md",
    "sigma": "retriever.md",
    "alpha": "allocator.md",
    "pi": "proposer.md",
    "epsilon": "evolver.md",
}
MetaSkill = dict[str, str]                      # META_KEYS -> Markdown text
LLM = Callable[[str, str, str], str]            # (system, user, stage) -> response text

C4_CONFIG = PACKAGE_DIR / "metaskill_webmall/configs/c4.yaml"


@dataclass(frozen=True)
class C4Config:
    model: str
    iterations: int
    meta_horizon: int
    k_max: int
    k_init: int
    eta: tuple[float, float, float]
    frontier_size: int
    p_cross: float
    l_same: int
    l_cross: int
    overfetch: int
    train_batch_size: int
    seed: int
    gate_mixed_weight: float
    skill_init: str
    meta_init_dir: str
    split_dir: str
    budget_usd: float
    budget_ledger: str
    cache_dir: str
    price_input_per_m: float
    price_output_per_m: float
    n_jobs: int


def load_config(path: Path = C4_CONFIG, overrides: dict | None = None) -> C4Config:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    names = {f.name for f in fields(C4Config)}
    for key in (overrides or {}):
        if key not in names:
            raise KeyError(f"unknown C4 config key: {key}")
    data.update(overrides or {})
    missing = names - data.keys()
    if missing:
        raise KeyError(f"missing C4 config keys: {sorted(missing)}")
    unknown = data.keys() - names
    if unknown:
        raise KeyError(f"unknown C4 config keys: {sorted(unknown)}")
    data["eta"] = tuple(float(x) for x in data["eta"])
    cfg = C4Config(**data)
    if not 1 <= cfg.k_init <= cfg.k_max:
        raise ValueError(f"k_init must satisfy 1 <= k_init <= k_max, got {cfg.k_init} (k_max={cfg.k_max})")
    return cfg


def load_meta(directory: Path) -> MetaSkill:
    return {k: (Path(directory) / META_FILES[k]).read_text(encoding="utf-8") for k in META_KEYS}


def write_meta(meta: MetaSkill, directory: Path) -> None:
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for k in META_KEYS:
        (directory / META_FILES[k]).write_text(meta[k], encoding="utf-8")
