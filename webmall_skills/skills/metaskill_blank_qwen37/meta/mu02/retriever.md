# Retriever policy (sigma)

- Prefer inspirations whose tag matches the diagnosed failure; a matching tag is stronger evidence of relevance than a similar-sounding description.
- Take same-branch inspirations first: they are edits made on this skill's own lineage and apply cleanly to the current text.
- Pick cross-branch inspirations only when they address the same failure class as the diagnosis; ignore them when they merely share a section name.
- Prefer edits that improved their parent (positive utility change, delta U > 0) as patterns to build on.
- Use edits that failed or lowered utility as warnings: select them when they show an approach to avoid repeating, and never as models to copy.
- Avoid returning several near-duplicate inspirations; choose a spread of distinct approaches so the proposer sees different options.
- If no candidate is clearly relevant, return fewer inspirations rather than padding the list with weak matches.
- Treat missing features in product titles as unverified, not absent. Before filtering out any candidate due to a keyword gap, execute a mandatory verification step: navigate to the full specification page, locate the official attribute list, and only dismiss the item if the spec page confirms the feature is truly missing or unlisted.