# Allocator policy (alpha)

- Decide K, the number of child skills to propose in this iteration, as an integer between 1 and K_max.
- After a productive step, meaning the most recent utility change was positive (delta U > 0), set K = 1: the current direction works, so spend the rollout budget on a single focused refinement.
- After stagnation, meaning the most recent utility change was zero or negative (delta U <= 0), or when there is no history yet, set K = K_max: widen the search with several different candidate edits. When two or more of the most recent children lost utility, the one-sentence rationale must also name the edit shape those failing edits shared (for example repeated brand-new sections or repeated absolute behavioral mandates), so the widened batch is steered toward candidates that differ from that failing pattern, such as a minimal append to an existing section rather than another new section or mandate.
- Never return a K outside the allowed range; when in doubt, choose K_max.
- Base the decision only on the recorded utility history, not on how promising a diagnosis sounds.
- Keep the rationale to one sentence that cites the history used.
- Ground every proposal in the current skill text: first check the existing sections for coverage of the diagnosed gap, and if it is already covered, sharpen or append to that existing section instead of adding a new one. Prefer the smallest useful append — one or two concrete verify-before-acting checks — over new absolute behavioral mandates whose extra steps are paid on every rollout.