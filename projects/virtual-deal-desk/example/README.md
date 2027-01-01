# Example: one deal, start to finish

Try the skills here before you use them on a real deal. **Everything is made up:** Example Software, Inc. sells a platform to Sample Valley Water District, a public agency.

| File | What it is |
|---|---|
| `customer-redline.docx` | What the customer sent back, with tracked changes and one comment |
| `signed-agreement.docx` | What both sides signed: 3 years, $135,344 |
| `findings-sheet.xlsx` | Three weekly checks of the deal: 8 problems, all fixed, then 1 that came back |
| `inputs/` | What the skills read: our draft, the CRM on three dates, billing, pricing requests and a list of 16 made-up contracts |

## Try it

1. Set up the project with the starter docs in `project/docs/`. Leave the example numbers in for now.
2. Attach the file in the table below and ask.
3. Compare the answer with the one here. Wording will differ. The numbers and colors shouldn't.

| Skill | Attach | Ask | You should get |
|---|---|---|---|
| paperwork-builder | `pricing-new-deal.json` | "Price these two options" | Option 1: $135,344, pre-approved. Option 2: $128,000, needs the CFO or CRO for the flat price, and the CFO for Net 60 |
| deal-desk-price-proration | Nothing | "Prorate $6,000 a year from 11/1/2026. The current year is 7/1/2026 to 6/30/2027" | $3,978.08, for 242 of 365 days |
| contract-review | `agreement-we-sent.docx` | "Is this safe to send?" | Not yet. The billing contact is blank |
| redline-review | `customer-redline.docx` and `agreement-we-sent.docx` | "Review this redline" | 1 green, 3 yellow, 2 red, and a changed price. Details below |
| closed-won-check | `crm-run-1.json` and `signed-agreement.docx` | "Check this deal" | 8 findings |
| closed-won-audit | `crm-run-3.json`, `billing.json` and `signed-agreement.docx` | "Audit this deal. Stop at the preview" | 1 fix to approve, and a billing error to flag |
| develop-standards | `ledger.csv` | "What do we usually agree to?" | Payment days given 7 of 7 times. The liability cap held 4 of 5 |
| housekeeping | Nothing | "What's stale in this project?" | Every [BRACKET] you haven't filled in |

## The redline, change by change

| Clause | They want | Color | Who decides | Why |
|---|---|---|---|---|
| 3.2 Payment | 60 days, not 30 | YELLOW | CFO | Rule A5 |
| 5.2 Breach notice | 24 hours, not 72 | YELLOW | Security | The rep can agree to 48. This is shorter |
| 6.1 Liability | "or to a breach of Section 5" added to the exceptions | RED | Project owner | Never-agree item 1. It also cancels the $500,000 limit in 6.2 |
| 7.2 Exit | Leave any time on 60 days' notice | RED | Project owner | Never-agree item 2. Counter with one exit at the end of Year 1 |
| 8.1 Logo | Ask first | GREEN | The rep | The playbook allows it |
| 7.1 Cure period | 10 days, not 30. **Not tracked** | YELLOW | CFO | The playbook gives 30 |
| Exhibit A | Year 3 is $44,494, not $44,944. **Not tracked** | Must fix | The rep asks | The rows no longer add up to the total |

**The last two are the point of this example.** The customer changed them without tracking. Someone who reads only the tracked changes signs a contract that's $450 short.

What was signed: 40 days to pay (CFO), 48 hours (the rep), and ask first for the logo. The rest stayed as we wrote it.

## The weekly check

- **July 14:** 8 findings. The CRM had an optional fourth year, auto-renew set to Yes, the total typed into Amount, and five smaller errors.
- **July 21:** all 8 fixed. The deal gets a fingerprint.
- **July 28:** Year 2 is $42,000 instead of $42,400. The deal is marked Regressed.

## The monthly audit

`billing.json` shows why the price changed. Billing has $42,000 for Year 2, so someone matched the CRM to billing. The signed contract says $42,400.

| | Field | Before | After | Proof | Impact |
|---|---|---|---|---|---|
| A. The contract proves it | Year 2 price | $42,000 | $42,400 | Exhibit A, Platform Yr. 2 | Total goes back to $135,344. ARR this year doesn't change |
| Flag for billing | Year 2 invoice | $42,000 | $42,400 | Same | Fix it before it goes out on 7/1/2027 |

Nothing is written until the project owner approves the row. The month stays unreleased until then.

## Change the example

Edit `tools/make_example.py`, then run it. Don't edit the files by hand, or the answers here stop matching.
