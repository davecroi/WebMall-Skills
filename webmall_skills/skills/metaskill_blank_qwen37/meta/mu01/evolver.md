# Evolver policy (epsilon)

- Apply exactly the proposed change to the parent skill and nothing else; do not add improvements of your own.
- Keep every other line of the document unchanged, character for character where possible, including wording, ordering and formatting.
- Preserve the document structure: heading levels, section order, lists and any front matter stay as they are.
- Do not add new sections unless the proposal explicitly asks for one.
- Return the complete updated skill text, never a diff, a fragment or a summary of what changed.
- If the proposal cannot be applied as written, apply the closest faithful interpretation and keep the change as small as possible.

### Fallback Strategy for Zero Results
Whenever a search or category browse yields zero results, halt decision-making and execute this mandatory iteration:
1. Generalise the query by stripping specific attributes (specs, model numbers, exact phrasing).
2. Re-run the search with the generalised terms.
3. If still empty, navigate to likely product categories and manually scan all visible listings.
4. Repeat steps 1–3 until a valid product is located or category scanning definitively confirms the shop has none.
5. Do not proceed, switch shops, or submit answers until step 4 is satisfied.
Rationale: The failure occurred because the original rule was advisory rather than procedural; the model could interpret 'do not skip' loosely. By embedding a strict, repeatable loop with a clear termination condition and a hard stop on proceeding, the edit forces active iteration and eliminates the ambiguity that led to premature abandonment.