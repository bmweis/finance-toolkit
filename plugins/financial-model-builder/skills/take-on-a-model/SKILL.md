---
name: take-on-a-model
description: Take over or start managing a financial model that already exists. Reads it without changing it, maps the tabs and drivers, checks it, and sets up the project files to run it each month. Use for "take on my model", "I inherited this model", "help me manage this workbook" or "map this file".
---
# Take on a model
Read only. Nothing in the file changes until step 7, and then only on a yes.

1. **Ask three things,** one at a time: who uses it and for what decision, how often it's updated and by whom, and what worries them about it.
2. **Archive a dated copy** before anything else.
3. **Read every tab.** For each one: what it holds, what feeds it, what reads it, and whether it's typed, calculated or pasted. Say which tabs you couldn't read.
4. **Find the drivers.** List the 10 to 20 typed inputs that move revenue, EBITDA and cash. For each: where it is (by label), its value, its history, its owner, and its source. "Nobody knows" is a useful answer. The finance-review plugin's test-drivers skill ranks them by impact.
5. **Check it.**
   - Error values, broken links, and links to files that may be gone.
   - Typed numbers sitting over formulas. Formulas that change partway across a row.
   - Totals that don't equal their detail. Opening balances that don't match the prior close.
   - The same number calculated in two places.
   - Forecasts that history doesn't support. Counts with decimals.
   - Actuals: does the last closed month match the ledger?
6. **Write it down.** Fill in `model-map.md`, `open-items.md`, `decisions.md` and `driver-log.md`. Write rules only if the file or a person states them. Mark a guess as a guess.
7. **Report, then ask one question.** Can it be relied on today, for what, and what are the first three fixes? Rank by what could change a decision, not by how untidy it looks. Fix one at a time, each with a yes, and show what moved.

## Rules
- Keep the layout, tab names and labels. People know their way around it, and other files may read them.
- Never rebuild a model because it's ugly. Rebuild when it can't answer the question.
- Before renaming or deleting anything, look for every formula and every file that reads it.
