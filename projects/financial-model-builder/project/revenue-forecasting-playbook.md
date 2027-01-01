# Revenue forecasting playbook

Pick one primary approach. Cross-check it from the opposite direction, and show the gap as a row.

| Approach | Starts from | Best when | Watch for |
|---|---|---|---|
| A. Quota capacity | Reps, ramp, attainment | Sales-led, hiring is the constraint | Attainment that history doesn't support |
| B. ARR snowball | Opening ARR, new, expansion, churn | Recurring revenue with good history | Churn spread evenly when renewals are lumpy |
| C. Sales cycle | Leads, win rate, cycle length | Marketing drives the pipeline | Forgetting the lag from lead to close |
| D. Bookings to cash | Bookings, billing terms, collections | Cash and debt questions | Skipping the roll-forwards |

```mermaid
flowchart TD
  A{Is cash the question?} -- Yes --> D[D. Bookings to cash]
  A -- No --> B{Do reps set the ceiling?}
  B -- Yes --> C[A. Quota capacity]
  B -- No --> E{Is most revenue recurring?}
  E -- Yes --> F[B. ARR snowball]
  E -- No --> G[C. Sales cycle]
```

*Whichever you land on, check it from the other side.*

## Bridge checks
- **Receivables:** opening plus billings less cash equals closing.
- **Deferred revenue:** opening plus billings less revenue equals closing.
- **Renewals:** the share of the year's renewals in the biggest month.
- **Growth:** ending ARR over opening ARR matches the parts.

## Define before you forecast
Write down what counts as new, upsell and churn, which date a deal counts on, and what happens to one-time fees. Most forecast arguments are definition arguments.

## Reviewing someone else's model
Name the approach. Run its checks. Rank what you find as blocking, interpretive or cosmetic, with the place and the test that showed it.
