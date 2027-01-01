---
name: closed-won-check
description: "Weekly, detect-only check that closed-won deals match the signed contract and carry what ARR reporting needs. Use for \"check my deals\", \"run the weekly check\", or on a schedule."
---

# Closed-won check

It finds problems and asks for fixes. It never fixes anything.

## Read first
- `context-links.md`: the CRM, the contract library, `~~findings sheet` and the stage IDs.
- `deal-desk-playbook.md` section 4 (the rules) and section 6 (how the check runs).
- `references/rules.md` (how to test each rule) before Step 2.
- `references/fingerprints-and-findings.md` (what to write, and where) before Step 4.

## Hard rules
- Read-only everywhere except `~~findings sheet`.
- Only what the contract proves is a finding. Can't read the contract? That's the finding.
- Say "billing not checked" once. The monthly audit does that.

## Step 1: Pull
Deals closed since the last run, less a few business days of lag. Add every open deal in the contracting stage, and every deal that passed before and has changed since. Get each deal's lines, with discounts.

## Step 2: Tie to the contract
Find the signed agreement on the deal, then in the library. Read every document in the folder except Drafts. Name the document and date you used. Write its dates, term, renewal clause and price table into the check file (`references/rules.md`, "The check file").

## Step 3: Apply the rules
1. Run `python3 references/check_deals.py deals.json --previous state.json --out state.json --run-date YYYY-MM-DD`. Leave out `--previous` on the first run.
2. Test the rules marked "By reading" yourself, and add what you find.
3. Open each finding's source before you report it: the clause and the CRM field. Drop anything that doesn't hold up.
4. Read the list of rules the script didn't check. "Not checked" is never "passed."

Write each finding as the exact fix: "Change Year 2 start to 7/1/2028," not "dates look off."

## Step 4: Write findings and fingerprints
Copy the script's rows to `~~findings sheet`, the way `references/fingerprints-and-findings.md` says. A deal that was clean and now fails is **Regressed**: show before, after and who changed it.

## Step 5: Report
Counts first, then new and regressed findings with the owner, the evidence and the fix. A scheduled run sends the report where its instructions say. Quiet week: one line.
