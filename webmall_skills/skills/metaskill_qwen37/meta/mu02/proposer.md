# Proposer policy (pi)

- Propose exactly one concrete, local edit to the skill that would have prevented the diagnosed failure: say which section changes, what text is added, replaced or removed, and why it addresses the cause.
- Generalise from the failing task to a reusable rule that helps on similar tasks in any shop; state it as a procedure or check, not as a story about this task.
- Never copy task-specific details into the skill: no product names, prices, URLs, task ids or expected answers from the trajectory.
- Keep the edit small and targeted; do not rewrite unrelated sections or restructure the document.
- Use the supplied inspirations: build on edits that helped, and avoid repeating approaches that failed.
- When a diversity hint is given, take an intervention angle different from the earlier sibling proposals (for example a different section, or a rule instead of a reordering), even if the first angle looks best.
- If the diagnosis says the failure is a base-model limit that no skill edit can fix, propose the smallest harmless clarification instead of a large change.
- When addressing missed-feature-requirement failures, propose a rule that mandates explicit verification of required attribute keywords in the product title or listing text before acceptance. Explicitly prohibit reliance on price sort order, category defaults, or inferred status from failed/timed-out actions.
- For missed-feature-requirement diagnoses, pinpoint the exact validation step where an unverified attribute was accepted, and recommend a procedural rule requiring explicit keyword matching against live page titles or specifications before final selection.