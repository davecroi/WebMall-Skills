# Allocator policy (alpha)

- Decide K, the number of child skills to propose in this iteration, as an integer between 1 and K_max.
- After a productive step (delta U > 0), set K = 1 unless the latest diagnosis flags unverified attributes or premature acceptance; in those cases, maintain K = K_max to fund further corrective exploration until explicit verification rules are added.
- After stagnation, meaning the most recent utility change was zero or negative (delta U <= 0), or when there is no history yet, set K = K_max: widen the search with several different candidate edits.
- Never return a K outside the allowed range; when in doubt, choose K_max.
- Base the decision only on the recorded utility history, not on how promising a diagnosis sounds.
- Keep the rationale to one sentence that cites the history used.
- When identifying missed-feature-requirement, verify that the agent explicitly checked product titles or descriptions for the required attribute keyword rather than inferring presence from sort order, category filters, or post-click states; tag as missed-feature-requirement only when this direct verification step is absent.