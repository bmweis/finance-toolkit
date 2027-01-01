---
name: housekeeping
description: "Keeps the deal desk's docs, skills and people-facing guide clean: decided items move home, finished work goes, stale facts and duplicate rules get found. Use for \"clean up the project\", \"what's stale\", or after the monthly audit."
---

# Housekeeping

Anyone should be able to open any doc and trust it.

## Step 1: Inventory
Read every project doc, every skill and its references, the people-facing guide, and the channel since the last run.

## Step 2: Empty open-items
- Decided: move the ruling to its home and delete the line.
- Done: one line in the change log, then delete.
- Open: keep it under who it's waiting on.

## Step 3: Look for drift
- The same rule in two places. Keep its home and point the other one at it.
- Copies kept on purpose. Compare every row of "Copies to keep in sync" in `context-links.md` with its home. Add a row for any new one.
- A doc over about 80,000 characters. Claude can't read it in one pass and may miss the end. Split it by subject and keep the section numbers.
- An older ruling that contradicts a newer one.
- "Done" that isn't. Open the template or setting and check.
- Numbers and lists copied into skills.
- Old names, old counts, dead links, people's names.

## Step 4: Make it readable
- Headings for anything someone might scan for.
- Sections of 3 to 5 sentences, or a short list.
- One idea per bullet: rule, reason, example.
- Split without rewording. Never renumber.

## Step 5: Show, then fix
If a skill changes, raise the plugin's version and rebuild it.

Group findings as fix now, needs a ruling, and ready to delete. Edit on the owner's go-ahead with exact matches, then read each change back.

## Step 6: Delete only on a yes
Say what each file is and where its content went. A yes from last time doesn't carry over.
