"""C4 rollouts: utility, round-robin train batches, train/val through the WebMallAdapter."""
from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path

from webmall_skills.metaskill_webmall.config import C4Config
from webmall_skills.paths import resolve, results_root
from webmall_skills.skillopt_webmall.adapter import WebMallAdapter, WebMallBatch
from webmall_skills.split.make_split import load_items


def utility(results: list[dict], weight: float) -> float:
    """(1 - weight) * mean(hard) + weight * mean(soft); 0.0 for no results."""
    if not results:
        return 0.0
    n = len(results)
    return (1 - weight) * sum(r["hard"] for r in results) / n + weight * sum(r["soft"] for r in results) / n


def train_batch_ids(train_items: list[dict], iteration: int, size: int, seed: int) -> list[str]:
    """Shuffle within each category, interleave categories round-robin (sorted by name),
    return the window [(iteration-1)*size, ...) of that list, wrapping around."""
    rng = random.Random(seed)
    by_cat: dict[str, list[str]] = {}
    for it in train_items:
        by_cat.setdefault(it["category"], []).append(it["id"])
    queues = []
    for cat in sorted(by_cat):
        ids = list(by_cat[cat])
        rng.shuffle(ids)
        queues.append(ids)
    order = [q[i] for i in range(max((len(q) for q in queues), default=0)) for q in queues if i < len(q)]
    if not order:
        return []
    start = (iteration - 1) * size
    return [order[(start + k) % len(order)] for k in range(min(size, len(order)))]


@dataclass
class ValResult:
    utility: float
    results: list[dict]
    leaked: bool


def make_adapter(cfg: C4Config, out_root: str | Path | None = None, **overrides) -> WebMallAdapter:
    """Build the adapter and call setup() so train_items/val_items are populated.
    out_root defaults to results_root(). overrides (tests): run_fn, outcome_fn, steps_fn,
    cache_dir, budget_ledger (replaces the config ledger)."""
    split_dir = str(resolve(cfg.split_dir))
    overrides.setdefault("budget_ledger", str(resolve(cfg.budget_ledger)))
    overrides.setdefault("cache_dir", str(resolve(cfg.cache_dir)))
    adapter = WebMallAdapter(split_dir=split_dir, val_repeats=1, budget_usd=cfg.budget_usd,
                             price_input_per_m=cfg.price_input_per_m,
                             price_output_per_m=cfg.price_output_per_m,
                             n_jobs=cfg.n_jobs, seed=cfg.seed, **overrides)
    adapter.setup({"split_mode": "split_dir", "split_dir": split_dir,
                   "out_root": str(out_root or results_root())})
    return adapter


def _render(m: dict) -> str:
    """Adapter conversations hold {role, content} messages and agent steps
    {step, reasoning, action, env_feedback}; steps are rendered as ASSISTANT blocks."""
    if "role" in m:
        return f"{m['role'].upper()}: {m['content']}"
    return (f"ASSISTANT: [step {m.get('step')}] {m.get('reasoning', '')}\n"
            f"ACTION: {m.get('action', '')}\nENV: {m.get('env_feedback', '')}")


class Rollouts:
    def __init__(self, adapter: WebMallAdapter, cfg: C4Config) -> None:
        self.adapter = adapter
        self.cfg = cfg

    def train(self, skill: str, iteration: int, out_dir: Path) -> list[dict]:
        items = self.adapter.dataloader.train_items
        ids = train_batch_ids(items, iteration, self.cfg.train_batch_size, self.cfg.seed)
        by_id = {it["id"]: it for it in items}
        batch = WebMallBatch("train", [by_id[i] for i in ids])
        return self.adapter.rollout(batch, skill, str(out_dir))

    def val(self, skill: str, out_dir: Path) -> ValResult:
        batch = WebMallBatch("val", list(self.adapter.dataloader.val_items))
        results = self.adapter.rollout(batch, skill, str(out_dir))
        leaked = (Path(out_dir) / "leakage_report.json").exists()
        u = 0.0 if leaked else utility(results, self.cfg.gate_mixed_weight)
        return ValResult(u, results, leaked)

    @staticmethod
    def worst(results: list[dict], rng: random.Random) -> dict | None:
        failed = [r for r in results if r["hard"] != 1 and not r.get("env_error")]
        if not failed:
            return None
        low = min((r["hard"], r["soft"]) for r in failed)
        return rng.choice([r for r in failed if (r["hard"], r["soft"]) == low])

    @staticmethod
    def failure_trace(out_dir: Path, task_id: str) -> str:
        conv = json.loads((Path(out_dir) / "predictions" / task_id / "conversation.json").read_text())
        return "\n\n".join(_render(m) for m in conv)
