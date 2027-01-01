# finance-review

Eleven small skills in four families, one job each. Nothing in here is specific to one company. Ten minutes and a spreadsheet is enough to try it.

## Install it

1. Install it from the toolkit's marketplace, or upload `finance-review.plugin` from its `downloads` folder. The toolkit's README has the steps for both.
2. Start with **"Which drivers matter in this model?"** and attach a spreadsheet.

**Can't install plugins?** Paste the text of any `skills/<name>/SKILL.md` into a chat. The skills with a script need Claude to be able to run code.

## What's in it

| Skill | Ask it | You get |
|---|---|---|
| **Check:** before and after an edit | | |
| check-formulas | Runs around any formula write | Pass or fail by rule |
| check-formatting | "Check the formatting" | Leftover fills, broken color rules, charts that draw wrong |
| **Review:** what do we have? | | |
| review-model | "Review this model" | A clickable map, a scorecard and what to fix |
| review-drivers | "How are we pacing?" | One page after each monthly roll |
| review-changes | "What changed?" | Each move, the kind of change, and whether the reason is on file |
| **Test:** would it hold? | | |
| test-drivers | "Which drivers matter?" | Every driver ranked by impact, and what you could simplify |
| test-target | "What do you need to believe?" | The few beliefs, how often each has happened, and the last date to start |
| test-plan | "Would you sign this budget?" | Six checks, cash first |
| test-decision | "Is this worth doing?" | Do it, change its shape, or stop |
| **Prep:** get ready | | |
| prep-board | "Prep me for the board" | What moved since last time, the questions and the answers |
| prep-budgets | "Build the budget pages" | A page for each leader, and a review of what comes back |

## How they fit together

```mermaid
flowchart LR
  A[test-drivers<br>which few matter] --> B[test-target<br>what you need to believe]
  B --> C[test-plan<br>would you sign it]
  C --> D[prep-board]
  A --> E[review-drivers<br>every month]
  E --> B
```

*Rank the drivers once, then argue about the few that matter.*

## Good to know

- **Read-only.** No skill edits a model, a plan or a deck.
- **test-drivers needs LibreOffice** where Claude runs code. It tests a copy.
- **Peer numbers need CFO Navigator.** That's the benchmark library behind [bmweis.com](https://bmweis.com), and Brian gives out access one person at a time. Everything else works without it, and the peer tests read "Not run." The rules for peer numbers live once, in `shared/peers.md`.

## Credits

The methods and wording are Brian Weisberg's, with ideas from people worth reading:

- **CJ Gustafson**, Mostly Metrics, *The Annual Planning Bible*: baselines by type of cost, ceilings in place of increases, naming what stops first, and a plan on one page by quarter.
- **OnlyCFO** on board approval: no surprises, and a few assumptions drive most of a model.
- **Hemrock** on model building: keep inputs apart from math.

The premortem in `test-decision` comes from a 2007 *Harvard Business Review* article by Gary Klein.
