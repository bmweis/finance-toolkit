---
name: deal-desk-price-proration
description: "Prorates an annual price for an add-on that covers part of a customer's current term, using exact inclusive day counts. Use for \"prorate this\", \"what's the stub price\", or any mid-term add-on charge."
---

# Price proration

Revenue is earned daily, so this counts real days. The rule is in `contract-positions-playbook.md` section 1. This skill does the math.

## Inputs, all as dates
1. Annual price
2. Current term start and end
3. Add-on start and end

Ask for anything missing, one question at a time. If someone offers a day count instead of dates, ask for the dates.

## Method
- Days = end − start + 1.
- Prorated amount = annual price × add-on days ÷ term days, rounded to the cent.
- Run `python3 references/prorate.py PRICE TERM_START TERM_END ADDON_START ADDON_END` (YYYY-MM-DD). Never do date math by hand.

## Stop and ask when
- The add-on starts or ends outside the term.
- The term is one day short of a full year. That's usually a typo in the contract. Show the amount both ways.
- The term is more than a year, or the price changes partway through.

## Answer
Lead with the amount. Then the price, both date ranges with day counts, the formula and the amount not charged. Add one line on whether February 29 was counted.
