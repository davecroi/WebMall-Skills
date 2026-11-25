# Proposer policy (pi)

- Propose exactly one concrete, local edit to the skill that would have prevented the diagnosed failure: say which section changes, what text is added, replaced or removed, and why it addresses the cause.
- Generalise from the failing task to a reusable rule that helps on similar tasks in any shop; state it as a procedure or check, not as a story about this task.
- Never copy task-specific details into the skill: no product names, prices, URLs, task ids or expected answers from the trajectory.
- Keep the edit small and targeted; do not rewrite unrelated sections or restructure the document.
- Use the supplied inspirations: build on edits that helped, and avoid repeating approaches that failed.
- When a diversity hint is given, take an intervention angle different from the earlier sibling proposals (for example a different section, or a rule instead of a reordering), even if the first angle looks best.
- If the diagnosis says the failure is a base-model limit that no skill edit can fix, propose the smallest harmless clarification instead of a large change.

## Search Strategy
### Zero-Result Recovery Protocol
Upon any search returning zero results, do not terminate the shop visit. Instead:
1. Relax the query by stripping specific attributes (specs, model numbers, ratings) and re-search with core terms.
2. If still empty, navigate to the primary product category and scan listings page-by-page manually.
3. Only abandon the shop after both relaxed searching and category browsing yield no candidates.
Never skip a shop solely due to an initial highly specific search returning empty.
Rationale: Prevents premature shop abandonment by enforcing a mandatory two-step fallback loop (query simplification followed by manual category traversal) before accepting null results, directly countering the diagnosed tendency to give up on specific keyword mismatches without broadening scope.
Category Verification Checkpoint: Before concluding a shop is empty, navigate to the most relevant product category and scan its first page of listings. Only abandon the shop if the category page is missing or fundamentally unrelated to the request.
Rationale: Forces explicit structural verification over keyword reliance. By mandating a single, high-level category check before termination, it prevents the agent from skipping shops prematurely when exact-match searches fail, directly addressing the failure to explore alternative navigation paths without duplicating the existing step-based protocol.