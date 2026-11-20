# C3 skill lineage (SkillOpt on WebMall)

Val F1 = mean per-task F1 over 21 val tasks × 1 repeat (the gate score); val CR = mean task completion. ★ = became the new best skill; the last ★ is `SKILL.md`.

| Version | Epoch | Parent | Edits | Val F1 before → after | Val CR | Decision | Best |
|---|---|---|---|---|---|---|---|
| v0000 |  | — | base skill | — → 0.515 | 0.381 | seed | ★ |
| v0001 | 1 | v0000 | append: **Pagination & Breadth Rule:** For "cheapest" or "all offers…; append: # 8. Product Specification Verification - Never rely solely …; replace: - **Custom Comboboxes:** Fields like Country, State, Sort Or…; insert_after: **Post-action Verification:** After every `goto`, `click`, o… | 0.515 → 0.725 | 0.619 | accepted | ★ |
| v0002 | 1 | v0001 | replace: # 6. Searching - Submit a search by pressing Enter in the se…; insert_after: - **No Premature Conclusion Rule:** Finding one valid offer …; insert_after: - **Title Distrust & Absolute Verification:** Marketing blur… | 0.725 → 0.635 | 0.476 | rejected (gate) |  |
| v0003 | 2 | v0001 | replace: ## 6. Searching - Submit a search by pressing Enter in the s…; replace: **Custom Comboboxes & Nested Inputs:** Fields like Country, … | 0.725 → 0.485 | 0.381 | rejected (gate) |  |
| v0004 | 2 | v0001 | insert_after: - **Routing Check:** Execute checkout flows ONLY for tasks e…; replace: **Post-action Verification & Timeout Handling:** After every… | 0.725 → 0.605 | 0.476 | rejected (gate) |  |

## WebMall aggregate metrics of accepted versions (val)

| Version | CR | P | R | F1 | Env errors |
|---|---|---|---|---|---|
| v0000 | 0.381 | 0.548 | 0.497 | 0.521 | 0 |
| v0001 | 0.619 | 0.721 | 0.731 | 0.726 | 0 |

Cost: $1.73 total (target $1.65, optimizer $0.09), 157 rollouts; ledger shared by pilot and full run.
