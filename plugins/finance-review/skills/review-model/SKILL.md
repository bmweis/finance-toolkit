---
name: review-model
description: 'Audit or design review of a whole financial model on demand. Draws a clickable map, tests key assumptions against history and peers, checks charts for clarity and accessibility, and reports major and minor issues. Use for "are these assumptions reasonable", "check the charts", "review this model", "map this model", "audit the workbook", "can I trust this model".'
---

# Review a model

One question: is this model sound, readable and safe to rely on? The answer is a verdict, a scorecard, a clickable map, a read on the assumptions and charts, and a short list of fixes. When a model is clean, say "Elegant" and stop. Don't invent findings.

This reviews. It never edits the model.

## Steps

1. **Get the model.**
   - Google Sheet: `get_spreadsheet` saved to files. Ask for the title, sheetId, startRow, startColumn, userEnteredValue and effectiveValue. Split big tabs by columns to stay under about 8 MB a call. Pull every tab, or say which are missing. Make one more call for the charts: `sheets.properties.title`, `sheets.properties.sheetId`, `sheets.charts`, saved to its own file.
   - Excel: use the .xlsx itself. If it has no calculated values, recalculate a copy first.
2. **List the key assumptions** in a JSON file (format: the top of `scripts/extras.py`). Start from the test-drivers ranking if there is one. Otherwise pick the 15 to 25 that move ending ARR, EBITDA and cash. Add the ratios they lead to.
   - Point at row labels. Use a numerator and a denominator for a rate, so a busy month counts for more than a quiet one.
   - Check the rows mean the same thing in closed months and forecast months. If the model has no history for one, type it in with the source.
   - Peers: `../../shared/peers.md`. Leave them blank when the definitions don't match.
   - Put a reason already on file in `why`. Never write a private target into it.
   - Add an `accepted` list for minor findings you looked at and chose to keep: `area`, `what`, `max` and `why`. A major can't be accepted. A finding with no reason stays open, and it reopens if it grows past `max`. Accept only what you opened and checked, never to clear the score.
3. **Run it:** `python3 scripts/model_review.py "Model name" out FILES... --sheet LINK --drivers drivers.json`. Formula rules come from the check-formulas skill. If that isn't installed, the Formulas area reads "Not run". Say so.
4. **Check every major before you report it.** Open the formula, read the row, and confirm it's real. If it's a false alarm, leave it out and fix the script.
   **Check every assumption flag at its source too.** A *Stretch* or *Mixed* reading is a question, not a finding. For each one:
   - Pull the raw records (CRM, ledger, payroll) for the same definition and dates. If you can't reach them, say "not checked at the source."
   - Split the number by what drives it: customer origin, lane, deal type, team, month. One blended rate can hide two businesses.
   - Take out what's already closed, and anything booked once.
   - Look one step upstream. A rate can look fine while the volume it multiplies has dropped.
   - Compare each piece with the plan as well as with last year. They can point at different teams.
   - Say which flags hold, which clear, and what the flags missed.
   - For the monthly read on pacing, use the review-drivers skill.
5. **Read for judgment.** The script can't do these, so do them yourself on the summary and driver tabs:
   - Could someone new follow it, or its owner in three months?
   - Does each driver match how the business behaves?
   - Is a SaaS metric calculated the standard way? Compare it with CFO Navigator's `metric_definition`, and name the version used.
   - Does any label use "bookings" or "FTE" without saying which kind?
   - Do the layout and chart cards hold, where the project has them?
   - Is there detail that moves nothing? Run test-drivers. Drivers with little or no effect are where a model can get simpler.
6. **Check the formatting** with the check-formatting skill, and look at the charts the way it describes. If it isn't installed, say so.
7. **Deliver.** Publish `out/review.html` as a private page, or send the file. In the reply: the verdict, the scorecard, the majors in plain words, and one question about what to fix first.
8. **Fix only on a yes,** one at a time, then run it again and show what moved.

## Verdicts

| Verdict | Means |
|---|---|
| Elegant | Nothing major, nothing accepted, four minor items or fewer, and every area was checked |
| Sound, reasons on file | Nothing major, and every minor item was accepted with a reason |
| Sound, with cleanup | Nothing major |
| Needs work | At least one major |

## What each area checks

- **Flow:** data runs one way (data, drivers, builds, summaries, exports), and every tab is read by something.
- **Breakage:** error cells, broken references and missing tabs. An intentional #N/A on a chart tab is fine.
- **Checks:** the model's own check rows read 0. One that doesn't, with a note beside it, is minor.
- **Formulas:** plain, short, consistent across the row, and safe in Excel.
- **Drivers:** every typed input drives something.
- **Labels:** no cell addresses, no all caps.
- **Assumptions:** the plan beside the last 12 months, the year before, the last 3 months, the same 3 months last year, and peers. *In line* is within 10% (or 2 points). *Stretch* is better than history. *Cautious* is worse. *Mixed* means the year looks fine but the plan starts well ahead of the last 3 months.
- **Charts:** bars start at zero, one axis, four series or fewer, a legend at the bottom when there's more than one series (never a color name as the key), enough contrast, alt text, and no two charts telling the same story. It reads settings, not pictures. From an .xlsx, charts aren't read: look at them.

A tab's layer comes from the first word of its name. In a file with other names, check the map's layers before trusting Flow.

## What it can't see

The script can't tell whether an assumption is right (only whether history and peers support it), whether actuals agree with the books or the CRM (step 4 does that), or how a chart looks on a screen. Say what you checked by hand and what you didn't.
