# Virtual deal desk kit

A deal desk you can run with Claude. It drafts contracts, reviews redlines, checks closed deals against the signed paper and keeps ARR honest. A person still makes every decision that matters.

## Ask this, get that

| Ask | You get | Skill |
|---|---|---|
| "Price this renewal two ways" | Each option's yearly prices and total, and who has to approve it | `paperwork-builder` |
| "Build the amendment" | A draft from your current template, checked before it goes out | `paperwork-builder` |
| "Prorate this add-on" | The exact-day price, with the math | `deal-desk-price-proration` |
| "Is this safe to send?" | Yes or not yet, the few things to fix, and a reply to paste | `contract-review` |
| "Can I agree to this redline?" | Every change in green, yellow or red, with wording to send back | `redline-review` |
| "Check my closed deals" | What doesn't match the signed contract, and the exact fix | `closed-won-check` |
| "Run the monthly audit" | A preview of every fix. Nothing changes until you approve it | `closed-won-audit` |
| "What do we usually agree to?" | Standards drafted from contracts you've already negotiated | `develop-standards` |
| "What's stale in here?" | Old facts, rules written twice and finished work to clear out | `housekeeping` |

## Install it

1. **Create a Claude project.** Paste `project/instructions.md` into its instructions and add the seven files in `project/docs/`.
2. **Fill in `context-links.md`.** Say which CRM, drive and chat you use. Every skill reads it.
3. **Add the plugin.** Install `deal-desk` from the toolkit's marketplace, or upload `downloads/deal-desk.plugin`. The [toolkit README](../../README.md#install) has the clicks.
4. **Connect your tools:** CRM, document drive and chat.
5. **Try the example** before a real deal. `example/README.md` has the files, what to ask and the right answers.

Then replace the made-up numbers with yours. [Build your own](docs/build-your-own.md) gives the order.

### Can't install plugins?

Some work accounts turn uploads off. You have two ways around it.

- **Ask the person who runs your Claude account** to add `deal-desk` for you.
- **Skip the plugin.** Add `deal-desk-no-plugin.md` to your project instead. It holds all eight skills in one file, so the same questions work. Attach the scripts from `plugins/deal-desk/skills/` if your Claude can run code. If it can't, it does the math by hand, so check the numbers yourself.

## How it fits together

```mermaid
flowchart LR
    A[Rep asks<br/>in chat] --> B[Price options<br/>and approvals]
    B --> C[Draft from<br/>the template]
    C --> D{Meets every<br/>standard?}
    D -->|Yes| E[Auto-approved]
    D -->|No| F[Named approver<br/>decides]
    E --> G[Customer signs]
    F --> G
    G --> H[Weekly check]
    H --> I[Monthly audit]
    I --> J[Month released<br/>for ARR]
```

### Three ideas behind it

1. **The signed contract wins.** When the CRM disagrees, fix the CRM.
2. **Rules live in docs. Skills hold steps.** Change a rule once and every skill follows it on the next run.
3. **Claude prepares. People approve.**

## What's inside

| Folder or file | What it is | Start with |
|---|---|---|
| `docs/` | How it works, how to build it, lessons learned | `how-it-works.md` |
| `project/` | Instructions and seven starter docs for a Claude project | `instructions.md` |
| `example/` | A made-up contract, redline and findings sheet, with answers | `README.md` |
| `deal-desk-no-plugin.md` | The same eight skills in one file | Add it to your project |
| `../../plugins/deal-desk/` | The skills and scripts, readable | `README.md` |
| `tools/` | Checks the kit and rebuilds the example | `kit.py` |
| `CHANGELOG.md` | What changed in each version | |

## Where to start

- **Just curious:** read [How it works](docs/how-it-works.md) and [Lessons learned](docs/lessons-learned.md).
- **Building one:** follow [Build your own](docs/build-your-own.md). Start with contract review alone.
- **No standards written down yet:** the `develop-standards` skill drafts them from 15 to 20 contracts you've already negotiated.
- **Putting it in Slack or Teams:** read [Run it as a chat agent](docs/chat-agent.md).

## Good to know

- This is a starter kit. It holds no real company's terms. Every number is made up, and everything in [BRACKETS] is yours to fill in.
- This isn't legal or financial advice. Have your own counsel set your contract positions.
- Your filled-in playbook will hold your fallback positions. Keep that copy private.
- The scripts read Word files and Google Docs. Filling in a template automatically works in Google Docs only.
