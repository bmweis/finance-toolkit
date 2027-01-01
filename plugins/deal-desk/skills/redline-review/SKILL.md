---
name: redline-review
description: "Reviews paper the customer touched: a markup of your agreement, or the customer's own contract, PO terms, security appendix or DPA. Rates every change GREEN, YELLOW or RED and drafts counter-language. Use for \"review this redline\", \"what changed\", \"can I agree to this\"."
---

# Redline review

**This skill holds no positions.** They come from `contract-positions-playbook.md` every run. No position on file means YELLOW, never GREEN.

## Step 1: Gather
1. The customer's document, and the exact version you read.
2. The baseline: what you last sent, the current template, or the signed version of a refreshed appendix.
3. The customer's governing agreement, for order of precedence.

## Step 2: Find every change
- Tracked changes or suggestions: `python3 references/redlines.py FILE`.
- Clean file or PDF: get plain text, then `python3 references/paper_diff.py baseline.txt customer.txt`.
- The customer's own paper: read it clause by clause.

Read the clean final text too. Tracked changes don't always show everything.

## Step 3: Rate
| Rating | Means | Who decides |
|---|---|---|
| GREEN | The playbook lets the rep agree, or the change helps you | The rep |
| YELLOW | The playbook names an approver, or says nothing | The named approver |
| RED | On the never-agree list, or it opens an uncapped path | The project owner |

Weigh past deals the way the playbook's section 8 says. They never change the color.

## Step 4: Look at the whole contract
- **Three exposures:** the general cap, violation of law, and data. Say what's capped, at what dollar level, and what isn't.
- **Committed vs at risk:** which years survive if the customer uses an exit.
- **Interactions:** a narrowed exclusion can undo a cap somewhere else.

## Step 5: Counter
For each YELLOW and RED: current text, proposed text, a reason the customer can read, and a fallback. Then run the playbook's standing checks (section 9) on your own wording, and check it against the Confidential rules in the project instructions.

## Step 6: Post
Reply in the deal's thread. All GREEN: the rep can send it. Anything else waits. Log every departure from standard in the tracker (`../../references/contracts-tracker.md`).
