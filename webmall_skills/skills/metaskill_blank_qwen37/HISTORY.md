# C4 skill lineage (MetaSkill-Evolve on WebMall)

U = utility on the val split; ΔU = U minus the parent's U. ★ = best archived node (its skill is `SKILL.md`).

| Node | Iteration | Parent | Tag | Change | U val | ΔU | Status | Meta | Best |
|---|---|---|---|---|---|---|---|---|---|
| n0000 | 0 | — | — | — | 0.429 | — | root | m0 |  |
| n0001 | 1 | n0000 | incomplete-cross-shop-search-and-verification | Add a new subsection titled "Exhaustive Search & Verification": Before concluding searches on any shop, explicitly pagin | 0.434 | +0.005 | archived | m0 |  |
| n0002 | 1 | n0000 | incomplete-cross-shop-search-and-verification | Insert a mandatory verification rule: 'Before comparing metrics across shops, explicitly paginate through all result pag | 0.383 | -0.045 | not archived | m0 |  |
| n0003 | 2 | n0001 | failed-to-relax-search-upon-zero-results | Append the following subsection after 'Exhaustive Search & Verification':  ### Fallback Strategy for Zero Results When a | 0.525 | +0.091 | archived | mu01 |  |
| n0004 | 2 | n0001 | failed-to-relax-search-upon-zero-results | Insert the following rule at the beginning of the section: "If a targeted search yields zero results, immediately broade | 0.384 | -0.050 | not archived | mu01 |  |
| n0005 | 3 | n0003 | wrong-answer-format | Append a new subsection titled 'Checkout Product URL Submission': When a task instructs adding a specific product to a c | 0.289 | -0.236 | not archived | mu01 |  |
| n0006 | 3 | n0003 | wrong-answer-format | Add a new subsection titled "Result Fallback Check": Before navigating to the submission page, determine if the precedin | 0.431 | -0.093 | not archived | mu01 |  |
| n0007 | 4 | n0001 | assumed-rgb-in-title | Insert after the sentence 'Do not rely on category listings or summaries.' the following directive: "Never infer feature | 0.192 | -0.242 | not archived | mu02 |  |
| n0008 | 4 | n0001 | assumed-rgb-in-title | Append a new subsection titled `### Feature Confirmation Protocol` containing: "When evaluating candidates, never discar | 0.478 | +0.044 | archived | mu02 |  |
| n0009 | 5 | n0008 | bad-answer-format | Append a new subsection titled 'Exact URL Submission Protocol': When a task requires submitting a product URL as the fin | 0.525 | +0.047 | archived | mu02 | ★ |

Iterations run under an evolved meta-skill: 2 of 5

## Meta updates

| Id | Iteration | P̂ | Target | Tag | K_m | Changed files |
|---|---|---|---|---|---|---|
| mu01 | 2 | 0.000 | psi | skipped-shop-after-zero-results | 2 | allocator.md, analyzer.md, evolver.md, proposer.md, retriever.md |
| mu02 | 4 | -0.039 | pi | Assumed feature absence from listing titles | 2 | allocator.md, analyzer.md, evolver.md, proposer.md, retriever.md |
