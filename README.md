# Finance toolkit

Working finance tools, built with Claude, for people who own the numbers. Check a model, build one, pay commissions people can follow, run a pipeline review, and review a contract before it goes out.

Every name, customer and number in here is made up. Swap in yours.

## Start with your question

| You're asking | Open |
|---|---|
| Is this model any good? Which drivers matter? | [finance-review](plugins/finance-review) |
| Can you build me a model, or take over the one I have? | [financial-model-builder](projects/financial-model-builder) |
| How do I show people what drives the forecast? | [financial-model-explorer](pages/financial-model-explorer) |
| What do we owe the sales team, and why? | [commission-calculator](pages/commission-calculator) |
| What closed, what moved, and is there enough pipeline? | [sales-pipeline-dashboard](pages/sales-pipeline-dashboard) |
| Is this contract safe to send? | [virtual-deal-desk](projects/virtual-deal-desk) |

## Try one in two minutes

1. Download [financial-model-explorer.html](pages/financial-model-explorer/financial-model-explorer.html) and open it.
2. Click any number. It shows how the number works, what feeds it and who owns it.
3. Like it? Fill in the workbook next to it and press **Load your model**.

The three pages run in your browser. What you load stays on your computer.

## Install

Three of these are Claude plugins: `finance-review`, `financial-model-builder` and `deal-desk`.

**In the Claude app**

1. Open **Customize**, then **Plugins**, then **Add**.
2. Choose **Add marketplace** and type `bmweis/finance-toolkit`.
3. Pick the plugins you want.

**In Claude Code**

```
/plugin marketplace add bmweis/finance-toolkit
/plugin install finance-review@finance-toolkit
```

**Can't install plugins?** Some work accounts turn them off. Upload a file from [downloads](downloads) if yours allows that, or open any `SKILL.md` and paste its text into a chat.

## What's where

| Folder | What it holds |
|---|---|
| `plugins` | The skills, readable. Start here if you want to see how they work |
| `projects` | Instructions, standards and templates for a Claude Project |
| `pages` | Three pages, each with its workbook |
| `downloads` | The plugins, packaged to upload |

## Sample and remix

Every sample here is already cleared. Take one, flip it, make it yours. Then [open an issue](https://github.com/bmweis/finance-toolkit/issues/new) and show me what you made. [Made-up numbers only](CONTRIBUTING.md), please.

## What it won't do

- **Decide for you.** It reads, drafts and checks. A person approves.
- **Look up your peers by itself.** The peer-number tests in finance-review use CFO Navigator, the benchmark library behind my site. I give out access one person at a time. Without it, those tests read "Not run" and the rest still works.
- **Stand in for your lawyer, auditor or tax advisor.** Have them look before you rely on it.

## Credits

Ideas here come from people worth reading: CJ Gustafson at Mostly Metrics, OnlyCFO, and Taylor Davidson at Hemrock on keeping inputs apart from math. The details are in each folder.

The pages use [Figtree and IBM Plex Sans](licenses), both under the SIL Open Font License.

## Who made this

I'm Brian Weisberg, a CFO who builds his own tools. More of my work is at [bmweis.com](https://bmweis.com).

If one of these saves you a weekend, tell someone else who's stuck in a spreadsheet.

Licensed under [Apache 2.0](LICENSE). Use it, change it, share it.
