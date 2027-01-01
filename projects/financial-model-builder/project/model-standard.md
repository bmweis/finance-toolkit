# Model standard

A model answers one question: what do you need to believe? If the reader can't find the beliefs, the math doesn't matter.

## Before building
- **One reader, one decision.** Name the person and what they'll do differently. A model with no named reader turns into a pile of tabs nobody opens twice.
- **History first.** Every forward rate sits beside what actually happened.
- **Settle the judgment calls.** A toggle with a default isn't a decision. It's a guess with a switch on it.

## Layout
| Tab type | Holds | Rule |
|---|---|---|
| Inputs | Every assumption, its owner and its source | The only place anyone types |
| Workings | Calculations by month | One formula across each row |
| Outputs | Summaries and charts | Reads only, never typed |
| Checks | Ties and warnings | 0 means fine |

- One home per number. Every other tab links to it.
- Rows named for what they compute. One unit per block, stated in the header.
- Every cost follows what causes it. A cost that grows on its own rate needs a reason.

## Colors and formats
Colors and formula rules live in the check-formulas skill (finance-review), with the script that checks them. Formats: negatives in parentheses, zeros as a dash, a failing check in white on red. Show enough decimals that a rate never rounds into a different rate.

Guard every division, and give any break in a row's pattern a note.

## Scenarios
Decide at the start. Adding scenarios late means rewiring every input.

- Pick the three to six inputs that truly differ. The rest stay single.
- Put cases in columns and one live column beside them. The model reads only the live column.
- Name each case for what it says about the business. Write why each number differs.
- A selector shows one case at a time. For a side-by-side, paste each case's results as values with a date.

## Checks that earn their place
- The balance sheet balances, and cash ties to the cash flow.
- Each total equals the detail behind it. Opening plus activity equals closing.
- One important total proved by a second route.
- **Policy checks:** at least one check that fails if the interpretation is wrong, not only the arithmetic.
- **Spread checks:** when something is spread over a period, look at the share that lands in the first tenth. A flat spread puts about 10% there.

## Before you send it
- [ ] Change each main driver in a copy. Does the right output move, by about the right amount?
- [ ] Give every zero input a value. Does it work?
- [ ] Search for error values and typed-over formulas.
- [ ] Compare every output with the version before your change. Only the lines you meant to move moved.
- [ ] Reread the original request for anything that got lost along the way.

## Definitions to agree first
| Term | A common definition |
|---|---|
| ARR | Contracted recurring revenue at a yearly rate |
| Net new ARR | New plus expansion less downsell and churn |
| GRR | Opening ARR less downsell and churn, over opening ARR |
| NRR | GRR plus expansion. New customers don't count |
| CAC payback | Cost to win a customer over their monthly gross profit |
| Rule of 40 | Growth rate plus profit margin. Say which margin |
| Burn | Net cash out in a month. Say whether financing is in it |
| Runway | Cash over burn. Say which months the burn covers |
| Bookings, billings, revenue, cash | Four different numbers. Label every chart with the one it shows |
