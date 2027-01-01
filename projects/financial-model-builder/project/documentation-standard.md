# Documentation standard

How we write the docs people read, and the files Claude reads.

## Two audiences, two places

| Where | Who reads it | What goes in it |
|---|---|---|
| Google Doc, "How it works" tab | The team | Plain language: what the file is for, how it flows, what can go wrong |
| Google Doc, "Full reference" tab | Claude and whoever maintains the file | Every rule, exact labels, Always and Never lines |
| Project doc | Claude | What changes often: maps, logs, open items, decisions |
| Skill | Claude | The steps, in order, and the stable methods behind them |

If two of them disagree on how a file works, the Google Doc wins. If the live file shows the Google Doc is the stale one, ask before changing either.

## The shape of a section

- **Short.** Three to five sentences at most. Then a break, a list, a table or a picture.
- **One idea.** If a section needs "also," it's probably two sections.
- **Answer first.** The first sentence tells the reader what they came for.
- **Balanced.** Mix short prose with bullets. A page of only bullets is as hard to read as a page of only paragraphs.
- **Bullets stay short.** One or two sentences each. A bullet with six sentences is a section in disguise.

## Headings

- Use real Google Docs heading styles, never bold text posing as a heading. The outline panel is the reader's map.
- H1 is the title. H2 is a section. H3 is a topic inside it. Stop there.
- Sentence case, short enough not to wrap.
- A reader should be able to follow the story from the outline alone.

## Flowcharts

Draw one when any of these is true:

- three or more steps happen in order
- work passes between people or files
- the reader has to make a choice

Rules for the chart:

- **One question per chart.** "Which month does a deal count in?" is a chart. "How ARR works" is four charts.
- **Nine boxes or fewer.** Past that, split it.
- **Boxes start with a verb.** Diamonds hold a yes or no question, and every arrow out of one is labeled.
- **One color per owner or file,** used the same way in every chart in the doc.
- **A caption says what to take away.**
- **Keep the source** (Mermaid or Graphviz) in a project doc, so the next change is an edit and not a redraw.

## Tables, examples and checklists

- A table when the reader compares things on the same points. Never a table for one column of facts.
- A worked example wherever a rule has a number in it. Use round, invented numbers.
- A short "Before you…" checklist ahead of any step that's hard to undo.
- A "How it can go wrong" section near the end. It's usually the most useful one.

## What never goes in

- **Figures that go stale.** Describe the driver and where it lives. Leave the number in the model.
- **Cell, row or column addresses** in anything the team reads. Name the tab and the label.
- **Who said what.** Name the role and the rule. Decisions with names and dates go in the decisions doc.

## Before you publish

- [ ] Can someone new find their answer from the outline?
- [ ] Is any paragraph longer than five sentences?
- [ ] Does every process with three or more steps have a chart?
- [ ] Is every label spelled exactly as it is in the file?
- [ ] Did both tabs change, if the change shows in both?
