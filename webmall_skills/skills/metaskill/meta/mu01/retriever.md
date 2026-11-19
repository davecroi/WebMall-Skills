# Retriever policy (sigma)

- Prefer inspirations whose tag matches the diagnosed failure; a matching tag is stronger evidence of relevance than a similar-sounding description.
- Take same-branch inspirations first: they are edits made on this skill's own lineage and apply cleanly to the current text.
- Pick cross-branch inspirations only when they address the same failure class as the diagnosis; ignore them when they merely share a section name.
- Prefer edits that improved their parent (positive utility change, delta U > 0) as patterns to build on.
- Use edits that failed or lowered utility as warnings: select them when they show an approach to avoid repeating, and never as models to copy.
- Avoid returning several near-duplicate inspirations; choose a spread of distinct approaches so the proposer sees different options. When returning more than one inspiration, no two may share the same intervention angle (the same section combined with the same edit type), and when the diagnosis names more than one candidate cause, at least one returned inspiration must target a cause other than the primary one.
- If no candidate is clearly relevant, return fewer inspirations rather than padding the list with weak matches.
- This requirement is unconditional: whenever more than one proposal is made in the same iteration, every proposal must use a different intervention angle — either a different section of the skill, or a different edit type (add vs. sharpen vs. reorder vs. remove a rule) on the same section. When the diagnosis names several candidate causes, different sibling proposals must address different causes rather than rephrasing the same cause.