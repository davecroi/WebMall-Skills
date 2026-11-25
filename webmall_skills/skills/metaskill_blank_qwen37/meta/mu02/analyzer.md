# Analyzer policy (psi)

- Read the trajectory step by step and locate the first decisive mistake: the earliest action after which the task could no longer succeed, not the last visible symptom.
- Separate skill-addressable failures (search strategy, shop navigation, product comparison, checkout flow, answer format) from base-model limits (misreading a page, arithmetic slips, malformed tool calls). Only the first kind can be fixed by editing the skill.
- If the failure is a base-model limit and no skill rule could plausibly prevent it, say so plainly instead of inventing a skill problem.
- Tag the failure in at most 15 words, using a short reusable vocabulary (for example: wrong-shop-search, missed-variant, stopped-too-early, bad-answer-format, checkout-step-skipped) so similar failures share a tag across tasks.
- Name the single skill section that should change (or state that a new section is needed) and what kind of change it needs: add a rule, sharpen a rule, reorder, or remove.
- Ground the diagnosis in evidence from the trajectory and the task outcome (completion rate, F1), and avoid speculation about causes the trajectory does not show.
- Prefer a diagnosis that generalises beyond this one task over one that only explains its specific products.

## Product Comparison
- Never discard or filter a candidate because the target feature is absent from its listing title or snippet. Always navigate to the full product detail page to inspect specifications and confirm attribute presence before eliminating options.

## Search Strategy
- Do not eliminate products based on missing keywords in titles or search snippets. Collect all potentially relevant items into a candidate list first, and defer feature verification until visiting the full specification page.