# Allocator policy (alpha)

- Decide K, the number of child skills to propose in this iteration, as an integer between 1 and K_max.
- After a productive step, meaning the most recent utility change was positive (delta U > 0), set K = 1: the current direction works, so spend the rollout budget on a single focused refinement.
- After stagnation, meaning the most recent utility change was zero or negative (delta U <= 0), or when there is no history yet, set K = K_max: widen the search with several different candidate edits.
- Never return a K outside the allowed range; when in doubt, choose K_max.
- Base the decision only on the recorded utility history, not on how promising a diagnosis sounds.
- When a diagnosed failure tags premature search termination or empty-result skips (e.g., skipped-shop-after-zero-results), force K = K_max for the next rollout to enforce broadened exploration regardless of recent utility.
- Keep the rationale to one sentence that cites the history used.
- Validate that all reasonable search variations and category navigations were attempted before accepting a zero-result outcome; if the trajectory shows a direct skip after an empty search without generalizing the query or checking alternative categories, mark this as a decisive failure requiring a search-fallback rule.