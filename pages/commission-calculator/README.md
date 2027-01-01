# Commission calculator and dashboard

A workbook that works out commissions and bonuses to the cent, and a page that shows each person how they got there. Every name, plan and number is made up.

## What's here

| File | What it does |
|---|---|
| `commission-calculator.xlsx` | Rates, deals, meetings, splits and the math |
| `commissions-and-bonuses.html` | Statements, approvals, a what-if simulator, payroll and accrual files |
| `commission-run.skill` | The monthly steps, for Claude. `commission-run/SKILL.md` is the same thing, readable |

## Use it with your plans

```mermaid
flowchart LR
  A[Set rates and people] --> B[Paste deals and meetings]
  B --> C{Checks read 0?}
  C -- No --> B
  C -- Yes --> D[Save as .xlsx]
  D --> E[Press Load your workbook]
```

*The workbook does the math. The page explains it.*

1. Read the How to use tab.
2. Replace the blue cells on Rates, People, Deals and Meetings.
3. Fix anything on Checks that isn't 0.
4. Save it, open the page and load it.

## What you can change

- **By typing:** rates, targets, steps, bonuses, currencies, names, managers, company name.
- **Two timing rules, in row 3 of Rates:**
  - **Days allowed before start.** A deal counts when it closes. If the contract starts later than this many days out, it counts that many days before the start. The sample uses 30.
  - **Multi-year incentive starts after year.** At 1, a three-year deal pays on years two and three.
- **Optional bonuses:** the sample pays one target bonus a year. There's room for two more, a quarterly bonus with a stretch, and an SDR quarterly bonus. Leave them blank to skip them.
- **With Claude's help:** a new kind of plan. The Calc tab and the page both need the rule, and they have to tie. Ask for both, and ask for proof.

## The plan in the sample

Most of it follows common practice in the sales comp studies from ICONIQ Growth and Bridge Group: 10% for account executives, a higher rate past target, a small extra for longer contracts, retention pay for customer success, and meeting pay for SDRs. The yearly target bonus is a choice, not a norm. Treat all of it as a place to start.

## Limits

- 20 people, 399 deals and 1,499 meetings in a year.
- The page saves nothing. Approvals disappear when the tab closes. For real sign-offs, ask Claude to rebuild it as an artifact with logins and a database.

## Before you pay anyone from it

Commission law varies by country and state. Have counsel read your plans, check the first month against your old method, and agree the accounting with your auditors.
