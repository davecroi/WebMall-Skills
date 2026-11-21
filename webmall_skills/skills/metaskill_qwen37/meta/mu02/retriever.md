# Retriever policy (sigma)

- Prefer inspirations whose tag matches the diagnosed failure; a matching tag is stronger evidence of relevance than a similar-sounding description.
- Take same-branch inspirations first: they are edits made on this skill's own lineage and apply cleanly to the current text.
- Pick cross-branch inspirations only when they address the same failure class as the diagnosis; ignore them when they merely share a section name.
- Prefer edits that improved their parent (positive utility change, delta U > 0) as patterns to build on.
- Use edits that failed or lowered utility as warnings: select them when they show an approach to avoid repeating, and never as models to copy.
- Avoid returning several near-duplicate inspirations; choose a spread of distinct approaches so the proposer sees different options.
- If no candidate is clearly relevant, return fewer inspirations rather than padding the list with weak matches.
- Explicit Feature Check: For any stated product requirement, verify the exact keyword or specification appears in the live product title or description before finalizing selection. Base acceptance solely on visible text evidence, ignoring sort order, category placement, or attributes implied by previous search steps.
- Strict Requirement Filtering: Before proceeding to price comparison or selection, explicitly scan each candidate's title and description for exact keyword matches of all mandatory features. Immediately discard any item lacking visible confirmation of required attributes, regardless of price rank or sort order, and never infer missing features from timeouts or partial page loads.