# C4 skill lineage (MetaSkill-Evolve on WebMall)

U = utility on the val split; ΔU = U minus the parent's U. ★ = best archived node (its skill is `SKILL.md`).

| Node | Iteration | Parent | Tag | Change | U val | ΔU | Status | Meta | Best |
|---|---|---|---|---|---|---|---|---|---|
| n0000 | 0 | — | — | — | 0.386 | — | root | m0 |  |
| n0001 | 1 | n0000 | brittle-search-strategy-and-premature-termination | Add the following bullet: - If a search yields zero results or mismatched items, switch to category browsing or the shop | 0.385 | -0.001 | not archived | m0 |  |
| n0002 | 1 | n0000 | brittle-search-strategy-and-premature-termination | Add the following bullet: - Mandatory Shop Exhaustion Check: Before marking a shop as having no results or moving on, op | 0.431 | +0.045 | archived | m0 |  |
| n0003 | 2 | n0002 | wasted-steps-on-verification | Add a new bullet point: "- Verify requirements directly from search or category result listings. Do not navigate to indi | 0.384 | -0.047 | not archived | mu01 |  |
| n0004 | 3 | n0002 | stopped-too-early | Replaced the bullet '- For cheapest-offer tasks, compare the matching offers from all four shops, then submit every offe | 0.527 | +0.096 | archived | m0 |  |
| n0005 | 3 | n0002 | stopped-too-early | Add a new bullet point: '- For cheapest-offer tasks, paginate through every result page in a shop. Do not conclude a sho | 0.386 | -0.045 | not archived | m0 |  |
| n0006 | 4 | n0004 | missed-feature-requirement | - For explicit feature requirements, verify the keyword or value directly in the product page title or description text. | 0.526 | -0.000 | not archived | mu02 |  |
| n0007 | 4 | n0004 | missed-feature-requirement | Add the following bullet: - Mandatory Feature Verification: Before accepting any product, explicitly confirm the require | 0.527 | +0.000 | archived | mu02 | ★ |
| n0008 | 5 | n0007 | wrong-variant-selected | Insert the following bullet point after the first rule: - For variants distinguished by sub-model identifiers, interface | 0.478 | -0.048 | not archived | mu02 |  |
| n0009 | 5 | n0007 | wrong-variant-selected | Replace the 'Mandatory Feature Verification' bullet with: "- Mandatory Variant & Feature Check: Before finalizing a sele | 0.482 | -0.044 | not archived | mu02 |  |

Iterations run under an evolved meta-skill: 1 of 5

## Meta updates

| Id | Iteration | P̂ | Target | Tag | K_m | Changed files |
|---|---|---|---|---|---|---|
| mu01 | 2 | -0.001 | pi | wasted-steps-navigating-deeply-for-visible-specs | 1 | allocator.md, analyzer.md, evolver.md, proposer.md, retriever.md |
| mu02 | 4 | 0.013 | psi | missed-feature-requirement | 2 | allocator.md, analyzer.md, evolver.md, proposer.md, retriever.md |
