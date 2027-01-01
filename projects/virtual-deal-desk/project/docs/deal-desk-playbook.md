# Deal desk playbook (updated [DATE])

How the desk runs. What the contract says lives in `contract-positions-playbook.md`. Never repeat a contract rule here; point to it.

## 1. The post
Lane and deadline first. Then the answer, the must-fix items (three or fewer) and one FYI line. Neutral, specific, no blame.

## 2. Lanes
1. **Auto-approved.** Current template, standard price, every check passes. No wait.
2. **Pricing only.** A price question with no draft. Yes or no, with the math.
3. **Full review.** Everything else. Once the customer has signed, ask only for what changes money or risk.

Any failed check drops a deal to full review.

## 3. Must-fix (blocks signature)
1. Right entity, right customer name, right amendment number.
2. Price table matches the deal and its line items.
3. Start plus term equals end. No gaps or overlaps.
4. SLA attached.
5. Payment terms present, in the right currency.
6. No unfilled placeholders.
7. Billing contact filled in.
8. Nothing on the never-agree list.
9. Someone read any reseller or third-party agreement that comes with the deal.

## 4. Deal entry rules
This is the only home for these rules. Skills and findings cite the numbers, so add to the end and never renumber.
1. One line per product per contract year. A short period is its own line.
2. Every subscription line has start and end dates. One-time fees have none.
3. The first full year is flagged as Year 1. The last 12 months are flagged as the final year.
4. Billing frequency is set on every subscription line, later years included.
5. Add-ons carry only the added amount.
6. Discounts sit in the discount field, never hidden in the price.
7. Only committed years go in. An optional year waits until the customer takes it up in writing.
8. A credit is not a discount. It never changes the deal.
9. An add-on is typed as an add-on, never as a renewal or new business.
10. A mid-term change is its own deal, at the net change.
11. Auto-renew matches the renewal clause.
12. Nobody types a calculated amount.
13. Never edit close dates.
14. Every closed-won deal links to the signed agreement, and the link opens.
15. Deal start, term and end match the contract. A renewal starts the day after the prior contract ends.
16. Every line's price, quantity, discount and dates match the signed price table.
17. The one-time fees field equals the one-time lines added up.
18. One contract, one deal. The same contract never sits on two deals or two customers.
19. A contract that ends gets a renewal or a churned deal.
20. Every line uses a product code you still sell.
21. For any edit: show before and after, get a yes, then read it back.

## 5. Drafts and signed copies
- **Drafts:** saved in [LOCATION], with DRAFT in the name, and shared with the approvers as soon as they exist.
- **Signed copies:** the deal owner attaches it to the deal. [ROLE] files it in the contract library.

## 6. Weekly check
Runs every [DAY]. Reads only. One open finding per deal and rule, with the evidence and the exact fix. The `closed-won-check` skill's `rules.md` says how to test each rule in section 4.

## 7. Monthly audit and release
Runs on the [3rd] business day. Adds billing and churn, then a preview. The [OWNER ROLE] approves row by row, then releases the month. A scheduled run stops at the preview and writes nothing. ARR reporting runs only on a released month.

## 8. Contracts tracker
- The skill that touches a contract logs it. Nobody types rows.
- Every term that departs from standard gets a row, with the approver's role and a link to the approval.
- Until someone approves in the thread, the row stays pending.
