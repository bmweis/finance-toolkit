# Deal Desk plugin

Eight skills that read your rules from project docs every time they run.

| Skill | What it does | Who runs it | Writes to |
|---|---|---|---|
| `develop-standards` | Reads 15 to 20 negotiated contracts and proposes your standards, with the evidence | The project owner | Project docs, after a yes |
| `paperwork-builder` | Prices up to four options, says who has to approve, drafts from the current template | Sales, CS | Draft docs, open deals, tracker |
| `redline-review` | Rates every customer change GREEN, YELLOW or RED and drafts counter-language | Sales, CS, approvers | A redline copy, tracker |
| `contract-review` | Prepares a decision for the approver: lane, must-fix, reply | Finance, or the chat agent | Suggestions in the draft, tracker |
| `closed-won-check` | Weekly: does each deal match the signed contract? Comes with a script that does the comparing | Anyone, or a schedule | Findings sheet only |
| `closed-won-audit` | Monthly: adds billing, previews fixes, writes only what's approved | Finance | CRM after approval, change log |
| `deal-desk-price-proration` | Exact-day proration | Anyone | Nothing |
| `housekeeping` | Finds stale facts, duplicated rules and finished work in the docs | The project owner | Project docs, after a yes |

## Install
1. Set up the project docs first. The skills stop if they can't find them.
2. Fill in "Your tools" in `context-links.md`. `CONNECTORS.md` says how the skills use it.
3. Install it from the toolkit's marketplace, or upload `downloads/deal-desk.plugin`. It's this folder, already packaged.

If you change a skill, raise the version in `plugin.json`, add a line to `projects/virtual-deal-desk/CHANGELOG.md`, and run `python3 tools/build.py` from the top of the toolkit.

## What your templates need
The builder's checker looks for a few things by name. Match your templates to these, or edit `check_draft.py`.
- A price table with the columns **Service Period Start** and **Service Period End**.
- On add-ons, the columns **Total Contract Value**, **Credit (Existing Commitment)** and **Net Fees**.
- A row labeled **Modules / Features Included** in the order form.
- A **SERVICE LEVEL AGREEMENT** heading, if you attach an SLA as an exhibit.
- Placeholders in [BRACKETS], never parentheses.
