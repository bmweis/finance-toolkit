# Sales pipeline dashboard

One list of deals, three views: what closed, whether the pipeline covers the plan, and what moved this week. Every name and number is made up.

## What's here

| File | What it does |
|---|---|
| `sales-pipeline-dashboard.html` | The page: Highlights, Snapshot and Movements |
| `sales-pipeline.xlsx` | The workbook it reads: settings, plan, team and deals |

## Use it with your deals

```mermaid
flowchart LR
  A[Export deals from your CRM] --> B[Paste into Deals]
  B --> C{Checks read 0?}
  C -- No --> B
  C -- Yes --> D[Save as .xlsx]
  D --> E[Press Load your deals]
```

*Same export, same paste, every week.*

1. Fill in Settings, Plan and Team once.
2. Paste this year's and last year's deals. Last year drives the comparison.
3. Match your deal types to the five on the list: New logo, Cross-sell, Upsell, Renewal and Churn.
4. Fill "Close date a week ago" from last week's copy to see what slipped.

The file is read in your browser and sent nowhere.

## What the numbers mean

- **Closed won:** new business, upsell and price increases. A renewal counts only its change.
- **Coverage:** open pipeline over what's left to close. The target is yours to set.
- **Forecast:** closed won plus Commit.

## Make it yours

Ask Claude to change the page: "Use our stage names," "add a view by region," "match our colors." Give it both files, and ask it to check that the page still matches the Summary tab.

Up to 999 deals. Calendar years only.
