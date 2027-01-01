---
name: review-drivers
description: 'One-page read on a model''s drivers after each monthly roll: how we did, how we are pacing, and which drivers may need to change. Use for "driver assessment", "how are we pacing", "how did last month land against forecast", "which drivers need adjusting", or as the last step of a roll-forward.'
---

# Review drivers

One page that answers three questions after every roll: how did we do, how are we pacing, and which drivers might need to change. It recommends. The owner decides, and nothing in the model changes here.

For a full audit use review-model. For a finished plan use test-plan.

## Steps

1. **Save the forecast first.** Copy the closed month's forecast for each driver before actuals are typed over it. Once it's gone, the comparison is gone.
2. **Pull actuals from the source** (CRM, ledger, payroll) with the same definition the model uses. If you can't reach a source, say "not checked at the source."
3. **Pick 6 to 10 drivers** from the top of the latest test-drivers ranking. If there isn't one, pick those that move ending ARR, EBITDA and cash. Always include each step of the sales funnel, because a miss shows up there months before it reaches ARR.
4. **Run `scripts/pace.py`.** Format: the top of the script. It marks a month short, and flags two in a row.
   - One short month is a note.
   - Two in a row is a decision: recalibrate the driver, or change the strategy behind it.
   - A month that's still open isn't a miss. Say what it needs by the last day.
5. **Split anything that missed** by lane, team, product or customer type. Two teams can miss in different months and look like one trend.
6. **Look ahead.** Compare the last six months' pace with what the plan needs each month. If it holds, what does it cost in wins, ARR or cash? Show the math in one line and call it simple math.
7. **Write the page** in the format below. Then log forecast and actual in the project's pacing log.

## The page

One page when printed. Check the page count before you send it. No charts unless asked.

1. **Bottom line.** Two or three sentences: how it landed, and the one concern.
2. **How we did.** One table: driver, then forecast / actual for each month. Six rows at most.
3. **How we're pacing.** What the plan needs a month, what we've been doing, and what the gap is worth.
4. **Drivers,** as short bullets:
   - **Decide:** two short months, or the plan needs something history has never shown. End it with the question.
   - **Watch:** one short month, or a small sample.
   - **Hold:** the evidence supports it.
5. **Not covered, and sources.** One line.

If it runs long, cut rows and words before you shrink anything.

## Rules

- Never recommend a change just to hit a target. A driver moves because the evidence moved.
- Counts are whole numbers on both sides.
- Give a range when the sample is small, and say how small.
- Good news gets the same test. A month that beat forecast on one large deal isn't a trend.
- Say when a miss is timing and when it isn't.
- One document, updated in place each month. The history lives in the pacing log.
