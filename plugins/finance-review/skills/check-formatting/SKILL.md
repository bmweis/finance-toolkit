---
name: check-formatting
description: 'Use when moving, inserting, deleting or writing over cells, rows, columns or charts in a spreadsheet model, and again after. Clears leftover formatting first, then checks formats and looks at the charts. Use for "check the formatting", "why is this cell shaded", "do these two files match", "clean up the conditional formatting".'
---

# Check formatting

Moved and inserted cells bring old formatting with them: a stray fill, a wrong number format, a color rule that now covers the wrong rows. This clears it before you write and proves it's gone after.

## Before you write

1. **Save a "before" copy** of the ranges you'll touch (`get_spreadsheet`: title, startRow, startColumn, userEnteredValue, formattedValue, userEnteredFormat, conditionalFormats, charts).
2. **Reset the target.** Any cell, row or column you insert, move into or reuse starts clean: clear its fill, font, borders, number format, dropdown and row height. In Sheets, `repeatCell` with an empty `userEnteredFormat` does the format part.
3. **Then set the format on purpose.** Copy it from the matching row of the same block, never from whatever sits next door.
4. **Reset what you leave behind.** A vacated cell keeps its fill, dropdown and color rules until you clear them.
5. **Check the color rules.** An insert stretches the rule beside it, and a move carries rules along. After a big re-layout, delete the tab's rules and add them back at the final addresses.

## After you write

1. **Run the script** on a fresh read: `python3 scripts/format_check.py after.json --before before.json --rows "Tab!12:40"`.
   - An Excel file works too: pass the .xlsx.
   - Add `effectiveValue` to a Sheets read and it also lists counts (leads, deals, customers, HC) that aren't whole numbers.
   - For two copies that should match, such as a model and its working copy, add `--twin other.json --values`.
2. **Fix every FAIL.** Look at each REVIEW: fix it, or say in one line why it stays.
3. **Look at the charts.** Settings can read right and still draw wrong. See below.
4. **Say what you checked:** the cells, the charts, and anything left.

## Look at the charts

1. Copy the chart tab into a temporary file.
2. The copy loses its links to other tabs, so paste in the live values. Keep #N/A where the model has it.
3. Export the file to PDF, turn the pages into pictures, and look at each chart.
4. Ask of each one: is there a legend, are the colors right, can you tell actual from forecast, and does the headline match the picture?
5. Trash the temporary file.

**Known traps in Sheets:**
- When an old chart had bars shaded by hand, the first save of new settings can drop a series color without an error. Read the settings back. If a color is missing, send them again.
- A read taken right after a write can come back missing a series. Read it once more before you call it broken.

## What it can't do

It finds formatting that breaks its row or the color code. It can't tell whether a consistent format is the one you wanted. The house colors are set at the top of the script.
