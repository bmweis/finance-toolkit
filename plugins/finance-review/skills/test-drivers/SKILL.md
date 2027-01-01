---
name: test-drivers
description: 'Rank every driver in a model by how far it moves ARR, revenue, gross margin, EBITDA and cash, and set the big ones beside recent actuals and the same time last year. Use for "which drivers matter", "rank my drivers", "run a sensitivity", "what can I simplify", "is this model overbuilt", or before a "what do you need to believe" exercise.'
---

# Test drivers

Most models have a few drivers that matter and a lot of detail that doesn't. This finds out which is which, by moving every one of them and watching the outputs.

It works on a copy. The model never changes.

## Steps

1. **Get the model.** An .xlsx file, saved `get_spreadsheet` answers (title, startRow, startColumn, userEnteredValue, effectiveValue, plus namedRanges), or a backup folder.
2. **Pick the outputs.** Ending ARR, revenue, gross margin, EBITDA and ending cash for the plan year. Add the same rows for the year after with `"later": true`, so a driver that only bites next year isn't called useless.
3. **Pick the drivers.** Start with every typed row on the Drivers tabs. Then add the ones that live somewhere else: monthly funnel rates, renewal rates, salaries, vendor budgets. The format is at the top of `scripts/driver_impact.py`.
4. **Read the list first:** `python3 scripts/driver_impact.py MODEL --spec spec.json --list`. Skip history, memo rows, thresholds and opening balances. They aren't choices.
5. **Run it:** `python3 scripts/driver_impact.py MODEL --spec spec.json --out impact.json`. It stops if the copy doesn't match the model's own numbers. A small model takes seconds. A very large one can take an hour or more, so run it in the background. It saves as it goes.
6. **Add history for the big ones.** Run the review-model assumptions test and point `"history"` at its `review.json`, or type `plan`, `recent` and `last_year` on a driver. The script then shows what it costs if the recent pace holds.
7. **Open the surprises.** A driver you expected to matter that shows nothing is either not wired or wired to something else. Trace it before you report it.

## How to read it

| Impact | A 10% move changes an output by | What to do |
|---|---|---|
| Major | 1 point or more | Give it an owner and evidence. Review it every month |
| Some | 0.1 to 1 point | Check it each quarter |
| Little | Under 0.1 point | Candidate to simplify: one rate in place of twelve, or a fixed amount |
| Later | Little this year, more next year | Keep it. Say when it starts to matter |
| None | Nothing | Fix the wiring or remove the row |

ARR and revenue moves are percents. Margin, EBITDA and cash are points of revenue, so the columns compare.

**Impact and drift together set the order:**

| | Plan is in line with recent months | Plan has moved away from recent months |
|---|---|---|
| **Big impact** | Protect it | **This is what you need to believe.** Take it to test-target |
| **Little impact** | Simplify it | Fix it quietly, or leave it |

## What to return

1. **The count:** how many drivers carry 80% of the movement, out of how many tested.
2. **The ranking,** Major and Some, as the script prints it.
3. **What you need to believe:** the big ones that have drifted, with the cost if recent months hold.
4. **What you could simplify,** and what each one saves in rows or upkeep.
5. **Not wired, and not tested.** Name them.

Then ask which one they'd challenge first.

## Limits

- One driver moves at a time. Real misses travel together, so test the two or three that would miss at the same time as a pair.
- A 10% move isn't equally likely for every driver. That's why history sits beside impact.
- Little impact on five outputs doesn't mean unneeded. A covenant, a tax or a report may still read it. Check who uses a row before you cut it.
- Switches, dates, zeros and shares that add up to 100% are listed, not tested. Try those by hand.
- Simplifying is a change to the model. Suggest it, and wait for a yes.
