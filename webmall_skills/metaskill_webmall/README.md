# metaskill_webmall — MetaSkill-Evolve (C4) on WebMall

Not part of upstream WebMall. Reimplementation of MetaSkill-Evolve (arXiv:2607.05297) as
condition C4, with `z-ai/glm-5.3-flash` (via OpenRouter) as backbone of all five agents and
the target agent. Setup, deviations from the paper and implementation decisions:
[`../docs/c4_metaskill_evolve.md`](../docs/c4_metaskill_evolve.md).

## Setup

Same as C3 ([`../skillopt_webmall/README.md`](../skillopt_webmall/README.md)):

    PY=Browsergym/.venv/bin/python
    git submodule update --init SkillOpt
    $PY -m pip install -e SkillOpt
    # .env at the repo root: shop URLs, OPENROUTER_API_KEY
    # shops running (docker_all/README.md)

Run every command from the repo root as `python -m webmall_skills…`. Settings:
`configs/c4.yaml`; override any key with `--set key=value`. `configs/c4_qwen37.yaml` is the same
protocol with Qwen3.7-Flash (`--config webmall_skills/metaskill_webmall/configs/c4_qwen37.yaml`).

## Commands

    $PY -m pytest webmall_skills -q                                             # no browser, no API

    # pilot: one iteration with its own ledger
    $PY -m webmall_skills.metaskill_webmall.train --out_root skillopt_results/c4_pilot \
        --set iterations=1 --set budget_ledger=skillopt_results/c4_pilot_ledger.json

    # full run (resumes from graph.json if the folder exists)
    $PY -m webmall_skills.metaskill_webmall.train --out_root skillopt_results/c4

    # lineage export -> webmall_skills/skills/metaskill/
    $PY -m webmall_skills.metaskill_webmall.export_lineage skillopt_results/c4 \
        --ledger skillopt_results/c4_ledger.json

    # held-out test: in run_webmall_study.py set skill = "metaskill" and run
    # the benchmark webmall_skills_test

After every command that calls the API (also when it fails or is interrupted), log the
OpenRouter budget (`CLAUDE.md`):

    .claude/skills/openrouter-balance/log_balance.sh "<what ran>"

Optimizer calls are retried up to 4 times (waits of 60, 120, 300 s) before a run fails; the budget ledger is saved on every exit.

The export refuses to overwrite an `--out` folder that exists and holds no `HISTORY.md`.

## Where outputs land

| What | Where |
|---|---|
| Evolution graph (nodes, iterations, meta updates) | `<out_root>/graph.json` |
| Run settings and provenance (commits, start time) | `<out_root>/config.json` (`config_resume_N.json` if a resume used different settings) |
| Every optimizer call (protected prompts, raw reply; one JSON line each) | `<out_root>/llm_calls.jsonl` |
| Val rollouts of the root skill | `<out_root>/root_val/` |
| Per-iteration files | `<out_root>/iterations/itNN/` |
| Per-meta-update files | `<out_root>/meta_updates/muNN/` |
| Best skill so far | `<out_root>/best_skill.md` |
| Val rollout cache (own namespace, harness H11 + H12; root val is re-run, ≈ $0.40) | `skillopt_results/rollout_cache_h12/` |
| Cost ledger | `skillopt_results/c4_ledger.json` (pilot: `c4_pilot_ledger.json`) |
| Exported lineage (committed) | `webmall_skills/skills/metaskill/` |

## Modules

| Module | Role |
|---|---|
| `config.py` | `C4Config`, `load_config`, meta-skill keys and file names (`META_KEYS`, `META_FILES`) |
| `graph.py` | Nodes, iteration and meta-update records, archive, Eq. 3/4 frontier, JSON persistence |
| `agents.py` | The five agents (Analyzer, Retriever, Allocator, Proposer, Evolver) as structured-JSON calls |
| `rollouts.py` | Train-batch and val rollouts, utility U, leakage guard, budget |
| `fast_loop.py` | One iteration (Algorithm 1) |
| `slow_loop.py` | Meta-skill update (Algorithm 2) |
| `train.py` | Entry point: setup, loop, resume, budget stop |
| `export_lineage.py` | Run directory to `webmall_skills/skills/metaskill/` |
| `meta_init/` | Initial meta-skill: `analyzer.md`, `retriever.md`, `allocator.md`, `proposer.md`, `evolver.md` |
