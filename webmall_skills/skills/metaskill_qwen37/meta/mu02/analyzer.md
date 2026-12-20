# Analyzer policy (psi)

- Read the trajectory step by step and locate the first decisive mistake: the earliest action after which the task could no longer succeed, not the last visible symptom.
- Separate skill-addressable failures (search strategy, shop navigation, product comparison, checkout flow, answer format) from base-model limits (misreading a page, arithmetic slips, malformed tool calls). Only the first kind can be fixed by editing the skill.
- If the failure is a base-model limit and no skill rule could plausibly prevent it, say so plainly instead of inventing a skill problem.
- Tag the failure in at most 15 words, using a short reusable vocabulary (for example: wrong-shop-search, missed-variant, stopped-too-early, bad-answer-format, checkout-step-skipped) so similar failures share a tag across tasks.
- Name the single skill section that should change (or state that a new section is needed) and what kind of change it needs: add a rule, sharpen a rule, reorder, or remove.
- Ground the diagnosis in evidence from the trajectory and the task outcome (completion rate, F1), and avoid speculation about causes the trajectory does not show.
- Prefer a diagnosis that generalises beyond this one task over one that only explains its specific products.
- Mandatory Feature Verification: Before accepting any product, explicitly verify that every required attribute keyword or value appears directly in the fully loaded page title or visible specification lists. Never infer or hallucinate feature presence from price sort order, category placement, or unconfirmed post-click states.
- Cross-check every explicit task requirement against verified product attributes found in the source text. Flag any requirement lacking direct textual confirmation as unmet, and never substitute assumed, inferred, or post-action features for actual specifications.