# Fingerprints and findings

How the check remembers. `check_deals.py` does the dedupe and the hashing. This file explains its rows, so you can copy them to `~~findings sheet` and answer questions about them.

## The tabs

| Tab | One row per | Columns |
|---|---|---|
| Findings | Deal and rule | ID, Deal ID, Deal, Owner, Rule, What's wrong, Evidence, Fix, Status, First seen, Last seen, Fixed on, Notes |
| Fingerprints | Deal | Deal ID, Deal, Fingerprint, Fields, Last passed, Last result |
| Runs | Run | Run date, Type, Deals checked, Clean, Opened, Fixed, Regressed |
| Release gate | Month | Month, Audited through, Released, Released by, Date |
| Config | Setting | Setting, Value |

Find columns by header, never by position. Only the monthly audit touches Release gate.

## Statuses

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

## Dedupe
- One open row per deal and rule. Seen again: update Last seen.
- Passes now: set Fixed and the date. Never delete a row.
- Fails again after being fixed: a new row marked Regressed, with the old ID in Notes.
- Not checked this run: leave the row alone.

## Fingerprints
A fingerprint is a short code made from a deal's key fields and lines. If a field changes, the code changes.

- **Passes every rule:** save the fingerprint and the fields behind it.
- **Changed and still passes:** save the new one and say what changed.
- **Changed and now fails:** Regressed. Put the before and after in Notes, then look up who made the change in the field history. It's often a workflow, not a person.

The code comes from the script. Never work one out by hand.
