# C4 skill lineage (MetaSkill-Evolve on WebMall)

U = utility on the val split; ΔU = U minus the parent's U. ★ = best archived node (its skill is `SKILL.md`).

| Node | Iteration | Parent | Tag | Change | U val | ΔU | Status | Meta | Best |
|---|---|---|---|---|---|---|---|---|---|
| n0000 | 0 | — | — | — | 0.717 | — | root | m0 |  |
| n0001 | 1 | n0000 | stopped-too-early-incomplete-search | Add one bullet after the 'By about action 30, stop searching' bullet: "Treat every task as a pipeline: search → read the | 0.669 | -0.048 | not archived | m0 |  |
| n0002 | 1 | n0000 | stopped-too-early-incomplete-search | Add a new bullet at the end of section 6: "After pressing Enter, your next action must be working with the results page. | 0.627 | -0.091 | not archived | m0 |  |
| n0003 | 2 | n0000 | missed-cheaper-offers-in-other-shop | Replace the bullet 'For cheapest-offer tasks, compare the matching offers from all four shops, then submit every offer a | 0.672 | -0.045 | not archived | mu01 |  |
| n0004 | 2 | n0000 | missed-cheaper-offers-in-other-shop | Add two bullets at the end of section 6: (1) 'A cheapest-offer comparison is valid only after every shop has been search | 0.671 | -0.047 | not archived | mu01 |  |
| n0005 | 3 | n0000 | final-submit-skipped: goto failed, answer never entered | Insert as the first bullet of section 3: 'Verify the navigation to the solution page before submitting. After any goto,  | 0.670 | -0.048 | not archived | m0 |  |
| n0006 | 3 | n0000 | final-submit-skipped: goto failed, answer never entered | Add a new bullet directly after the 'By about action 30, stop searching...' bullet: "Reserve the last three actions for  | 0.720 | +0.003 | archived | m0 | ★ |
| n0007 | 4 | n0006 | incomplete shop sweep, missed cheaper RGB motherboard | Add a new bullet after the 'For cheapest-offer tasks' bullet: 'Before finalizing a cheapest-offer answer, complete a ful | 0.672 | -0.048 | not archived | mu02 |  |
| n0008 | 5 | n0006 | incomplete-search-coverage | Add one bullet at the end of the section: 'A result list that spans multiple pages and is sorted by Relevance is not a c | 0.719 | -0.002 | not archived | m0 |  |
| n0009 | 5 | n0006 | incomplete-search-coverage | After the 'For cheapest-offer tasks' bullet, add: 'Stopping check for cheapest-offer tasks: you may only conclude that a | 0.624 | -0.097 | not archived | m0 |  |

Iterations run under an evolved meta-skill: 0 of 5

## Meta updates

| Id | Iteration | P̂ | Target | Tag | K_m | Changed files |
|---|---|---|---|---|---|---|
| mu01 | 2 | -0.058 | pi | near-duplicate-sibling-proposals | 2 | allocator.md, analyzer.md, evolver.md, proposer.md, retriever.md |
| mu02 | 4 | -0.031 | pi | unbounded-mandate-edits-conflict-with-action-budget | 1 | allocator.md, evolver.md, proposer.md |
