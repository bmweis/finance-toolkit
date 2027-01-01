---
name: closed-won-audit
description: "Monthly closed-won audit: runs the weekly check for the whole month, adds billing and churn, builds a preview, writes only what the owner approves, logs it and releases the month for ARR reporting. Finance only."
---

# Closed-won audit

## Hard rules
- Read `deal-desk-playbook.md` section 4 (deal entry rules) and section 7 (audit and release) before you propose or write anything.
- No approval for the row in this session, no write.
- Rank evidence the way the project instructions do ("Final source of truth"). If billing disagrees with the contract, flag billing.
- Fix the source, not the spreadsheet.

## Steps
1. **Check.** Run `closed-won-check` for the month, no lag. Re-verify weekly findings; don't trust them.
2. **Billing.** Compare start, end, term and price with `~~billing system`.
3. **Read the contract** for every mismatch. Quote the clause.
4. **Churn.** List every contract that ended with no renewal and no churned deal. Say what each one is, and who to ask.
5. **Tracker.** Compare each `~~contracts tracker` row with the signed copy.
6. **Preview.** One row per change: deal, field, before, after, clause, why, impact. Three sections:
   - A. The contract proves it.
   - B. Needs a decision: typed amounts, new or deleted deals, price decreases, anything that moves commissions, anything the contract doesn't prove.
   - C. Not changed, for information.
7. **Stop** and wait for approval.
8. **Write** approved rows only, in the order `audit-lessons-learned.md` gives under "Editing."
9. **Log.** Update `audit-change-log.md` and the findings sheet. Re-fingerprint what now passes.
10. **Release.** Only on the owner's word. ARR reporting runs only on a released month.

## Report
What was proposed, approved, written and declined. What's still open, and with whom. End with one question.
