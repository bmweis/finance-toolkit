# Contributing

Found something broken, or a better way to do it? Open an issue. Say what you asked, what you got and what you expected.

## Before you share anything

**Never post real numbers, names or contracts.** Make a small made-up example that shows the same problem. Issues are public, and so is their history.

## Sending a change

1. Keep it to one thing.
2. If you change a plugin or a skill, raise the version in its `plugin.json`, then run `python3 tools/build.py`.
3. For the deal desk, also run `python3 projects/virtual-deal-desk/tools/kit.py check`.
4. For the commission calculator, change the workbook and the page together. Every line on Checks reads 0, and the page shows no warning when you load the workbook.
5. Say how you tested it.

I read everything. I don't promise a turnaround, because I have a day job.
