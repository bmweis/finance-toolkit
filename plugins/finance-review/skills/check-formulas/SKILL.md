---
name: check-formulas
description: 'Use before writing or changing any formula in a financial model (Google Sheets or Excel), and again after. Holds the formula rules and a script that fails on array wrappers and other banned formulas.'
---

# Check formulas

The one home for the formula rules. Other docs point here and never restate them. Use it for every formula write, however small, in any model.

## The rules

1. **No array functions.** No ARRAYFORMULA, FILTER, QUERY, UNIQUE, SORT or anything else that spills. Models have to open in Excel.
2. **Nothing Sheets-only, and no LET or LAMBDA,** in a new formula. Use SUMIFS, INDEX, MATCH and IF.
3. **Short over clever.** Split a dense formula into rows a new reader can follow. More rows is fine.
4. **No typed numbers in a formula,** and never let a cell that returns "" feed arithmetic: it's 0 in Sheets and an error in Excel. Move the number to a labeled input on a Drivers tab.
5. **Same formula across the row.** One odd cell is a mistake until explained.
6. **Point at the driver itself,** not at a cell that links to it.
7. **Bounded ranges** on data tabs that hold several blocks.
8. **Nothing typed on a Summary tab,** except items the file's owner has approved.
9. **A total never includes its own cell.** Sheets lets it through. Excel calls it circular. The same goes for any loop: rewrite it with algebra or a prior-period balance.
10. **SaaS metrics use the standard formula.** If CFO Navigator is connected, look it up there (`metric_definition`). If not, state the formula you used. If there's more than one version, pick by context and say which.
11. **Formulas that came with a template stay as they are.** A good template sometimes uses a long formula on purpose. These rules cover what you write.
12. **Count whole things in whole numbers.** Leads, deals, wins, customers and HC round in the formula at each step, not only in the format, so a forecast compares with an actual. Round once per step, and add up the rounded parts so they tie to the total. When a result is often under one a month, keep the math in rows labeled "unrounded" and round the total. Rounding can move later years, so show the before and after.

The rules follow common modeling practice, Hemrock's included: separate inputs from math, never hard-code, and break long formulas into parts.

Color: typed input or formula holding a typed number, blue. Straight pull from another tab, green. Everything else, black. Another file, red.

## Steps

1. **Before writing,** put the planned formulas in a JSON list, `[{"tab": "...", "cell": "D12", "formula": "=..."}]`, and run:
   `python3 scripts/formula_check.py planned.json`
2. **FAIL: rewrite it.** Never write a failing formula. If no plain formula can do the job, stop and ask, with the reason.
3. **REVIEW: look at each one.** Fix it, or say in one line why it stays. Never hide a REVIEW.
4. **After writing,** read the changed ranges back with `get_spreadsheet` (sheet title, startRow, startColumn, userEnteredValue) and run the script on the saved answer. Add `--before` with the earlier answer or a backup folder to check only what changed.
5. **Show the scorecard** the script prints, as it is. Below it, give one line for each review item left and why. Then name one output that moved, to prove the model responded.

For a whole model, use the review-model skill. It runs these rules and draws the map.

## What it can't do

It reads the formula, not the business logic. A formula can pass and still be wrong. The model's own tie checks, a value compare and a person's review still apply.

The length limit (250 characters) and IF depth (2) are settings at the top of the script. They flag for review, never fail.
