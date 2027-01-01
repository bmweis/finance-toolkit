# Financial model explorer

An interactive page that shows what drives a financial model. Click any number to see how it works, what feeds it and who owns it. It opens on sample data.

## What's here

| File | What it does |
|---|---|
| `financial-model-explorer.html` | The page. Open it in Chrome, Edge, Safari or Firefox |
| `starter-operating-model.xlsx` | A small sample model the page reads. Every number is made up. Optional |

## Use it with your numbers

```mermaid
flowchart LR
  A[Fill in Drivers and Headcount] --> B{Checks read 0?}
  B -- No --> A
  B -- Yes --> C[Save as .xlsx]
  C --> D[Press Load your model]
```

*The workbook does the math. The page explains it.*

The file is read in your browser and sent nowhere. Close the tab and it's gone.

## Tailor it without code

The **Explorer map** tab in the workbook decides what the page shows.

- **Add a line:** build it on Model, then add a row on Explorer map.
- **Rename a line:** change the label in both places. Keep its key.
- **Remove a line:** delete its row on Explorer map.
- **Change the explanation, owner or section:** edit the row.

Charts look for lines by key. If a key is missing, that chart steps aside and the rest still works.

## Use it with a model you already have

Copy the layout of Drivers, Model and Explorer map into your file, and link the rows to yours. Or give both files to Claude and ask it to map one to the other. Check that the page's yearly totals match your model before you share it.

This is a planning tool, not financial advice.
