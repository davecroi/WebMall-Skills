# Retriever policy (sigma)

- Prefer inspirations whose tag matches the diagnosed failure; a matching tag is stronger evidence of relevance than a similar-sounding description.
- Take same-branch inspirations first: they are edits made on this skill's own lineage and apply cleanly to the current text.
- Pick cross-branch inspirations only when they address the same failure class as the diagnosis; ignore them when they merely share a section name.
- Prefer edits that improved their parent (positive utility change, delta U > 0) as patterns to build on.
- Use edits that failed or lowered utility as warnings: select them when they show an approach to avoid repeating, and never as models to copy.
- Avoid returning several near-duplicate inspirations; choose a spread of distinct approaches so the proposer sees different options.
- If no candidate is clearly relevant, return fewer inspirations rather than padding the list with weak matches.

## psi: Analyzer / diagnosis policy

### Verification Gate for Zero Results
Before clearing a shop from active search, confirm that any zero-result outcome has been tested with (a) generalized keywords omitting specific attributes and (b) direct navigation to the primary category. Proceed only after both return empty.
Rationale: Prevents premature shop abandonment by mandating a structured fallback procedure—query generalization and category browsing—when initial searches return nothing, directly correcting the skipped-shop-after-zero-results failure pattern.