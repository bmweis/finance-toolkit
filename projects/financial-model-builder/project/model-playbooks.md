# Model playbooks

Five models finance teams build most. Each one lists the shape, the order, and where it usually goes wrong.

## Operating forecast

**Use it for** the budget, hiring plan and board plan. Start from the model you have. If there isn't one, start from its drivers.

```mermaid
flowchart LR
  A[Leads and win rate] --> B[ARR]
  B --> C[Revenue]
  D[Headcount] --> E[Costs]
  C --> F[Operating EBITDA]
  E --> F
  F --> G[Billings and cash]
```

*Revenue and people are separate engines. They meet at EBITDA and prove out in cash.*

- Build ARR first, then people, then cash.
- Check new ARR against what your ramped reps can carry.
- **Where it goes wrong:** constant growth. A flat growth rate turns into a fantasy by year four.

## 13-week cash forecast

**Use it for** covenants, payroll timing and tight months. It's weekly and counts actual receipts and payments, so the operating model can't do this job.

1. Pull a year of paid invoices. Work out how many days each customer really takes.
2. Clean the list: duplicates, credit memos, blank terms.
3. Model your largest customers one by one. Use one weekly number for the rest.
4. Lay out payroll, vendors, taxes and one-time items on the day cash moves.
5. Show two lines: cash if customers pay on terms, and cash if they pay the way they always have.
6. Each week, replace the forecast with actuals and explain the miss.

**Where it goes wrong:** trusting the terms. The gap between the two lines is the reason to build it.

## Sales capacity

**Use it for** hiring reps and testing a bookings target.

- Reps, less those still ramping, times quota, times realistic attainment.
- Hire a full ramp ahead of the need.
- Count managers, sales engineers and SDRs by ratio to reps.
- **Where it goes wrong:** planning at 100% attainment. Use your own history, and leave room for reps who leave.

## Acquisition

**Use it for** whether to buy, and at what price.

- Tabs in order: target on its own, synergies, sources and uses, combined statements, sensitivities.
- Give synergies their own schedule, by type, with a start date and a cost to get there.
- Sources must equal uses, with a check.
- Show price against the two assumptions that matter most, as a grid.
- **Where it goes wrong:** one line called "synergies."

## Debt or a buyout

**Use it for** loan sizing, covenant room and returns.

- One block per loan, in order of who gets paid first: opening, required payment, extra payment, closing, interest.
- Build each covenant from the credit agreement's own words, never from a generic formula.
- Show the cushion by month as well as at the test date.
- Returns by exit year and exit multiple, as a grid.
- **Where it goes wrong:** testing covenants on your EBITDA when the lender uses theirs.
