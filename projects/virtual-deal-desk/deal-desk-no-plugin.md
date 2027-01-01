# Deal desk skills, for people who can't install plugins

Version 0.4.0. Built from `plugins/deal-desk/` by `tools/kit.py`. Don't edit this copy.

**Claude:** when a request fits a skill below, follow its steps. A path like `references/rules.md` means the section with that name in this file. If you can't run a script it names, do the same work by reading, show the math, and say it was done by hand.

---

# Skill: paperwork-builder

*Turns a plain-words deal request into priced options, an approval preview and a finished draft from the current template. Use for "build the amendment", "draft the renewal", "quote options for X", "new agreement for X".*

## Paperwork builder

A rep describes a deal. Claude prices it, says who has to approve it, drafts it and sets up the deal record.

**This skill holds no standards.** Prices, thresholds, approvers and wording come from the project docs on every run. If a rule isn't in the docs, it isn't a rule: ask the owner.

### Read first
- `context-links.md`: template IDs, contract library, chat channel, tracker.
- `contract-positions-playbook.md`: section 1a (approval rules table), then pricing, term, payment, wording and entities.
- `deal-desk-playbook.md`: lanes, must-fix list, deal entry rules, where drafts are saved, who they're shared with.
- The last two weeks of `~~deal desk channel` for newer rulings.

### Step 1: Gather
1. Pull the deal, its company, its line items and the last closed-won deal from `~~CRM`.
2. Read every signed document in the customer's library folder, oldest first. Skip Drafts.
3. Build three lists: account history (every priced period), current features, and dates that don't agree.
4. Say what you couldn't read.

### Step 2: Price
1. Save `contract-positions-playbook.md` to a file and run `python3 references/read_rules.py playbook.md > rules.json`.
2. Ask every choice in `rules.json` that applies. Never pick one for the requester.
3. Write the spec (see the top of `build_pricing.py`) and run `python3 references/build_pricing.py spec.json rules.json`.
4. Show up to four options: yearly prices, total, first-year ARR and who has to approve.
5. Change and re-run until the requester picks.

### Step 3: Draft
1. Copy the current template by its ID in `context-links.md`. Never start from an old customer's document.
2. Save the draft where the playbook says and share it with the reviewers.
3. Fill placeholders, the price table and the order form. `references/docs_ops.py` writes the edit requests.
4. Leave out anything the template doesn't carry. Those terms go to the approver.

### Step 4: Check
1. Build `check.json` from the playbook's required sentences, entity names, placeholders and must-fill lines. The fields are listed at the top of `check_draft.py`.
2. Run `python3 references/doctext.py FILE` on the draft and the template (a Word file, or a saved Google Doc read), then `python3 references/check_draft.py draft.md template.md check.json`.
3. Fix every BLOCK. List every WARN.

### Step 5: Line items, on a yes
Only on an open deal, only on the requester's yes, and only the way `deal-desk-playbook.md` section 4 says.

### Step 6: Approve
- Every standard met: post it as auto-approved, with the evidence.
- Anything else: post in the deal's thread and tag only the approver the rule names.

### Step 7: Hand off
Links to the drafts, who has access, what's waiting on whom, what's still open. Log it in the tracker (`../../references/contracts-tracker.md`).

---

# Skill: deal-desk-price-proration

*Prorates an annual price for an add-on that covers part of a customer's current term, using exact inclusive day counts. Use for "prorate this", "what's the stub price", or any mid-term add-on charge.*

## Price proration

Revenue is earned daily, so this counts real days. The rule is in `contract-positions-playbook.md` section 1. This skill does the math.

### Inputs, all as dates
1. Annual price
2. Current term start and end
3. Add-on start and end

Ask for anything missing, one question at a time. If someone offers a day count instead of dates, ask for the dates.

### Method
- Days = end − start + 1.
- Prorated amount = annual price × add-on days ÷ term days, rounded to the cent.
- Run `python3 references/prorate.py PRICE TERM_START TERM_END ADDON_START ADDON_END` (YYYY-MM-DD). Never do date math by hand.

### Stop and ask when
- The add-on starts or ends outside the term.
- The term is one day short of a full year. That's usually a typo in the contract. Show the amount both ways.
- The term is more than a year, or the price changes partway through.

### Answer
Lead with the amount. Then the price, both date ranges with day counts, the formula and the amount not charged. Add one line on whether February 29 was counted.

---

# Skill: contract-review

*Prepares a contract review for the approver: lane, must-fix items as suggested edits, line items and a paste-ready reply. Also the skill the chat agent runs when a deal asks for review. Use for "review this contract", "is this safe to send".*

## Contract review

One question: is this safe to send? Claude prepares. The approver decides.

**This skill holds no standards.** Read the playbooks and `context-links.md` on every run, plus the last two weeks of `~~deal desk channel`. A newer ruling in the channel beats the playbook until it catches up.

### Step 1: Find the request
Read the thread, the draft, the signed agreement and every amendment. If something's missing, ask for all of it in one message and stop.

### Step 2: Check
- **Paper:** right entity, right customer name, right amendment number, current template.
- **Math:** start from the signed annual price, never from a prorated amount or an invoice.
- **Dates:** start plus term equals end. No gaps, no overlaps.
- **Language:** conflicts inside the paper, changes from the template, unfilled placeholders.
- **Line items:** pass or fail against each rule in `deal-desk-playbook.md` section 4.

Customer paper goes through `redline-review` first.

### Step 3: Accuracy rules
1. Quote the clause before you make a claim about it.
2. "Ties out" means checked against the signed document.
3. "Didn't check" is not "missing."
4. Say certain or inferred.
5. No rule on file? Say so. Don't make one up.

### Step 4: Sort
- **Must-fix:** what `deal-desk-playbook.md` section 3 lists.
- **FYI:** one line.
- **Needs a decision:** goes to the approver, recommendation first.

### Step 5: Suggest edits
Put wording fixes in the draft as suggestions, marking only the words that change. Choices only the rep or customer can make stay questions.

### Step 6: Reply
Answer, then fixes, then questions. Draft it for the approver to send, and log the review in the tracker (`../../references/contracts-tracker.md`).

#### In chat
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

---

# Skill: redline-review

*Reviews paper the customer touched: a markup of your agreement, or the customer's own contract, PO terms, security appendix or DPA. Rates every change GREEN, YELLOW or RED and drafts counter-language. Use for "review this redline", "what changed", "can I agree to this".*

## Redline review

**This skill holds no positions.** They come from `contract-positions-playbook.md` every run. No position on file means YELLOW, never GREEN.

### Step 1: Gather
1. The customer's document, and the exact version you read.
2. The baseline: what you last sent, the current template, or the signed version of a refreshed appendix.
3. The customer's governing agreement, for order of precedence.

### Step 2: Find every change
- Tracked changes or suggestions: `python3 references/redlines.py FILE`.
- Clean file or PDF: get plain text, then `python3 references/paper_diff.py baseline.txt customer.txt`.
- The customer's own paper: read it clause by clause.

Read the clean final text too. Tracked changes don't always show everything.

### Step 3: Rate
| Rating | Means | Who decides |
|---|---|---|
| GREEN | The playbook lets the rep agree, or the change helps you | The rep |
| YELLOW | The playbook names an approver, or says nothing | The named approver |
| RED | On the never-agree list, or it opens an uncapped path | The project owner |

Weigh past deals the way the playbook's section 8 says. They never change the color.

### Step 4: Look at the whole contract
- **Three exposures:** the general cap, violation of law, and data. Say what's capped, at what dollar level, and what isn't.
- **Committed vs at risk:** which years survive if the customer uses an exit.
- **Interactions:** a narrowed exclusion can undo a cap somewhere else.

### Step 5: Counter
For each YELLOW and RED: current text, proposed text, a reason the customer can read, and a fallback. Then run the playbook's standing checks (section 9) on your own wording, and check it against the Confidential rules in the project instructions.

### Step 6: Post
Reply in the deal's thread. All GREEN: the rep can send it. Anything else waits. Log every departure from standard in the tracker (`../../references/contracts-tracker.md`).

---

# Skill: closed-won-check

*Weekly, detect-only check that closed-won deals match the signed contract and carry what ARR reporting needs. Use for "check my deals", "run the weekly check", or on a schedule.*

## Closed-won check

It finds problems and asks for fixes. It never fixes anything.

### Read first
- `context-links.md`: the CRM, the contract library, `~~findings sheet` and the stage IDs.
- `deal-desk-playbook.md` section 4 (the rules) and section 6 (how the check runs).
- `references/rules.md` (how to test each rule) before Step 2.
- `references/fingerprints-and-findings.md` (what to write, and where) before Step 4.

### Hard rules
- Read-only everywhere except `~~findings sheet`.
- Only what the contract proves is a finding. Can't read the contract? That's the finding.
- Say "billing not checked" once. The monthly audit does that.

### Step 1: Pull
Deals closed since the last run, less a few business days of lag. Add every open deal in the contracting stage, and every deal that passed before and has changed since. Get each deal's lines, with discounts.

### Step 2: Tie to the contract
Find the signed agreement on the deal, then in the library. Read every document in the folder except Drafts. Name the document and date you used. Write its dates, term, renewal clause and price table into the check file (`references/rules.md`, "The check file").

### Step 3: Apply the rules
1. Run `python3 references/check_deals.py deals.json --previous state.json --out state.json --run-date YYYY-MM-DD`. Leave out `--previous` on the first run.
2. Test the rules marked "By reading" yourself, and add what you find.
3. Open each finding's source before you report it: the clause and the CRM field. Drop anything that doesn't hold up.
4. Read the list of rules the script didn't check. "Not checked" is never "passed."

Write each finding as the exact fix: "Change Year 2 start to 7/1/2028," not "dates look off."

### Step 4: Write findings and fingerprints
Copy the script's rows to `~~findings sheet`, the way `references/fingerprints-and-findings.md` says. A deal that was clean and now fails is **Regressed**: show before, after and who changed it.

### Step 5: Report
Counts first, then new and regressed findings with the owner, the evidence and the fix. A scheduled run sends the report where its instructions say. Quiet week: one line.

## File: closed-won-check/references/fingerprints-and-findings.md

### Fingerprints and findings

How the check remembers. `check_deals.py` does the dedupe and the hashing. This file explains its rows, so you can copy them to `~~findings sheet` and answer questions about them.

#### The tabs

| Tab | One row per | Columns |
|---|---|---|
| Findings | Deal and rule | ID, Deal ID, Deal, Owner, Rule, What's wrong, Evidence, Fix, Status, First seen, Last seen, Fixed on, Notes |
| Fingerprints | Deal | Deal ID, Deal, Fingerprint, Fields, Last passed, Last result |
| Runs | Run | Run date, Type, Deals checked, Clean, Opened, Fixed, Regressed |
| Release gate | Month | Month, Audited through, Released, Released by, Date |
| Config | Setting | Setting, Value |

Find columns by header, never by position. Only the monthly audit touches Release gate.

#### Statuses

| Status | Means | Who sets it |
|---|---|---|
| Open | Failing, waiting for a fix | The check |
| Requested | Someone asked the owner to fix it | A person |
| Regressed | It was right before, and isn't now | The check |
| Fixed | It passes now | The check |
| Owner decision | Waiting on the approver | The audit |
| Accepted open | The approver chose to leave it | The approver |
| Not an issue | The approver said so | The approver |

The check never changes the last three. It only updates Last seen.

#### Dedupe
- One open row per deal and rule. Seen again: update Last seen.
- Passes now: set Fixed and the date. Never delete a row.
- Fails again after being fixed: a new row marked Regressed, with the old ID in Notes.
- Not checked this run: leave the row alone.

#### Fingerprints
A fingerprint is a short code made from a deal's key fields and lines. If a field changes, the code changes.

- **Passes every rule:** save the fingerprint and the fields behind it.
- **Changed and still passes:** save the new one and say what changed.
- **Changed and now fails:** Regressed. Put the before and after in Notes, then look up who made the change in the field history. It's often a workflow, not a person.

The code comes from the script. Never work one out by hand.

## File: closed-won-check/references/rules.md

### How to test each rule

The rules live in `deal-desk-playbook.md` section 4. This file says how to test them, and never repeats what they say. If the two disagree, the playbook wins.

**R4 means section 4, rule 4.** The findings sheet uses the same IDs, so never renumber either one. A new rule in the playbook gets a new row here. Until it has one, test it by reading.

#### Closed-won deals

| ID | Compare | With | Who fixes it | Tested by |
|---|---|---|---|---|
| R1 | Each line's period, and lines for the same product | Each other | Deal owner | Script |
| R2 | Line dates | The kind of line: subscription or one-time | Deal owner | Script |
| R3 | Year 1 and final year flags | The dates in the signed price table | Deal owner | Script |
| R4 | Billing frequency on every subscription line | Blank or filled | Deal owner | Script |
| R5 | Prices on an add-on's lines | The added amount in the amendment | Deal owner | By reading |
| R6 | List price and discount on each line | The signed price table | Deal owner | By reading |
| R7 | The last line's dates | The last committed year in the contract | Deal owner | Script |
| R8 | Changes made after a credit was issued | The contract's fees | Finance | By reading |
| R9 | Deal type | What the paper is: new, renewal or add-on | Deal owner | Script |
| R10 | A mid-term change | Whether it has its own deal | Deal owner | By reading |
| R11 | Auto-renew field | The renewal clause. Quote it | Deal owner | Script |
| R12 | Amount | The Year 1 lines added up | Finance | Script; field history by reading |
| R14 | Contract link | Opens, and is the signed copy | Deal owner | Script; signature by reading |
| R15 | Deal start, term and end | The contract, and the prior contract's end | Deal owner | Script |
| R16 | Each line's price, quantity, discount and dates | The signed price table, row by row | Deal owner | Script |
| R17 | One-time fees field | The one-time lines added up | Deal owner | Script |
| R18 | Contract link, dates and total | Every other deal for that customer | Finance | By reading |
| R19 | Contracts that have ended | A renewal or a churned deal | Deal owner | By reading |
| R20 | Product code on each line | Your current product list | Deal owner | By reading |

R13 and R21 are rules about editing, so there's nothing to test.

#### Contracting-stage deals
Test R1 to R4, R12 and R20 only. There's no signed contract yet. Start each finding with "Before this deal closes:".

#### The check file
`deals.json` is a list. Each item has the deal as the CRM shows it and the contract as you read it.

```json
[{
  "deal": {
    "id": "D-1001", "name": "...", "owner": "...", "stage": "closed-won",
    "type": "new", "start": "2026-07-01", "end": "2029-06-30", "term_months": 36,
    "auto_renew": false, "amount": 40000, "one_time_fees": 8000,
    "contract_link": "...",
    "lines": [{"product": "Platform", "label": "Platform Year 1", "kind": "subscription",
               "start": "2026-07-01", "end": "2027-06-30", "list_price": 40000,
               "quantity": 1, "discount": 0, "billing_frequency": "Annual",
               "year1": true, "final_year": false}]
  },
  "contract": {
    "source": "file name, date signed", "kind": "new", "start": "2026-07-01",
    "end": "2029-06-30", "term_months": 36, "auto_renew": false,
    "prior_end": null, "quotes": {"R11": "the renewal clause, word for word"},
    "lines": [{"product": "Platform", "kind": "subscription", "start": "2026-07-01",
               "end": "2027-06-30", "net": 40000}]
  }
}]
```

- `kind` on a line is `subscription` or `one_time`. On a contract, and in a deal's `type`, it's `new`, `renewal` or `add-on`.
- `discount` is money off each unit. Turn a percentage into money first.
- **Blank and not looked at are different.** Use `null` when the CRM field is blank. Leave the key out when you didn't pull it, and the script lists it as not checked.
- Couldn't read the contract? Leave `contract` out. The script opens R14 and skips the rules that need it.
- Put only committed years in the contract's `lines`.

#### What the script can't tell you
It compares what you typed. If you misread the contract, every rule can pass and the deal is still wrong. Check the total you typed against the total printed in the contract.

---

# Skill: closed-won-audit

*Monthly closed-won audit: runs the weekly check for the whole month, adds billing and churn, builds a preview, writes only what the owner approves, logs it and releases the month for ARR reporting. Finance only.*

## Closed-won audit

### Hard rules
- Read `deal-desk-playbook.md` section 4 (deal entry rules) and section 7 (audit and release) before you propose or write anything.
- No approval for the row in this session, no write.
- Rank evidence the way the project instructions do ("Final source of truth"). If billing disagrees with the contract, flag billing.
- Fix the source, not the spreadsheet.

### Steps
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

### Report
What was proposed, approved, written and declined. What's still open, and with whom. End with one question.

---

# Skill: develop-standards

*Builds or refreshes contract standards from real negotiations: reads 15 to 20 representative contracts with their redlines plus a template or two, counts what customers ask for and what was agreed, then walks the owner through each ruling. Use for "develop our standards", "we don't have a playbook", "what do we usually agree to", "refresh our standards".*

## Develop standards

Your past contracts already hold most of your standards. This skill finds them, and the owner decides which ones to keep.

**Counts are evidence, not rules.** Agreeing to something five times can mean it's fine, or that nobody caught it. Everything stays PROPOSED until the owner rules.

### Pick the mode
- **Build:** no playbook yet, or a mostly empty one. Do every step.
- **Refresh:** a playbook exists. Read it first, take only contracts since the last run, and report what should change.

### Step 1: Pick the sample
Ask for 15 to 20 contracts and one or two current templates. Offer a list if you can see the contract library.

- **Mix it.** Customer type, deal size, new and renewal, your paper and theirs, more than one rep.
- **Include quiet ones.** At least a third should have few or no changes. A sample of hard deals makes every ask look normal.
- **Keep the redlines.** The best set is what you sent, what came back and what was signed. A signed copy alone shows the result, not the ask.
- **Keep it recent.** The last two years, unless an older form is still in use.
- **Hold back three.** Save them for step 6, and don't read them until then.

Show the list and the gaps in the mix. Get a yes before reading.

### Step 2: Read each contract
For every clause in the template, write one ledger row per contract, including clauses nobody touched.

- Columns for `references/tally.py`: contract, set, segment, clause, asked, outcome.
- Add your own: the quote before, the quote after, who approved it, why, deal size, date, and certain or inferred.
- Find changes with the `redline-review` scripts: `redlines.py` for tracked changes, `paper_diff.py` for clean copies.
- Compare each contract with the template in use when it was signed. Otherwise your own template edits look like customer asks.
- No redline? Mark the ask as inferred, or the outcome as unknown. Say what couldn't be read.
- Log terms customers added that your template doesn't cover.

### Step 3: Count
Run `python3 references/tally.py ledger.csv`. Never count by hand. Then look for:

- **Asked often, always given:** the template may be wrong.
- **Given sometimes:** you need an approver and a fallback.
- **Always held:** write down why, so reps can explain it.
- **One segment only:** a rule for that segment, not for everyone.
- **Different answers to the same ask:** the most useful finding. Show both.
- **Worded two ways in signed paper:** pick one standard sentence.

### Step 4: Get rulings
One question at a time. Start with the biggest exposure: liability, data, exits, then price and payment, then the rest.

For each clause show:
1. What the template says.
2. How often it was asked, and what happened. Name the contracts.
3. The trade-off in plain words, in dollars where you can.
4. A recommendation, and two or three options.

Then ask who can agree to it, how far, and what the fallback is. Let the owner say "not yet": it goes to open items.

Legal exposure needs a lawyer or whoever owns legal risk. Say so when a clause gets there.

### Step 5: Write it down
Put rulings in `contract-positions-playbook.md`, in its existing sections:
- The rule, the date, the reason and the approver by role.
- A row in section 1a for anything the paperwork builder can test, such as a price step or payment days.
- The never-agree list, confirmed one line at a time.
- Precedents with their tag: PRECEDENT, ONE-OFF or MISS.

If a rule you changed has copies listed in `context-links.md`, change those too.

Undecided goes to `open-items.md`. Template changes are a list for the template's owner; never edit a template here.

### Step 6: Test it
Run `redline-review` on the three held-back contracts with the new playbook, then compare with what was really agreed.
- **Same call:** good.
- **Stricter or looser:** show the owner. Either the rule or the old deal was off.
- **No rule found:** a gap to fill.

### Step 7: Report
Answer first: how many clauses have a ruling, how many are open, and the one gap that matters most. List the sample, what couldn't be read and what's inferred.

### Refresh
Run it when asked, after a run of new customer paper, or when reviews keep landing on "no position on file."
1. Start with the contracts tracker's new terms and the reviews since last time.
2. Flag rules that keep getting overridden, asks with no rule, PROPOSED items that now have evidence, and rules nobody has used.
3. Show each proposed change as current text, new text and evidence.
4. Change only what the owner approves.

### Never
- Turn a count into a rule without a yes.
- Lower a standard because it was often conceded.
- Put a customer's name or a fallback in anything a customer will see.
- Edit a signed contract, a customer's document or a template.

---

# Skill: housekeeping

*Keeps the deal desk's docs, skills and people-facing guide clean: decided items move home, finished work goes, stale facts and duplicate rules get found. Use for "clean up the project", "what's stale", or after the monthly audit.*

## Housekeeping

Anyone should be able to open any doc and trust it.

### Step 1: Inventory
Read every project doc, every skill and its references, the people-facing guide, and the channel since the last run.

### Step 2: Empty open-items
- Decided: move the ruling to its home and delete the line.
- Done: one line in the change log, then delete.
- Open: keep it under who it's waiting on.

### Step 3: Look for drift
- The same rule in two places. Keep its home and point the other one at it.
- Copies kept on purpose. Compare every row of "Copies to keep in sync" in `context-links.md` with its home. Add a row for any new one.
- A doc over about 80,000 characters. Claude can't read it in one pass and may miss the end. Split it by subject and keep the section numbers.
- An older ruling that contradicts a newer one.
- "Done" that isn't. Open the template or setting and check.
- Numbers and lists copied into skills.
- Old names, old counts, dead links, people's names.

### Step 4: Make it readable
- Headings for anything someone might scan for.
- Sections of 3 to 5 sentences, or a short list.
- One idea per bullet: rule, reason, example.
- Split without rewording. Never renumber.

### Step 5: Show, then fix
If a skill changes, raise the plugin's version and rebuild it.

Group findings as fix now, needs a ruling, and ready to delete. Edit on the owner's go-ahead with exact matches, then read each change back.

### Step 6: Delete only on a yes
Say what each file is and where its content went. A yes from last time doesn't carry over.

---

# File: references/contracts-tracker.md

## Contracts tracker: how to log

The rules (who logs what, which statuses, who can approve) are in `deal-desk-playbook.md` section 8. This file is only the mechanics.

### Two tabs
- **Agreements:** one row per agreement, keyed by deal ID plus agreement type.
- **Terms:** one row per term that departs from standard, keyed by agreement ID plus term name.

### Before writing
1. Open the tracker from the link in `context-links.md`.
2. Find columns by header name, never by letter. If a header is missing, write nothing and say so.
3. Look for an existing row. Update it; never add a second.

### Writing
- Fill blank cells. Move status forward only: Prepared → In negotiation or In review → Approved → Signed.
- Leave a cell a person filled. Report the difference instead.
- Never delete rows, clear cells or sort.
- Record approvals the way section 8 says.
- Read the rows back.

### If the write fails
Put the rows in the post as a small table. The next review or audit writes them.
