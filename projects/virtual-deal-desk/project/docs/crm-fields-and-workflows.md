# CRM fields and workflows (updated [DATE])

Read before changing a line item, a date or a workflow.

## What people set and what the CRM sets
| Field | People set | The CRM sets |
|---|---|---|
| Products, prices, dates | From the signed contract | — |
| Contract start and term | From the signed contract | — |
| Contract end | Check it | Start + term − 1 day |
| Year 1 and final year flags | Check them | From the dates |
| Amount | Never | From the Year 1 line |
| Next renewal deal | Never create it | At closed won |

## How the numbers flow
1. Lines carry the dates, prices and flags.
2. Year 1 lines add up to first-year ARR, which sets Amount.
3. Final-year lines add up to ending ARR.
4. Ending ARR becomes the next renewal's expiring amount.

## Workflows
| Name | ID | Turns on when | Does | Last changed |
|---|---|---|---|---|
| [NAME] | [ID] | [TRIGGER] | [ACTION] | [DATE] |

## Traps
- [What happens if a flag is missing]
- [Which prompt to never accept]
- [How long a recalculation takes]
