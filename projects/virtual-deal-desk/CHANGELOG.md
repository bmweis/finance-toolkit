# What changed

Newest first. Raise the plugin's version with every change to it, and add a line here.

## 0.4.0
- **Moved into the finance toolkit.** The plugin now lives in `plugins/deal-desk`, and the packages in `downloads`.
- The made-up customer is now a water district, and the lessons read as general advice.
- `kit.py check` compares what's inside the package, so a different zip library no longer fails it.

## 0.3.0
- **Added a list of copies to keep in sync** to `context-links.md`. `housekeeping` compares each copy with its home, and `develop-standards` updates them after a ruling.
- **Added a length limit.** `housekeeping` and `kit.py check` flag any doc too long for Claude to read in one pass.
- Added two lessons: list the copies you keep on purpose, and keep docs short enough to read whole.

## 0.2.0
- **The closed-won check now runs on its own.** Added how to test each rule, the findings and fingerprint formats, and a script that does the comparing.
- **Added a made-up example** with a contract, a redline and a findings sheet, plus the answer for each skill.
- **Fixed: `paper_diff.py` could skip a price change.** It treated three or more similar price rows as a repeating footer. It now keeps any line with money, a date or a percentage, and lists what it ignored.
- **Fixed: `check_draft.py` blocked correct totals** when a one-time fee sat in the price table.
- **Renamed** the proration skill to `deal-desk-price-proration`.
- **Each rule has one home.** Copies in the skills and instructions now point to it.
- **Word files work.** `doctext.py` reads `.docx` as well as Google Docs.
- Tool names are filled in once, in `context-links.md`.
- Added a version for people who can't install plugins, and a check to run before sharing.
- Took the empty folders out of the package.

## 0.1.0
- First version.
