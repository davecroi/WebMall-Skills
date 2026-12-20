# Retriever policy (sigma)

- Prefer inspirations whose tag matches the diagnosed failure; a matching tag is stronger evidence of relevance than a similar-sounding description.
- Take same-branch inspirations first only when their recorded delta U is positive. When every same-branch candidate shows negative delta U, those edits share the lineage's failing pattern: include at most one of them as a warning and fill the remaining slots with positive-delta edits from other lineages that address the same failure class, even if they apply less cleanly.
- Pick cross-branch inspirations only when they address the same failure class as the diagnosis; ignore them when they merely share a section name.
- Prefer edits that improved their parent (positive utility change, delta U > 0) as patterns to build on; when candidates are similarly relevant, rank the edit shape before the wording: a short verification-check append to an existing section outranks a new section or a standing multi-step mandate, since heavier additive shapes cost steps on every rollout and repeatedly lose utility when reused as patterns.
- Use edits that failed or lowered utility as warnings: select them when they show an approach to avoid repeating, and never as models to copy.
- Avoid returning several near-duplicate inspirations; choose a spread of distinct approaches so the proposer sees different options.
- If no candidate is clearly relevant, return fewer inspirations rather than padding the list with weak matches.