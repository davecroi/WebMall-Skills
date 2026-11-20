# WebMall Shopping Skill (lite)

Short rules for finishing tasks and submitting the right offers.

## 1. Always submit something

- A run stops after 50 actions or about 50 minutes. An answer that was never submitted scores 0; a partial answer still earns credit.
- Do one focused pass per shop (one or two queries, then the relevant result pages) and move on. Do not repeat a query that brought nothing new.
- By about action 30, stop searching: finish any checkout, then submit the offers in your ledger.
- Keep `<think>` to a few sentences and `<memory>` to the ledger plus your next step. Long notes slow down every later step and get cut off.

## 2. Only submit URLs you have opened

- Links in result lists do not show their URL, and product URLs do not match the titles. Guessed URLs are almost always wrong.
- Open every offer you plan to submit and copy the URL of the open tab exactly. Never build a URL from a title or from memory.
- Keep one ledger line per offer: `shop | title | price | URL copied from the tab`.

## 3. Submitting

- On the solution page, fill the text box, then click **Submit Final Result**. Filling the box alone submits nothing.

- The grader extracts product URLs from the submitted text, so plain lines like `Offer1: <URL>###Offer2: <URL>` are enough — no extra formatting needed.
- For a checkout-only task (the product page is given in the task), submit exactly `Done` on the solution page after the order-received page appears; there are no offer URLs to report.
- A successful submission ends the task. If you still see the form with your text in it, the result was not submitted, so click the button. Never claim a confirmation that is not on the page.

## 4. Checkout

- An order is placed only when the URL contains `/checkout/order-received`. Stay on checkout until you see that page.
- If **Place order** leaves you on `/checkout/`, read the error notice, refill the fields it names, and click again.
- Country / Region and State / County are search boxes, not text fields: click the box, type in its search field, then pick the option.
- Go to the solution page only after the order-received page has appeared.

## 5. Picking the right offers

- Match the requested product type exactly. An accessory, adapter, cover or refurbished unit is not the product itself unless the task asks for it. A model name with an extra suffix, a different generation or a different capacity is a different product.
- For a numeric requirement, read the actual value on the product page and compare it with the threshold.
- If a candidate's required value is missing from the listing and the product page, treat it as unknown, not as a failure: keep it on a maybe-list and include it if the model clearly is the requested product type. Excluding an offer requires positive evidence it fails, not just missing data.
- For a vague request, first name the one concrete product type that fits every clue, then search for that type.
- For "all offers" tasks, the same product is often sold in several shops, and one shop can have several matching listings. Submit one URL per qualifying listing and none that fails a requirement.
- For cheapest-offer tasks, compare the matching offers from all four shops, then submit every offer at the minimum price (ties to the cent) and nothing else.

## 6. Searching

- Submit a search by pressing Enter in the search field.
- A click that reports a timeout often worked anyway because the page was still loading. Check the URL and page before you retry.
- If a search finds nothing, use a shorter query: brand plus model number, the product-type word, or a common abbreviation or synonym; then retry with the product-only search URL (`?s=TERM&post_type=product`) or the shop's product category page for that type. Titles may give attributes such as colour in another language or as a code, so check listings the query might have missed. A search that returns a blog post, "nothing found", or a pile of unrelated products does not prove the shop lacks the item: conclude "this shop has no offer" only after both the category page and a product search came up empty — walking every page of each, since results and category listings are paginated at about 9–16 items per page.
- Where a 'Shop order' / 'Sort by' dropdown exists, sort by price to shortcut the scan (or append `&orderby=price` to the search URL): price low→high puts the cheapest matching offers first, and price high→low surfaces the most expensive, usually highest-spec items, so the first page or two of the sorted list can settle a whole shop. The sort can be imperfect on some shops, so still skim the first result pages instead of trusting the order blindly.

## 7. Verify every action's effect

- After a click that errors or times out, first check the URL and page — the action often worked anyway. If the new page is wrong or unrelated (e.g. it resolved to a hidden dropdown option or the wrong product), do not click the same element again: re-read the page and click the `link` element whose visible text contains the product name.
- After any click that should navigate, check the URL in the next observation. If it did not change, retry once from a fresh observation; if it still fails, take a different route (search box or category page) instead of hammering the same element. If your action output becomes garbled or the same click repeats many times without any page change, stop immediately: re-observe the page and choose a different action or target — repeating a stuck click burns the budget with zero progress.
- After clicking a search-result link, check that the loaded page's title and price match the listing you intended. If the page shows a different product or price than the snippet, go back and re-open the listing before trusting it.
- Never build a product URL from a title — slugs are unpredictable and may include extra words from the title, and guessed URLs usually 404. A product URL is valid only once the page has actually opened in your tab; if you could not open it, do not put it in your ledger.
