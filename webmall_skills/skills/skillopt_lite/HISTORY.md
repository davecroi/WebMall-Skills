# C3 skill lineage (SkillOpt on WebMall)

Val F1 = mean per-task F1 over 21 val tasks × 1 repeat (the gate score); val CR = mean task completion. ★ = became the new best skill; the last ★ is `SKILL.md`.

| Version | Epoch | Parent | Edits | Val F1 before → after | Val CR | Decision | Best |
|---|---|---|---|---|---|---|---|
| v0000 |  | — | base skill | — → 0.794 | 0.714 | seed | ★ |
| v0001 | 1 | v0000 | append: - The header search box searches products only; a raw `?s=..…; replace: - Country / Region and State / County are dropdown search bo…; replace: By about action 30, stop searching: finish any checkout, the…; insert_after: - Judge attributes from the product's own page, not from the… | 0.794 → 0.707 | 0.619 | rejected (gate) |  |
| v0002 | 1 | v0000 | append: ## 7. Verify every action's effect - After a click that erro…; replace: - If a search finds nothing, use a shorter query: brand plus…; replace: - For a numeric requirement, read the actual value on the pr… | 0.794 → 0.833 | 0.714 | accepted | ★ |
| v0003 | 2 | v0002 | insert_after: - The grader extracts product URLs from the submitted text, …; replace: conclude "this shop has no offer" only after both the catego… | 0.833 → 0.876 | 0.810 | accepted | ★ |
| v0004 | 2 | v0003 | insert_after: - After picking the winning price or winning spec value, sea…; insert_after: - Decide product identity from brand, product line, capacity… | 0.876 → — | — | rejected (test_leakage) |  |

## WebMall aggregate metrics of accepted versions (val)

| Version | CR | P | R | F1 | Env errors |
|---|---|---|---|---|---|
| v0000 | 0.714 | 0.810 | 0.783 | 0.796 | 0 |
| v0002 | 0.714 | 0.834 | 0.840 | 0.837 | 0 |
| v0003 | 0.810 | 0.878 | 0.883 | 0.880 | 0 |

Cost: $3.11 total (target $2.93, optimizer $0.18), 115 rollouts; ledger shared by pilot and full run.
