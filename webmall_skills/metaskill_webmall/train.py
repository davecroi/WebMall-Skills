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
import sys
from collections import Counter
from pathlib import Path

import yaml

from webmall_skills.metaskill_webmall.config import C4_CONFIG, LLM, C4Config, load_config, load_meta
from webmall_skills.metaskill_webmall.fast_loop import commit_iteration, run_iteration
from webmall_skills.metaskill_webmall.graph import EvolutionGraph
from webmall_skills.metaskill_webmall.rollouts import Rollouts, make_adapter
from webmall_skills.metaskill_webmall.slow_loop import update_meta
from webmall_skills.paths import REPO_ROOT, resolve
from webmall_skills.skillopt_webmall.budget import BudgetExceeded


def configure_llm(cfg: C4Config) -> LLM:
    from webmall_skills.skillopt_webmall.train import configure_env

    configure_env()
    from skillopt.model import chat_optimizer, set_optimizer_backend, set_optimizer_deployment

    set_optimizer_backend("openai_compatible")
    set_optimizer_deployment(cfg.model)
    return lambda system, user, stage: chat_optimizer(system, user, stage=stage)[0]


def _write_best(out_root: Path, graph: EvolutionGraph) -> None:
    (out_root / "best_skill.md").write_text(graph.best().skill, encoding="utf-8")


def run(cfg: C4Config, out_root: Path, llm: LLM, rollouts: Rollouts) -> EvolutionGraph:
    out_root = Path(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    config_path, graph_path = out_root / "config.json", out_root / "graph.json"
    if not config_path.exists():
        config_path.write_text(json.dumps(dataclasses.asdict(cfg), indent=2), encoding="utf-8")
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
            meta, rec = update_meta(graph, draft, llm, cfg, out_root / "meta_updates" / f"mu{idx:02d}",
                                    idx, rng)
            graph.meta_updates.append(rec)
            commit_iteration(graph, draft, meta, rec.id)
        else:
            commit_iteration(graph, draft, parent.meta, None)
        graph.save(graph_path)
        _write_best(out_root, graph)
    rollouts.adapter.budget.save()  # optimizer tokens spent after the last rollout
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
        rollouts.adapter.budget.save()
        return 3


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
    llm = configure_llm(cfg)
    rollouts = Rollouts(make_adapter(cfg, out_root=out_root), cfg)
    sys.exit(run_and_stop(cfg, out_root, llm, rollouts))


if __name__ == "__main__":
    main()
