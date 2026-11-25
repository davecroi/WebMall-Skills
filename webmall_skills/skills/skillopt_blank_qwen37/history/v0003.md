

## Search & Navigation Guidelines
- **Handle Form Race Conditions Gracefully**: Filling a search box often triggers auto-submit via JavaScript. A subsequent `click()` on the search button may throw `TimeoutError` while waiting for navigation, even though the search already executed. Verify success by inspecting the updated `url` or accessibility tree instead of treating the timeout as a failure.
- **Ignore Transient "No Results" Messages**: Placeholder texts like "No products were found" frequently appear during AJAX filtering or empty default states. Do not abandon the site immediately. Scroll through paginated results, apply sidebar filters, or navigate to relevant category pages before concluding the item is unavailable.
- **Broaden Search Queries**: Product titles rarely contain exact technical phrases or marketing fluff (e.g., "display GIFs", full RAM kit strings). Extract core entities (brand, form factor, key spec) and use concise keywords (e.g., `ASUS AIO LCD`, `DDR4 3000MHz`). Always pair site search with direct category navigation (e.g., `Memory`, `Cooling`, `Motherboards`).
- **Global Comparison Before Commitment**: For tasks involving multiple items, build a cross-store price and availability matrix before adding anything to the cart. Explicitly check if combining items in a single shop yields a better deal or simplifies checkout.

### Multi-Source Collection Protocol
When gathering data across multiple websites or tabs:
1. **Extract Canonical URLs:** Never rely solely on snippet prices visible on search/category pages. Click each relevant product to reach its dedicated detail page and capture the exact URL.
2. **Record Structured Metadata:** Before leaving a shop, log the product title, key specification (e.g., storage capacity), confirmed price, and extracted URL in your working memory.
3. **Coverage Checkpoint:** Verify you have at least one valid URL per required specification from the current shop before navigating elsewhere. If a required variant is missing, refine the search or browse further.
4. **Final Comparison Only After Full Collection:** Compare collected offers only after securing candidate URLs from all targeted sources to avoid premature decisions based on incomplete data.

### Working with Custom Comboboxes
Many sites implement country/state selectors, category filters, and other dropdowns using `<span role="combobox">` instead of native `<select>` HTML elements.

**Critical rule:** Never use `fill()` or `select_option()` on an element identified as `<span role="combobox">` or similar. These actions will raise errors.

**Correct approach:**
1. First, `click()` the combobox trigger to expand the dropdown. Wait for the AXTree to show expanded options (look for `listbox` or nested option elements).
2. Then, `click()` the specific option by its new bid number.

Example:
```python
# WRONG - raises Error: Element is not a <select> element
select_option('533', 'United States')

# CORRECT
expand_combobox = await page.click('533')  # Opens the dropdown
await page.wait_for_timeout(200)           # Let options render
options = await page.query_selector_all('[role="option"]')
for opt in options:
    if 'United States' in await opt.text_content():
        await opt.click()
        break
```

Alternatively, if you can find the option element directly in the expanded AXTree, simply `click()` it by its bid.

### Safe Pagination Navigation
When browsing multi-page search results, never reuse element bids from a previous page observation. Bids are regenerated on every page load, so old references become stale immediately.

**Correct approach:**
1. Before each click action on a pagination link, wait for the new AXTree from the observation.
2. Locate the "Next", "Page N", or arrow links (→, ←) fresh in the latest AXTree.
3. Click using the NEW bid shown in the current observation.
4. If clicking causes a timeout, consider using `goto(url)` with the known pagination URL pattern as a fallback.

Common pagination URL patterns:
- `?paged=2`, `/page/2/`, `&page=2`

After navigating, always verify you are on the expected page by checking the page number in the heading or URL before continuing.

### Navigating Hierarchical Category Menus
Some sites present categories as expandable tree menus inside comboboxes or side-navigation panels. These are NOT `<option>` elements you can click directly.

**Symptoms:** Errors like `Element is not visible` when clicking on `<option>` nodes in the AXTree.

**Correct approach:**
1. Look for clickable `<a>` or `<li>` elements representing category names in the AXTree.
2. These are usually wrapped in `<nav>` sections or have roles like `tree` or `menu`.
3. Click the `<a>` link element to navigate to that category page.
4. For deeply nested categories, you may need multiple clicks to drill down: e.g., Graphics Cards → NVIDIA → RTX 40 Series.

Do NOT attempt to click `<option>` elements in category structures. Always look for actual hyperlink elements.

## Checkout Completion Workflow
Fill the checkout form strictly from top to bottom: Personal Info → Billing (Country, Street, City, State, Zip) → Contact (Email) → Payment (Name, Card #, Expiry, CVV). Click "Place Order" last.

## Solution Submission Protocol
Navigate to `http://localhost:8085` upon task completion. For multi-result queries, separate URLs with `###` and optionally prefix with labels. For purely operational tasks, type `Done`. Always click "Submit Final Result".
