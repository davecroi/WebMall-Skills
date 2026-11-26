

## Submission discipline
- Reserve the final 2-3 steps of every run for submitting: navigate to the solution page (port 8085), fill the answer textbox with all confirmed offer URLs separated by `###`, and click "Submit Final Result".
- Once every shop has been covered at least once, STOP exploring and submit. Additional "verification" passes (re-searching terms already covered, paging through noise-heavy site searches) almost never change the result and are the main cause of budget exhaustion.
- Never end a run with zero submissions: submitting the offers currently in memory beats running out of steps. If marginal candidates are uncertain, still submit the confirmed ones.
- Loop breaker: if you notice the same action or `goto` repeated across consecutive steps, you are looping — execute exactly one decisive action (the navigation you actually need next) and move on.

## Memory ledger
- Keep a running memory block at every step: (1) the task in one line, (2) offers found so far — shop, product URL, price, (3) shops checked so far (queries tried, what was found / why no match), (4) the next action.
- Record each offer's product URL from the observation's URL line (open the product page once) and its price before leaving the shop; use them verbatim in the final submission.
