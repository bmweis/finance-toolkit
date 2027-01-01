---
name: contract-review
description: "Prepares a contract review for the approver: lane, must-fix items as suggested edits, line items and a paste-ready reply. Also the skill the chat agent runs when a deal asks for review. Use for \"review this contract\", \"is this safe to send\"."
---

# Contract review

One question: is this safe to send? Claude prepares. The approver decides.

**This skill holds no standards.** Read the playbooks and `context-links.md` on every run, plus the last two weeks of `~~deal desk channel`. A newer ruling in the channel beats the playbook until it catches up.

## Step 1: Find the request
Read the thread, the draft, the signed agreement and every amendment. If something's missing, ask for all of it in one message and stop.

## Step 2: Check
- **Paper:** right entity, right customer name, right amendment number, current template.
- **Math:** start from the signed annual price, never from a prorated amount or an invoice.
- **Dates:** start plus term equals end. No gaps, no overlaps.
- **Language:** conflicts inside the paper, changes from the template, unfilled placeholders.
- **Line items:** pass or fail against each rule in `deal-desk-playbook.md` section 4.

Customer paper goes through `redline-review` first.

## Step 3: Accuracy rules
1. Quote the clause before you make a claim about it.
2. "Ties out" means checked against the signed document.
3. "Didn't check" is not "missing."
4. Say certain or inferred.
5. No rule on file? Say so. Don't make one up.

## Step 4: Sort
- **Must-fix:** what `deal-desk-playbook.md` section 3 lists.
- **FYI:** one line.
- **Needs a decision:** goes to the approver, recommendation first.

## Step 5: Suggest edits
Put wording fixes in the draft as suggestions, marking only the words that change. Choices only the rep or customer can make stay questions.

## Step 6: Reply
Answer, then fixes, then questions. Draft it for the approver to send, and log the review in the tracker (`../../references/contracts-tracker.md`).

### In chat
Two short posts, nothing else.

```
TO THE REP (10 lines at most)
🟢 Approved | 🟡 Fixes needed | 🔵 Ready for the approver | 🔴 On hold until [what]
*Fix before signature*
1. [Where]: [what to do] `replacement text`

TO THE APPROVER (only if there's a decision)
*Recommend: [approve | approve with conditions | hold]*. [One sentence.]
1. [Recommendation]: [the question]
*Risk:* [one line]
```

Say "approved" only when the deal meets every auto-approve condition (`deal-desk-playbook.md` section 2). Keep out anything the project instructions call confidential. On a second look, post only what's fixed, still open or new.
