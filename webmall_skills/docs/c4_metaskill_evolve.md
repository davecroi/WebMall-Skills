# Condition C4: MetaSkill-Evolve on WebMall (setup and thesis justification)

This document fixes the setup of condition C4 (implemented in `webmall_skills/metaskill_webmall/`). It records what C4
is, how it maps to the original paper, where and why it deviates, and how it relates to the
other three conditions. It is meant both as the reference for the implementation and as the
source for the "Experimental conditions" and "Slow loop" sections of the thesis.

Agreed on 2026-11-18. Last updated: 2026-11-18. Status: implemented, not yet run.

Reference paper: Z. Wang, M. Yan, J. Bi, S. Yan, V. Tresp, Y. Ma. *MetaSkill-Evolve:
Recursive Self-Improvement of LLM Agents via Two-Timescale Meta-Skill Evolution.*
arXiv:2607.05297, 2026 (bib key `wang2026metaskill`). Section, equation, algorithm and table
numbers below refer to that paper.

## 1. The four conditions

The thesis compares four complete methods on the same 33 held-out test tasks:

| ID | Condition | Skill used at test time | How it was obtained |
|---|---|---|---|
| C1 | No skill | none | — |
| C2 | Static skill | `webmall_skills/skills/lite/SKILL.md` | hand-built (see `skills/README.md`) |
| C3 | SkillOpt | best skill of the SkillOpt run `glm_lite` | SkillOpt fast loop, started from lite |
| C4 | MetaSkill-Evolve | best skill of the C4 run | MetaSkill-Evolve, started from lite |

C3 vs. C4 is a comparison of **two self-improvement frameworks**, not an isolation of the
meta-skill alone. The paper's own "Single-Level Evolution" baseline (its five-agent pipeline
with the slow loop frozen) is **not** run: it would isolate the meta-skill, but that is not a
question of this thesis. The conditions table in the thesis should word the C4 row
accordingly, e.g. *"Value of a self-improving improvement procedure (C4 vs. C3)"* rather than
*"isolates recursive meta-evolution"*.

Why the distinction matters: C3 and C4 differ in two ways at once.

1. **The fast loop.** SkillOpt reflects on many train failures, merges them into one patch
   and gates one candidate per step on one line of versions. MetaSkill-Evolve diagnoses the
   single worst train failure, proposes K sibling edits per iteration and keeps a graph of
   all versions from which any archived node can be picked again.
2. **The meta-skill.** SkillOpt's improvement prompts are fixed; MetaSkill-Evolve rewrites
   its own five improvement policies every H iterations.

A difference between C3 and C4 is therefore attributable to the framework as a whole, and
the thesis must not claim it is caused by meta-evolution alone.

## 2. What C4 is

C4 is a **reimplementation** of MetaSkill-Evolve. No official code has been released (no
repository is linked from arXiv, alphaXiv or Hugging Face as of 2026-11-18), so C4 follows
Algorithms 1 and 2, Eq. 3 and 4, and the defaults of Appendix D. Every deviation is listed in
§5.

### Branch state and meta-skill (§3.2)

Every node in the evolution graph carries a branch state b = (s, m, h):

- **s**, the task skill: the `SKILL.md` injected into the WebMall agent (same injection as
  C2 and C3, under `## Skill Knowledge`).
- **m = (ψ, σ, α, π, ε)**, the meta-skill: five Markdown files, one per pipeline agent.
  - ψ, diagnosis policy (Analyzer): failure → tag φ and analysis a
  - σ, sharing policy (Retriever): picks same-branch and cross-branch inspirations matching φ
  - α, allocation policy (Allocator): sets the child budget K ∈ [1, K_max]
  - π, edit-proposal policy (Proposer): writes an edit from the worst case, the analysis and the inspirations
  - ε, edit-executor policy (Evolver): applies the edit to the skill file and verifies it changed
- **h**, the branch's iteration history.

The meta-skill never reaches the WebMall agent. Only s is injected at rollout time.

### Fast loop: one iteration (Algorithm 1)

1. **Select a parent** v from the frontier by Eq. 4:
   v* = argmax η₁·U_v + η₂·P̂_v + η₃·N_v, where U_v is the node's val score, P̂_v the mean
   ΔU of its children (Eq. 3; 0 without children) and N_v = 1 / (1 + times_selected_v).
2. **Restore** the parent's s_v and m_v.
3. **Run s_v on a train batch** and take its worst-scoring task as the diagnostic target. If
   no task fails, the iteration ends with `all_passed`.
4. **Analyzer (ψ)** diagnoses the failure: tag φ and analysis a.
5. **Retriever (σ)** returns inspirations from the graph: same branch and other branches.
6. **Allocator (α)** chooses K ∈ [1, K_max].
7. **For k = 1..K**: restore s_v, the Proposer (π) writes edit δ_k (with a diversity hint
   when K > 1), the Evolver (ε) applies it → child s′_k, scored on the val split → ΔU_k = U′_k − U_v.
8. Every **H** iterations, run the slow loop (below) before committing the children.
9. **Commit** all children to the graph. A child enters the archive (the pool of possible
   parents) only if ΔU_k > 0 against **its own parent**. Others stay in the graph as
   inspirations but are never picked as parents.

### Slow loop: meta-skill update (Algorithm 2, §3.5)

Every H iterations:

1. P̂ = mean ΔU over the last H iterations' children of the branch (meta-productivity).
2. Fold the tags, diagnoses and outcomes of that window plus P̂ into a synthetic
   meta-failure trace f_m.
3. Run the **same five agents** on f_m, with the meta-skill files as the edit target: the
   Analyzer names the most implicated component (round-robin fallback over ψ, σ, α, π, ε if
   its diagnosis is empty or points at the task skill), the Retriever finds matching
   meta-failures in other branches, the Allocator sets K_m, and for each of the K_m rounds
   the Proposer and Evolver rewrite **all five** files. Child k+1 starts from child k's
   files (accumulating, not independent siblings).
4. The resulting five files become the meta-skill of the children committed in this
   iteration. Each branch carries its own meta-skill; lineages share improvements only
   through retrieval.

### Iterations vs. children, compared with SkillOpt

| | C3: SkillOpt | C4: MetaSkill-Evolve |
|---|---|---|
| Unit of work | step: 1 candidate | iteration: K candidates (children) |
| Edit built from | many train failures, reflected in minibatches and merged | the single worst train failure |
| Candidates per round | 1 | K ∈ {1, 2}, each a different edit of the same parent |
| Next round starts from | the current best skill | any archived node, chosen by Eq. 4 |
| Candidate kept when | it beats the global best on val | it beats its own parent on val |
| Improvement procedure | fixed prompts | five Markdown policies, rewritten every H iterations |
| Rounds in this thesis | 4 steps (2 epochs × 2) | 5 iterations |
| Candidates in this thesis | 4 | 5–10 |

## 3. Settings

### Paper defaults kept (Appendix D)

| Setting | Value |
|---|---|
| Fast iterations | 5 |
| Meta-update horizon H | 2 (meta-updates after iterations 2 and 4) |
| Frontier weights η₁, η₂, η₃ | 1.0, 0.5, 0.25 |
| Frontier size | 3 |
| Initial K (before the Allocator adapts) | 2 |
| Cross-branch retrieval | p_cross = 0.2, L_same = 3, L_cross = 2, over-fetched 3× before LLM re-ranking |
| Child acceptance | ΔU > 0 against the parent |
| Test-time skill | archived node with the highest val score |

### Changed for this thesis

| Setting | Paper | C4 | Why |
|---|---|---|---|
| K_max | 3 | **2** | Budget. The Allocator still chooses K ∈ {1, 2} adaptively, so α stays a live, evolving component. This is a hyperparameter change, not the paper's −α ablation (fixed K=2, Table 3), which was the most harmful ablation on OfficeQA. |
| Backbone (all five agents and the target agent) | Gemma-4 31B | `z-ai/glm-5.3-flash` via OpenRouter | Same model as C3, so C3 and C4 differ only in the framework. Optimizer = target, as in the paper (one frozen backbone). |
| Utility U(s) | accuracy on a val batch | 0.96 × mean CR + 0.04 × mean per-task F1 over all 21 val tasks | Identical to C3's gate metric, so "better on val" means the same in both conditions. Completion decides; F1 only breaks ties. |
| Starting skill s₀ | hand-authored task skill | `webmall_skills/skills/lite/SKILL.md` | Same start as C3 (`glm_lite`) and same skill as C2. |
| Data split | stratified train/val/test per benchmark | `webmall_skills/split/split_v2` (26 train / 21 val / 33 test) | Same split as C3; test is never seen by the loop. |
| Train batch per iteration | 6 categories × 3 samples | 13 train tasks, round-robin over categories (my call) | Matches C3's batch size of 13; WebMall has 11 categories and only 26 train tasks. |
| Initial meta-skill m₀ | brief role descriptions (Appendix C), not published | five short role descriptions written for this thesis, committed before the run | The paper's initial files are not released. They are disclosed in the appendix of the thesis. |

### Shared infrastructure with C3

C4 reuses, unchanged, from `webmall_skills/skillopt_webmall/`:

- rollouts through AgentLab with skill injection (`runner.py`, `agent_config.py`)
- scoring with WebMall's formulas (`scoring.py`) and condensed trajectories for diagnosis (`trajectory.py`)
- the val rollout cache keyed by skill-text hash (`cache.py`): children identical to an
  earlier version are not re-run. C4 uses its own cache namespace
  (`skillopt_results/rollout_cache_h12`, config key `cache_dir`), because the shared cache
  predates harness changes H11 (2026-11-17) and H12 (2026-11-18), and the pilot's cache
  (`rollout_cache_h11`) predates H12. The root val is therefore re-run (21 rollouts, ≈ $0.40).
- the test-leakage guard (`leakage.py`): a child that contains test-task phrases is rejected
  before its val rollouts. It applies to task-skill children only; meta-skill files never
  reach the agent.
- the budget ledger with a hard ceiling (`budget.py`): own ledger
  `skillopt_results/c4_ledger.json`, ceiling **$15**
- the held-out test evaluation (`test_eval.py` or `run_webmall_study.py` on `webmall_skills_test`)

## 4. Budget

Measured cost per rollout in `glm_lite`: $2.31 / 136 rollouts ≈ $0.017.

| Run | Candidates | Rollouts | Cost |
|---|---|---|---|
| C3 `glm_lite` (as run) | 4 | 136 (4 × (13 train + 21 val)) | $2.31 (ledger) / $1.96 (OpenRouter) |
| C4, K_max = 2 | 5–10 | ≤ 5 × (13 + 2 × 21) = 275 | ≤ ~$4.70 plus pipeline-agent tokens |
| C4 test evaluation | — | 33 | ~$0.20 |

A budget matched to C3 (136 rollouts) was considered and rejected: with K = 2 one iteration
costs ~55 rollouts, so 136 rollouts buy about 2.5 iterations and at most one meta-update at
H = 2, and the slow loop would barely run. Instead C4 runs the paper's 5 iterations, and
the thesis reports cost (rollouts, tokens, USD) per condition next to accuracy. C4 searches
more than C3 (up to 2.5× the candidates), and the cost columns make that visible.

## 5. Deviations from the paper (for the thesis)

1. **Reimplementation.** No code is available. The algorithm follows Alg. 1 and 2, Eq. 3
   and 4, and Appendix A–D. Prompt wording of the five agents is ours.
2. **K_max = 2** instead of 3, Allocator kept adaptive (budget).
3. **Backbone:** GLM-5.3-flash instead of Gemma-4 31B, shared with C3 and all four conditions.
4. **Utility:** C3's mixed CR/F1 gate metric on all 21 val tasks instead of accuracy on a
   val batch.
5. **Train batch:** 13 tasks round-robin over WebMall's 11 categories instead of 6 × 3.
6. **Initial meta-skill:** written for this thesis (the paper's are not released), disclosed.
7. **Single run.** The target agent uses temperature 1 (as C3); the optimizer sends no
   temperature (provider default). Val scores are noisy (21 tasks; one task ≈ 0.046 of U), so
   ΔU > 0 can be a single task flipping. The same holds for C3's gate.
8. **No Single-Level ablation.** C4 vs. C3 is a framework comparison (§1).
9. **p_cross scope.** The paper's cross-branch probability p_cross = 0.2 is applied once per
   iteration: with probability 0.2 the cross-branch candidates enter retrieval in that
   iteration, otherwise only the same-branch pool is searched.
10. **Frontier and parent.** The frontier is the top 3 of the archive by Eq. 4 and the parent
    is its first entry (the argmax of Eq. 4); the other two frontier entries are not sampled.
11. **Branch definition.** Same branch of a node v = its ancestors plus its own children;
    cross branch = every other non-root node except v (siblings and their subtrees included).
12. **Leak scoring.** A child rejected by the leakage guard is scored U = 0 without val
    rollouts, so its ΔU = −U_parent feeds P̂ (Eq. 3) and the Allocator's history; it never
    enters the archive.
13. **Own val cache.** C4 does not share C3's rollout cache (`cache_dir`, §3): the cached
    val rollouts predate H11 and H12, and mixing harnesses would bias root vs. children. The root
    val is re-run (21 rollouts, ≈ $0.40).
14. **Harness difference to C2/C3.** C2 and C3 (`glm_lite`, and its test run) ran before
    harness changes H11 and H12, while C4 runs with both (see `harness_changes.md`). Unless
    C1–C3 are re-run on the same frozen harness, the C3 vs. C4 comparison carries a harness
    difference. The C4 pilot (2026-11-18) ran with H11 only.
15. **Tag protection.** GLM-5.3-flash cannot reproduce the literal `<think>` / `</think>`
    (pilot run, 2026-11-18), so they are replaced by `[[THINK_OPEN]]` / `[[THINK_CLOSE]]` in
    every optimizer prompt and restored in every reply (`llm_io.py`); Evolver rewrites would
    otherwise corrupt the lite skill's `<think>` line.

## 6. How to argue it in the thesis

- **Placement.** C4 is the fourth rung of the ladder no skill → static skill → SkillOpt →
  MetaSkill-Evolve, mirroring the paper's own progression No-Skill → Static → Single-Level →
  MetaSkill-Evolve (Fig. 1, Table 1), with SkillOpt as the single-level self-improver.
- **Why MetaSkill-Evolve.** It is the only published method in which the improvement
  procedure itself is evolved with the same pipeline that evolves the skill (recursive
  self-improvement on skill files, §1–2), which is the step beyond SkillOpt's fixed
  analyze → edit → gate loop.
- **Faithfulness.** Two timescales, five typed meta-skill components, frontier selection by
  Eq. 4, archive rule ΔU > 0, H = 2 and the Appendix D defaults are kept. The only
  algorithmic hyperparameter changed is K_max (3 → 2), and the Allocator still adapts K.
- **Fairness to C3.** Same backbone, split, starting skill, val metric, leakage guard and
  test evaluation. The remaining differences are the framework itself and the search budget,
  and the latter is reported.
- **What a result means.** C4 > C3 shows that the full MetaSkill-Evolve framework beats
  SkillOpt on WebMall at about 2× the optimisation cost; it does not show that meta-evolution
  alone causes the gain (the paper's Single-Level ablation would be needed for that, Table 3,
  "No meta-updates"). C4 ≤ C3 is also informative: the paper's gains came on benchmarks with
  much more headroom (+6.4 / +8.1 points over Single-Level on OfficeQA / SealQA, +1.9 on the
  near-ceiling ALFWorld), with 5 iterations on a larger val set.

## 7. Implementation decisions

- Graph storage is JSON (`graph.json`, written atomically after every iteration), not SQLite.
- Agents are structured-JSON calls through SkillOpt's `chat_optimizer`: a fixed output frame plus the evolvable policy appended.
- The Evolver rewrites the full document; a nested-fence parser extracts it, and a changed hash, non-empty text and a 50 % length floor are checked.
- p_cross is applied per iteration (whether cross-branch candidates enter retrieval), see §5.9.
- The frontier is the archive's top 3 by Eq. 4 and the parent is its first entry, see §5.10.
- Branch pools (R10): same branch = ancestors + own children, cross = the rest, see §5.11.
- A failed child (no proposal or no valid edit, R9) is stored with the parent's skill and utility, status "failed (no edit)", ΔU = 0.
- A leaked child scores U = 0, so its ΔU = −U_parent feeds P̂ and the allocator history, see §5.12.
- When the slow-loop Analyzer's target is invalid (R7, `target_valid` False), the round-robin over ψ, σ, α, π, ε is used.
- The slow-loop Proposer refines the same file across rounds (R11).
- The Allocator's history is the last 4 child deltas along the lineage.
- A redone iteration starts from a clean directory (R6).
- A run resumes from `graph.json`, and stops when the budget ledger is exhausted.
- The lineage export (`export_lineage.py`) writes `webmall_skills/skills/metaskill/` and refuses to overwrite an `--out` folder that is not an earlier export (R4); the best skill is then selectable as `skill = "metaskill"`.
- Raw outputs go to `skillopt_results/c4/`, the console log next to it, and a `budget_history.md` row is logged after every run (see `CLAUDE.md`).
- `<think>` / `</think>` are replaced by `[[THINK_OPEN]]` / `[[THINK_CLOSE]]` in every optimizer prompt and restored in every reply, because GLM-5.3-flash cannot reproduce the literal tag (pilot run, 2026-11-18). Every optimizer call is logged to `<run>/llm_calls.jsonl`.
- Train batches repeat with period 2 (iterations 1, 3, 5 share one window and 2, 4 the other), like C3's epochs.
- A meta update is skipped, not deferred, when iteration 2 or 4 has no children (all train tasks passed).
- Initial K = 2 is the Allocator's fallback; the Allocator chooses K from iteration 1 on, and the m0 policy asks for K_max when there is no history.
- The refreshed meta is committed only with that iteration's children (paper Alg. 1 lines 15–17; nodes are never revised in place), so an evolved meta is used only once one of those children is archived and selected (R13). `HISTORY.md` reports how many iterations ran under an evolved meta.
