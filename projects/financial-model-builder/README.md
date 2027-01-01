# Financial model builder

A Claude Project setup for a finance team. Use it to **run a model you already have** or **build a new one**. It holds instructions, standards and skills, not a model. It's generic. Brian Weisberg built it in the summer of 2026.

## What's here

| File | What it does |
|---|---|
| `project/project-instructions.md` | Paste into your project's instructions |
| `project/model-standard.md` | How models get built, checked and defined |
| `project/model-playbooks.md` | Operating forecast, 13-week cash, sales capacity, acquisitions, debt |
| `project/revenue-forecasting-playbook.md` | Four ways to forecast revenue, and which to pick |
| `project/chart-standard.md`, `project/documentation-standard.md` | How charts and docs should read |
| `project/how-we-build.md` | What we learned doing this with Claude |
| `project/templates` | Open items, decisions, change log, driver log, model map, how-it-works doc |
| `downloads/financial-model-builder.plugin`, at the top of the toolkit | Five skills. The readable copy is in `plugins/financial-model-builder` |

## Set it up

1. Create a project in Claude. Paste `project-instructions.md` and fill in the brackets.
2. Add the other files in `project`, and the blank files in `templates`.
3. Install the plugin, if your plan and organization allow it. If not, each skill also works as a plain document in the project.
4. Pick your path.

```mermaid
flowchart TD
  A{Do you have a model?} -- Yes --> B[Take on the model]
  A -- No --> C[Build a model]
  B --> D[Map it, check it, log what's open]
  C --> E[Agree on the reader, drivers and checks]
  D --> F[Roll it each month]
  E --> F
  F --> G[One-page driver review]
```

*Both paths end in the same monthly rhythm.*

## You already have a model

Ask: **"Take on my operating model. Here's the file."** Claude reads it without changing it. You get a map of the tabs, the drivers that matter, what's broken, and a short list of questions. Your model keeps its layout.

## You're starting new

Ask: **"Build me an operating model. Ask one question at a time."** It starts with the decision the model supports, then drivers, then checks.

## Every month

Ask: **"Roll the model for November."** It ends with one page: how you did, how you're pacing, and which drivers to hold, watch or decide.

## Reviewing and testing

This package builds and runs a model. To check one, rank its drivers, or test a target, plan or decision, add `finance-review`. The two work together.

If you'd like a small sample model to practice on, there's one in [`pages/financial-model-explorer`](../../pages/financial-model-explorer). Every number in it is made up.

This isn't legal, tax or accounting advice.
