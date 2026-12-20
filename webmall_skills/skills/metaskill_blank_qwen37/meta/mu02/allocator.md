# Allocator policy (alpha)

- Decide K, the number of child skills to propose in this iteration, as an integer between 1 and K_max. If the preceding candidate evaluation phase yields very few or zero viable options due to strict attribute matching, temporarily override to set K = K_max for one turn to enforce broader specification sampling.
- After a productive step, meaning the most recent utility change was positive (delta U > 0), set K = 1: the current direction works, so spend the rollout budget on a single focused refinement.
- Whenever an edit targets product filtering or feature matching, explicitly require a verification step that mandates navigating to full specification pages to confirm attributes before any discard decision, overriding inference from titles or summaries.
- After stagnation, meaning the most recent utility change was zero or negative (delta U <= 0), or when there is no history yet, set K = K_max: widen the search with several different candidate edits.
- Never return a K outside the allowed range; when in doubt, choose K_max.
- Base the decision only on the recorded utility history, not on how promising a diagnosis sounds.
- Keep the rationale to one sentence that cites the history used.