---
name: paperwork-builder
description: "Turns a plain-words deal request into priced options, an approval preview and a finished draft from the current template. Use for \"build the amendment\", \"draft the renewal\", \"quote options for X\", \"new agreement for X\"."
---

# Paperwork builder

A rep describes a deal. Claude prices it, says who has to approve it, drafts it and sets up the deal record.

**This skill holds no standards.** Prices, thresholds, approvers and wording come from the project docs on every run. If a rule isn't in the docs, it isn't a rule: ask the owner.

## Read first
- `context-links.md`: template IDs, contract library, chat channel, tracker.
- `contract-positions-playbook.md`: section 1a (approval rules table), then pricing, term, payment, wording and entities.
- `deal-desk-playbook.md`: lanes, must-fix list, deal entry rules, where drafts are saved, who they're shared with.
- The last two weeks of `~~deal desk channel` for newer rulings.

## Step 1: Gather
1. Pull the deal, its company, its line items and the last closed-won deal from `~~CRM`.
2. Read every signed document in the customer's library folder, oldest first. Skip Drafts.
3. Build three lists: account history (every priced period), current features, and dates that don't agree.
4. Say what you couldn't read.

## Step 2: Price
1. Save `contract-positions-playbook.md` to a file and run `python3 references/read_rules.py playbook.md > rules.json`.
2. Ask every choice in `rules.json` that applies. Never pick one for the requester.
3. Write the spec (see the top of `build_pricing.py`) and run `python3 references/build_pricing.py spec.json rules.json`.
4. Show up to four options: yearly prices, total, first-year ARR and who has to approve.
5. Change and re-run until the requester picks.

## Step 3: Draft
1. Copy the current template by its ID in `context-links.md`. Never start from an old customer's document.
2. Save the draft where the playbook says and share it with the reviewers.
3. Fill placeholders, the price table and the order form. `references/docs_ops.py` writes the edit requests.
4. Leave out anything the template doesn't carry. Those terms go to the approver.

## Step 4: Check
1. Build `check.json` from the playbook's required sentences, entity names, placeholders and must-fill lines. The fields are listed at the top of `check_draft.py`.
2. Run `python3 references/doctext.py FILE` on the draft and the template (a Word file, or a saved Google Doc read), then `python3 references/check_draft.py draft.md template.md check.json`.
3. Fix every BLOCK. List every WARN.

## Step 5: Line items, on a yes
Only on an open deal, only on the requester's yes, and only the way `deal-desk-playbook.md` section 4 says.

## Step 6: Approve
- Every standard met: post it as auto-approved, with the evidence.
- Anything else: post in the deal's thread and tag only the approver the rule names.

## Step 7: Hand off
Links to the drafts, who has access, what's waiting on whom, what's still open. Log it in the tracker (`../../references/contracts-tracker.md`).
