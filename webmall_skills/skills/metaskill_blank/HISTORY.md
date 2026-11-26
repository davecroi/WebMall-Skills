# C4 skill lineage (MetaSkill-Evolve on WebMall)

U = utility on the val split; ΔU = U minus the parent's U. ★ = best archived node (its skill is `SKILL.md`).

| Node | Iteration | Parent | Tag | Change | U val | ΔU | Status | Meta | Best |
|---|---|---|---|---|---|---|---|---|---|
| n0000 | 0 | — | — | — | 0.670 | — | root | m0 |  |
| n0001 | 1 | n0000 | budget-exhausted-before-final-submission | Add the following new section:  ## Final submission and budget discipline 1. Submit early, refine later. As soon as the  | 0.575 | -0.094 | not archived | m0 |  |
| n0002 | 1 | n0000 | budget-exhausted-before-final-submission | Add the following new section:  ## Evidence integrity 1. Record only what was observed. Every URL, price, and spec writt | 0.573 | -0.097 | not archived | m0 |  |
| n0003 | 2 | n0000 | incomplete-shop-sweep-missed-psu-unverified-case-price | Add the following rule to the shop-search/product-comparison section: 'Sweep the category, not just the query. When the  | 0.478 | -0.192 | not archived | mu01 |  |
| n0004 | 2 | n0000 | incomplete-shop-sweep-missed-psu-unverified-case-price | Append two rules to the end of the 'Evidence integrity' section: (a) 'Commit only to confirmed offers. An offer may be s | 0.763 | +0.094 | archived | mu01 | ★ |
| n0005 | 3 | n0004 | trusted-shop-category-over-description | Append to (a): 'Confirmation also covers the task's required product attribute, not just price and URL. An attribute cou | 0.668 | -0.095 | not archived | mu01 |  |
| n0006 | 4 | n0004 | keyword-search-enumeration-missed-product | Add the following new section:  ## Candidate enumeration  Enumerate candidates from the shop's own category listing for  | 0.574 | -0.189 | not archived | mu02 |  |
| n0007 | 4 | n0004 | keyword-search-enumeration-missed-product | Append a new item (c) to the end of the section: "(c) Verified absence. A conclusion that no qualifying or no cheaper of | 0.670 | -0.094 | not archived | mu02 |  |
| n0008 | 5 | n0004 | stopped-too-early-no-final-submission | — | 0.763 | +0.000 | failed (no edit) | mu01 |  |
| n0009 | 5 | n0004 | stopped-too-early-no-final-submission | Append to the end of (b): 'Reserve the budget for verification and finishing. Enumeration ends once the leading candidat | 0.670 | -0.094 | not archived | mu01 |  |

Iterations run under an evolved meta-skill: 3 of 5

## Meta updates

| Id | Iteration | P̂ | Target | Tag | K_m | Changed files |
|---|---|---|---|---|---|---|
| mu01 | 2 | -0.072 | pi | unproductive-additive-proposals-lower-utility | 2 | allocator.md, analyzer.md, evolver.md, proposer.md |
| mu02 | 4 | -0.126 | sigma | unclassified failure | 2 | allocator.md, analyzer.md, evolver.md, proposer.md, retriever.md |
