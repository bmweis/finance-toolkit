---
name: develop-standards
description: "Builds or refreshes contract standards from real negotiations: reads 15 to 20 representative contracts with their redlines plus a template or two, counts what customers ask for and what was agreed, then walks the owner through each ruling. Use for \"develop our standards\", \"we don't have a playbook\", \"what do we usually agree to\", \"refresh our standards\"."
---

# Develop standards

Your past contracts already hold most of your standards. This skill finds them, and the owner decides which ones to keep.

**Counts are evidence, not rules.** Agreeing to something five times can mean it's fine, or that nobody caught it. Everything stays PROPOSED until the owner rules.

## Pick the mode
- **Build:** no playbook yet, or a mostly empty one. Do every step.
- **Refresh:** a playbook exists. Read it first, take only contracts since the last run, and report what should change.

## Step 1: Pick the sample
Ask for 15 to 20 contracts and one or two current templates. Offer a list if you can see the contract library.

- **Mix it.** Customer type, deal size, new and renewal, your paper and theirs, more than one rep.
- **Include quiet ones.** At least a third should have few or no changes. A sample of hard deals makes every ask look normal.
- **Keep the redlines.** The best set is what you sent, what came back and what was signed. A signed copy alone shows the result, not the ask.
- **Keep it recent.** The last two years, unless an older form is still in use.
- **Hold back three.** Save them for step 6, and don't read them until then.

Show the list and the gaps in the mix. Get a yes before reading.

## Step 2: Read each contract
For every clause in the template, write one ledger row per contract, including clauses nobody touched.

- Columns for `references/tally.py`: contract, set, segment, clause, asked, outcome.
- Add your own: the quote before, the quote after, who approved it, why, deal size, date, and certain or inferred.
- Find changes with the `redline-review` scripts: `redlines.py` for tracked changes, `paper_diff.py` for clean copies.
- Compare each contract with the template in use when it was signed. Otherwise your own template edits look like customer asks.
- No redline? Mark the ask as inferred, or the outcome as unknown. Say what couldn't be read.
- Log terms customers added that your template doesn't cover.

## Step 3: Count
Run `python3 references/tally.py ledger.csv`. Never count by hand. Then look for:

- **Asked often, always given:** the template may be wrong.
- **Given sometimes:** you need an approver and a fallback.
- **Always held:** write down why, so reps can explain it.
- **One segment only:** a rule for that segment, not for everyone.
- **Different answers to the same ask:** the most useful finding. Show both.
- **Worded two ways in signed paper:** pick one standard sentence.

## Step 4: Get rulings
One question at a time. Start with the biggest exposure: liability, data, exits, then price and payment, then the rest.

For each clause show:
1. What the template says.
2. How often it was asked, and what happened. Name the contracts.
3. The trade-off in plain words, in dollars where you can.
4. A recommendation, and two or three options.

Then ask who can agree to it, how far, and what the fallback is. Let the owner say "not yet": it goes to open items.

Legal exposure needs a lawyer or whoever owns legal risk. Say so when a clause gets there.

## Step 5: Write it down
Put rulings in `contract-positions-playbook.md`, in its existing sections:
- The rule, the date, the reason and the approver by role.
- A row in section 1a for anything the paperwork builder can test, such as a price step or payment days.
- The never-agree list, confirmed one line at a time.
- Precedents with their tag: PRECEDENT, ONE-OFF or MISS.

If a rule you changed has copies listed in `context-links.md`, change those too.

Undecided goes to `open-items.md`. Template changes are a list for the template's owner; never edit a template here.

## Step 6: Test it
Run `redline-review` on the three held-back contracts with the new playbook, then compare with what was really agreed.
- **Same call:** good.
- **Stricter or looser:** show the owner. Either the rule or the old deal was off.
- **No rule found:** a gap to fill.

## Step 7: Report
Answer first: how many clauses have a ruling, how many are open, and the one gap that matters most. List the sample, what couldn't be read and what's inferred.

## Refresh
Run it when asked, after a run of new customer paper, or when reviews keep landing on "no position on file."
1. Start with the contracts tracker's new terms and the reviews since last time.
2. Flag rules that keep getting overridden, asks with no rule, PROPOSED items that now have evidence, and rules nobody has used.
3. Show each proposed change as current text, new text and evidence.
4. Change only what the owner approves.

## Never
- Turn a count into a rule without a yes.
- Lower a standard because it was often conceded.
- Put a customer's name or a fallback in anything a customer will see.
- Edit a signed contract, a customer's document or a template.
