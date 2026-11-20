"""C4 entry point: 5-iteration MetaSkill-Evolve run with resume and a clean stop on budget.

    Browsergym/.venv/bin/python -m webmall_skills.metaskill_webmall.train --out_root skillopt_results/c4

Layout under out_root: graph.json, config.json, root_val/, iterations/itNN/,
meta_updates/muNN/, best_skill.md.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
import random
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from collections import Counter
from collections.abc import Callable
from pathlib import Path

import yaml

from webmall_skills.metaskill_webmall.config import C4_CONFIG, LLM, C4Config, load_config, load_meta
from webmall_skills.metaskill_webmall.fast_loop import commit_iteration, run_iteration
from webmall_skills.metaskill_webmall.graph import EvolutionGraph
from webmall_skills.metaskill_webmall.llm_io import wrap_llm
from webmall_skills.metaskill_webmall.rollouts import Rollouts, make_adapter
from webmall_skills.metaskill_webmall.slow_loop import update_meta
from webmall_skills.paths import REPO_ROOT, resolve
from webmall_skills.skillopt_webmall.budget import BudgetExceeded


RETRY_DELAYS = (60, 120, 300)   # seconds between the up-to-4 attempts of one optimizer call
_sleep = time.sleep


def with_retries(fn: Callable, delays=None, sleep=None):
    """Call fn(); on any Exception (not KeyboardInterrupt) sleep and retry once per delay,
    then re-raise the last error."""
    delays = RETRY_DELAYS if delays is None else delays
    sleep = _sleep if sleep is None else sleep
    for delay in delays:
        try:
            return fn()
        except Exception as e:  # noqa: BLE001 - provider hiccups come in many types
            print(f"[retry] optimizer call failed ({type(e).__name__}: {e}); retrying in {delay}s")
            sleep(delay)
    return fn()


def _git_head(cwd: Path) -> str | None:
    try:
        r = subprocess.run(["git", "-C", str(cwd), "rev-parse", "HEAD"], capture_output=True,
                           text=True, check=False)
    except OSError:
        return None
    out = r.stdout.strip()
    return out if r.returncode == 0 and out else None


def provenance() -> dict:
    return {
        "repo_commit": _git_head(REPO_ROOT),
        "agentlab_commit": _git_head(REPO_ROOT / "AgentLab"),
        "browsergym_commit": _git_head(REPO_ROOT / "Browsergym"),
        "optimizer_temperature": None,
        "optimizer_temperature_note": "no temperature is sent to the optimizer (provider default)",
        "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def _write_config(out_root: Path, cfg: C4Config) -> None:
    fields = dataclasses.asdict(cfg)
    path = out_root / "config.json"
    payload = json.dumps({**fields, "provenance": provenance()}, indent=2)
    if not path.exists():
        path.write_text(payload, encoding="utf-8")
        return
    old = json.loads(path.read_text(encoding="utf-8"))
    old_fields = {k: v for k, v in old.items() if k != "provenance"}
    if json.loads(json.dumps(fields)) == old_fields:
        return
    n = 1
    while (out_root / f"config_resume_{n}.json").exists():
        n += 1
    (out_root / f"config_resume_{n}.json").write_text(payload, encoding="utf-8")
    print(f"[warning] config differs from {path.name} on resume; wrote config_resume_{n}.json")


def configure_llm(cfg: C4Config, log_path: Path | None = None) -> LLM:
    from webmall_skills.skillopt_webmall.train import configure_env

    configure_env()
    from skillopt.model import chat_optimizer, set_optimizer_backend, set_optimizer_deployment

    set_optimizer_backend("openai_compatible")
    set_optimizer_deployment(cfg.model)
    return wrap_llm(lambda system, user, stage: with_retries(
        lambda: chat_optimizer(system, user, stage=stage)[0]), log_path)


def _write_best(out_root: Path, graph: EvolutionGraph) -> None:
    (out_root / "best_skill.md").write_text(graph.best().skill, encoding="utf-8")


def run(cfg: C4Config, out_root: Path, llm: LLM, rollouts: Rollouts) -> EvolutionGraph:
    out_root = Path(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    graph_path = out_root / "graph.json"
    _write_config(out_root, cfg)
    if graph_path.exists():
        graph = EvolutionGraph.load(graph_path)
    else:
        graph = EvolutionGraph()
        text = resolve(cfg.skill_init).read_text(encoding="utf-8")
        meta = load_meta(resolve(cfg.meta_init_dir))
        graph.add_root(text, meta, rollouts.val(text, out_root / "root_val").utility)
        graph.save(graph_path)
    for t in range(graph.completed_iterations() + 1, cfg.iterations + 1):
        rng = random.Random(cfg.seed + t)
        # undo the selection counts of a crashed iteration: only committed records count
        counts = Counter(r.parent for r in graph.iterations)
        for node in graph.nodes.values():
            node.times_selected = counts.get(node.id, 0)
        parent = graph.select_parent(cfg.eta, cfg.frontier_size)
        draft = run_iteration(graph, parent, t, rollouts, llm, cfg,
                              out_root / "iterations" / f"it{t:02d}", rng)
        if t % cfg.meta_horizon == 0 and draft.children:
            idx = len(graph.meta_updates) + 1
            mu_dir = out_root / "meta_updates" / f"mu{idx:02d}"
            shutil.rmtree(mu_dir, ignore_errors=True)
            meta, rec = update_meta(graph, draft, llm, cfg, mu_dir, idx, rng)
            graph.meta_updates.append(rec)
            commit_iteration(graph, draft, meta, rec.id)
        else:
            commit_iteration(graph, draft, parent.meta, None)
        graph.save(graph_path)
        _write_best(out_root, graph)
    return graph


def run_and_stop(cfg: C4Config, out_root: Path, llm: LLM, rollouts: Rollouts) -> int:
    """0 on success; 3 when the budget ceiling stopped the run (best skill so far is written)."""
    try:
        run(cfg, out_root, llm, rollouts)
        return 0
    except BudgetExceeded as e:
        print(f"\n[budget] {e}\nRun stopped; best_skill.md in out_root is the best skill so far.")
        graph_path = Path(out_root) / "graph.json"
        if graph_path.exists():
            _write_best(Path(out_root), EvolutionGraph.load(graph_path))
        return 3
    finally:
        rollouts.adapter.budget.save()  # optimizer tokens spent after the last rollout, on every exit


def main() -> None:
    ap = argparse.ArgumentParser(description="Run C4 (MetaSkill-Evolve) on WebMall")
    ap.add_argument("--config", default=str(C4_CONFIG))
    ap.add_argument("--out_root", default="skillopt_results/c4")
    ap.add_argument("--set", dest="overrides", action="append", default=[], metavar="KEY=VALUE")
    args = ap.parse_args()
    os.chdir(REPO_ROOT)
    overrides = {}
    for item in args.overrides:
        key, sep, value = item.partition("=")
        if not sep:
            raise SystemExit(f"--set expects KEY=VALUE, got: {item}")
        overrides[key] = yaml.safe_load(value)
    cfg = load_config(Path(args.config), overrides)
    for key in ("skill_init", "meta_init_dir", "split_dir"):
        path = resolve(getattr(cfg, key))
        if not path.exists():
            raise SystemExit(f"{key} not found: {getattr(cfg, key)} (resolved to {path})")
    out_root = resolve(args.out_root)
    from webmall_skills.skillopt_webmall.agent_config import set_target_model

    set_target_model(cfg.model)  # rollouts run the config's model (optimizer uses it too)
    llm = configure_llm(cfg, log_path=out_root / "llm_calls.jsonl")
    rollouts = Rollouts(make_adapter(cfg, out_root=out_root), cfg)
    sys.exit(run_and_stop(cfg, out_root, llm, rollouts))


if __name__ == "__main__":
    main()
