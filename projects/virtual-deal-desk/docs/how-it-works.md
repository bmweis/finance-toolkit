# How a virtual deal desk works

*Adapt this page into the guide your own team reads. Keep it in plain English and keep the rules out of it.*

## The short version

The deal desk makes sure three numbers match: what you signed, what you billed and what you report. It has three jobs.

- **Before signature:** build and review the paper.
- **After signature:** check the deal record against the contract.
- **Every month:** audit, then release the month for ARR.

## Who does what

| Who | Their part |
|---|---|
| Sales and CS | Ask for paper, own the facts and the price, attach the signed copy |
| Claude | Prices, drafts, checks, prepares the decision |
| The approver | Decides anything outside the standard |
| Finance | Approves audit fixes and releases the month |

## Before signature

Every request takes one of three lanes. The lane decides how fast it moves.

```mermaid
flowchart TD
    A[Request comes in] --> B{Is there<br/>a draft?}
    B -->|No, just a price| C[Pricing only:<br/>yes or no, with the math]
    B -->|Yes| D{Current template,<br/>standard price,<br/>all checks pass?}
    D -->|Yes| E[Auto-approved.<br/>No wait]
    D -->|No| F[Full review]
    F --> G[Must-fix items<br/>go in as suggestions]
    G --> H[Approver decides]
```

### Must-fix or FYI

Only must-fix items block signature. Keep it to three when you can. Everything else is one FYI line, because a long list hides the item that matters.

### When the customer sends changes

Each change gets a color.

- **GREEN:** the rep can agree.
- **YELLOW:** a named approver decides.
- **RED:** never agree without the owner.

If every change is green, the rep sends it back the same day.

## After signature

```mermaid
flowchart LR
    A[Closed-won deal] --> B[Weekly check<br/>reads only]
    B --> C{Matches the<br/>contract?}
    C -->|Yes| D[Save a fingerprint]
    C -->|No| E[One finding,<br/>with the exact fix]
    D --> F[Monthly audit]
    E --> F
    F --> G[Preview every fix]
    G --> H{Owner<br/>approves?}
    H -->|Yes| I[Write, read back, log]
    H -->|No| J[Leave it, note why]
    I --> K[Release the month]
    J --> K
```

### The weekly check

It only reads. Each problem becomes one finding with the evidence and the exact fix. The deal's owner can fix it before month-end. A script does the comparing, and Claude reads what a script can't.

### The fingerprint

A deal that passes gets a fingerprint of its key fields. If someone changes a clean deal later, the next run notices and says who.

### The monthly audit

It runs the same check and adds billing. Every proposed change shows the before, the after and the clause that proves it. Nothing is written until the owner approves the row.

### The release

ARR reporting waits for a released month. That one gate stops half-checked numbers from reaching a board deck.

## Where the truth ends up

| Question | Final record |
|---|---|
| What did they sign? | Contract library |
| What did we agree to, and who approved it? | Contracts tracker |
| What's the ARR? | ARR report, for released months |

## Words we use

| Term | Meaning |
|---|---|
| Lane | How a request is handled: auto-approved, pricing only or full review |
| Stub | A short prorated period, usually to line an add-on up with the main contract |
| Expiring amount | What the customer paid in the last year of the old contract |
| Never-agree list | Terms nobody but the owner can concede |
| Regressed | A deal that was clean and isn't anymore |
