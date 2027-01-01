# How we build

What we learned building models, skills and docs with Claude. **These are lessons, not the rules.** The rules live in `model-standard.md`, `chart-standard.md` and the skills. If a lesson and a rule disagree, the rule wins.

## The loop

```mermaid
flowchart LR
  A[Agree on the change] --> B[Archive the file]
  B --> C[Make one change]
  C --> D{Every check reads 0?}
  D -- No --> C
  D -- Yes --> E[Update the Google Doc]
  E --> F[Log one line]
  F --> G[Close the build doc]
```

*Every change runs the same loop. The last three boxes are the ones that get skipped.*

## Lessons from the models

- **One home per number.** If two tabs show the same line, one calculates it and the other links to it. Two calculations will drift.
- **Drivers, not targets.** The model never gets solved to a number. A delta row shows the gap to plan.
- **Find by label, never by address.** Rows move. An address in a doc is a hint.
- **Scan before you rename or delete.** Look for every formula that reads the label or the row. A renamed label can break a lookup with no error showing.
- **Checks that can fail.** A check that's true by construction catches nothing. Nudge a driver in a scratch copy and watch the check move.
- **Actuals and forecast on the same definitions.** Otherwise the comparison isn't one.
- **No plugs.** A miss gets a name or it stays visible.
- **Type a value only in an input.** Summary tabs read. They never hold a typed number.
- **Reset before you reuse.** Moved and inserted cells bring old fills, formats and color rules with them. Clear the spot first, set the format on purpose, then check it.
- **Look at the picture.** A chart's settings can read right and draw wrong. Open it after every change.
- **A fill can erase history.** Before filling a formula across, check the closed months for typed actuals.
- **Ask what a line already includes.** Subtracting known losses from a renewal book that already leaves them out counts them twice. Every total still ties.

## Lessons from working with Claude

- **Say what a rule is based on.** Claude checks a rule against its source document before building it. An invented rule costs more trust than a missing feature.
- **Preview before a write that's hard to undo.** Old value, new value, effect.
- **One question at a time.** The most expensive guess gets asked first.
- **Long builds get one handoff doc,** updated in place. Not one per sitting.
- **A finished build isn't finished** until its docs are current and its temporary files are gone.

## Skills and plugins

Three questions decide where something goes.

```mermaid
flowchart TD
  A{Does it change often?} -- Yes --> B[Project doc]
  A -- No --> C{Is it a step or a method?}
  C -- Yes --> D[Skill]
  C -- No --> E[Google Doc]
  D --> F{Do several skills serve the same file?}
  F -- Yes --> G[One plugin per file family]
  F -- No --> H[Standalone skill]
```

*Changing things live in docs. Doing lives in skills. Explaining lives in Google Docs.*

- **One job per skill.** Each one owns its steps, checks, report and rules.
- **Under 3,000 words.** Longer stable material goes in a references folder.
- **No names, addresses, file IDs or pay figures in a skill.** Skills name roles and labels. A project doc maps them.
- **One plugin, one Google Doc.** Each plugin answers to a single team-facing doc.
- **Move, don't drop.** Before rewriting a skill, copy every address and ID it holds into a project doc, then check that none went missing.
- **Turn off the standalone copies** once a plugin is installed, so two versions never run.

## Project docs

| Kind | How many | Rule |
|---|---|---|
| Open items | One | Only what's open. Delete a line when it's done |
| Decisions | One | The rule, the date, the reason in a few words. Replace a line when the rule changes |
| Change log | One per file family | One line per change, newest first |
| Maps and methods | One per subject | No date in the name |
| Build doc | One per active build | Dated. Folded and deleted when the build closes |

**The rule that prevents clutter:** a change gets a line in the log, not a doc of its own.

## Closing a build

1. Move open work to open items.
2. Move rules to decisions.
3. Move methods and maps to their subject doc.
4. Write one line in the change log.
5. List the build doc for deletion, and ask.
