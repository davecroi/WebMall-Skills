# C3 skill lineage (SkillOpt on WebMall)

Val F1 = mean per-task F1 over 21 val tasks × 1 repeat (the gate score); val CR = mean task completion. ★ = became the new best skill; the last ★ is `SKILL.md`.

| Version | Epoch | Parent | Edits | Val F1 before → after | Val CR | Decision | Best |
|---|---|---|---|---|---|---|---|
| v0000 |  | — | base skill | — → 0.429 | 0.429 | seed | ★ |
| v0001 | 1 | v0000 | append: - **Strict Dynamic Element & Bid Management**: Browser inter…; append: - **Treat Click Timeouts as Non-Fatal**: Many sites trigger …; append: - **Reliable Search & Dropdown Submission**: Prefer pressing…; append: - **Handle Empty Results & Sort First**: When a site explici… | 0.429 → 0.430 | 0.333 | rejected (gate) |  |
| v0002 | 1 | v0000 | append: - **Safe Pagination Navigation**: When click-based paginatio…; append: - **Always Verify Specs Before Submission**: For tasks requi…; append: - **Reliable Search & Form Submission**: When clicking a sea… | 0.429 → 0.441 | 0.333 | rejected (gate) |  |
| v0003 | 2 | v0000 | append: ## Search & Navigation Guidelines - **Handle Form Race Condi…; append: ## Checkout Completion Workflow Fill the checkout form stric… | 0.429 → 0.626 | 0.476 | accepted | ★ |
| v0004 | 2 | v0003 | replace: ### Safe Pagination & Navigation State Reset When browsing m…; replace: - **Handle Form Race Conditions Gracefully**: Filling a sear… | 0.626 → 0.535 | 0.476 | rejected (gate) |  |

## WebMall aggregate metrics of accepted versions (val)

| Version | CR | P | R | F1 | Env errors |
|---|---|---|---|---|---|
| v0000 | 0.429 | 0.429 | 0.429 | 0.429 | 0 |
| v0003 | 0.476 | 0.649 | 0.618 | 0.633 | 0 |

Cost: $1.62 total (target $1.54, optimizer $0.08), 157 rollouts; ledger shared by pilot and full run.
