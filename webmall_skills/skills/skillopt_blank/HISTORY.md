# C3 skill lineage (SkillOpt on WebMall)

Val F1 = mean per-task F1 over 21 val tasks × 1 repeat (the gate score); val CR = mean task completion. ★ = became the new best skill; the last ★ is `SKILL.md`.

| Version | Epoch | Parent | Edits | Val F1 before → after | Val CR | Decision | Best |
|---|---|---|---|---|---|---|---|
| v0000 |  | — | base skill | — → 0.738 | 0.667 | seed | ★ |
| v0001 | 1 | v0000 | append: # WebMall Task Skill ## Environment & Final Submission - Fou…; append: ## Timeouts, retries, and URL discipline - A `TimeoutError: …; append: ## Product Search Strategy - Search each shop via `http://lo…; append: ## Multi-shop workflow and step budget - Cover ALL shops bef… | 0.738 → 0.730 | 0.619 | rejected (gate) |  |
| v0002 | 1 | v0000 | append: # WebMall Skill ## Step budget & submission (plan around thi…; append: ## Efficient searching (protects the step budget) - Generic …; append: ## Qualification and tie rules - Base qualification on the s… | 0.738 → — | — | rejected (test_leakage) |  |
| v0003 | 2 | v0000 | append: ## Timeout and stale-element handling - After any action err…; append: ## Multi-shop comparison protocol - A shop counts as verifie… | 0.738 → — | — | rejected (test_leakage) |  |
| v0004 | 2 | v0000 | append: ## Submission discipline - Reserve the final 2-3 steps of ev…; append: ## Memory ledger - Keep a running memory block at every step… | 0.738 → 0.816 | 0.667 | accepted | ★ |

## WebMall aggregate metrics of accepted versions (val)

| Version | CR | P | R | F1 | Env errors |
|---|---|---|---|---|---|
| v0000 | 0.667 | 0.741 | 0.745 | 0.743 | 0 |
| v0004 | 0.667 | 0.818 | 0.825 | 0.821 | 0 |

Cost: $3.56 total (target $3.38, optimizer $0.17), 115 rollouts; ledger shared by pilot and full run.
