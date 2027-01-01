#!/usr/bin/env python3
"""Build Google Docs batchUpdate requests for the paperwork builder.

Reads a saved read_doc JSON and prints a JSON list of requests for
the Docs connector batch update. Run one subcommand per batch, apply it, then
re-read the doc before the next batch (indices move).

  python3 docs_ops.py DOC.json fill-table "Service Period Start" ROWS.json
      ROWS.json = [["Platform Yr. 1","01/10/2027","01/09/2028","$53,953"], ...]
      Fills data rows under the header row of the first table whose header
      contains the text, last cell first; deletes leftover data rows (not the
      last "Total" row), and writes the total into the Total row if ROWS.json
      is {"rows": [...], "total": "$173,454"} (Total row's first cell text is
      replaced: "Total Contract Value:  $ ____" -> "Total Contract Value: $X").
  python3 docs_ops.py DOC.json insert-rows "Service Period Start" AFTER_ROW COUNT
      Inserts empty rows (more add-ons than the template has rows). Send alone, re-read, then fill.
  python3 docs_ops.py DOC.json revision
      Prints the revisionId: pass it as writeControl.requiredRevisionId so a batch built on a
      stale read is refused instead of landing in the wrong place.
  python3 docs_ops.py DOC.json delete-rows "Customer Contract Number" ["Client Contract Number" ...]
      Deletes every table row whose first cell contains any of the texts.
  python3 docs_ops.py DOC.json delete-paragraphs "[NOTE:" ["Scheduling Module:" ...]
      Deletes whole paragraphs (body or table cells) that START with any of
      the texts. Use exact line starts from doctext.py output.
      Add "--after ANCHOR" to only match paragraphs after the one starting with ANCHOR
      (module names repeat across Exhibit A blocks).
  python3 docs_ops.py DOC.json delete-block "Scheduling Module:"
      Deletes a module block: that paragraph through the next empty paragraph.
  python3 docs_ops.py DOC.json clear-highlight
      Removes background highlight from the whole body.
"""
import json, sys

def unwrap(obj):
    """Accept a read_doc result in any wrapper the connector saves it in."""
    if isinstance(obj, list):
        obj = obj[0]
    if isinstance(obj, dict) and "text" in obj and isinstance(obj["text"], str):
        obj = json.loads(obj["text"])
    if isinstance(obj, dict) and "content" in obj and isinstance(obj["content"], (dict, str)):
        obj = obj["content"]
        if isinstance(obj, str):
            obj = json.loads(obj)
    if not (isinstance(obj, dict) and ("tabs" in obj or "body" in obj)):
        raise SystemExit("No document found in this read_doc result.")
    return obj



def load(p):
    d = unwrap(json.load(open(p)))
    return d["tabs"][0]["documentTab"]["body"]["content"], d["tabs"][0]["tabProperties"]["tabId"]


def revision(p):
    return unwrap(json.load(open(p))).get("revisionId")


def ptext(par):
    return "".join(e.get("textRun", {}).get("content", "") for e in par.get("elements", []))


def cell_text(cell):
    return "".join(ptext(c["paragraph"]) for c in cell["content"] if "paragraph" in c).strip()


def walk_tables(content):
    for el in content:
        if "table" in el:
            yield el
            for r in el["table"]["tableRows"]:
                for c in r["tableCells"]:
                    yield from walk_tables(c["content"])


def walk_paragraphs(content, in_cell=False):
    """Yield paragraph elements; each gets "_last_in_cell" when it ends a table cell
    (Docs won't delete a cell's final newline, so deletes shift one character back)."""
    for k, el in enumerate(content):
        if "paragraph" in el:
            el["_last_in_cell"] = in_cell and k == len(content) - 1
            yield el
        elif "table" in el:
            for r in el["table"]["tableRows"]:
                for c in r["tableCells"]:
                    yield from walk_paragraphs(c["content"], True)


def para_range(p):
    s, e = p["startIndex"], p["endIndex"]
    return (s - 1, e - 1) if p.get("_last_in_cell") else (s, e)


def fill_table(content, tab, header_text, spec):
    rows = spec["rows"] if isinstance(spec, dict) else spec
    total = spec.get("total") if isinstance(spec, dict) else None
    tbl = next((t for t in walk_tables(content)
                if header_text in " ".join(cell_text(c) for c in t["table"]["tableRows"][0]["tableCells"])), None)
    if not tbl:
        raise SystemExit(f"no table with header containing {header_text!r}")
    trs = tbl["table"]["tableRows"]
    data = trs[1:]
    total_row = data[-1] if data and cell_text(data[-1]["tableCells"][0]).lower().startswith("total") else None
    if total_row:
        data = data[:-1]
    if len(rows) > len(data):
        raise SystemExit(f"table has {len(data)} data rows; need {len(rows)} (insert rows first)")
    reqs = []
    # total row text first (it's lowest in the doc)
    if total_row and total is not None:
        c = total_row["tableCells"][0]
        par = c["content"][0]
        s, e = par["startIndex"], par["endIndex"] - 1
        reqs.append({"deleteContentRange": {"range": {"startIndex": s, "endIndex": e, "tabId": tab}}} if e > s else None)
        reqs.append({"insertText": {"location": {"index": s, "tabId": tab}, "text": f"Total Contract Value: {total}"}})
    # delete leftover rows bottom up
    table_start = tbl["startIndex"]
    for ri in range(len(data), len(rows), -1):
        reqs.append({"deleteTableRow": {"tableCellLocation": {"tableStartLocation": {"index": table_start, "tabId": tab},
                                                              "rowIndex": ri, "columnIndex": 0}}})
    # fill cells last-to-first
    cells = []
    for ri, vals in enumerate(rows):
        for ci, v in enumerate(vals):
            cell = data[ri]["tableCells"][ci]
            par = cell["content"][0]
            existing = cell_text(cell)
            cells.append((par["startIndex"], par["endIndex"] - 1, existing, v))
    for s, e, existing, v in sorted(cells, key=lambda x: -x[0]):
        if existing:
            reqs.append({"deleteContentRange": {"range": {"startIndex": s, "endIndex": e, "tabId": tab}}})
        if v:
            reqs.append({"insertText": {"location": {"index": s, "tabId": tab}, "text": v}})
    # row deletes must run before cell edits above them? No: deletes are below filled rows,
    # and fills go bottom-up, so order = total text, row deletes, fills (all descending).
    return [r for r in reqs if r]


def insert_rows(content, tab, header_text, after_row, count):
    """Insert `count` empty rows below data row `after_row` (1 = first data row) of the table
    whose header contains header_text. Run alone, then re-read before filling the new cells."""
    tbl = next((t for t in walk_tables(content)
                if header_text in " ".join(cell_text(c) for c in t["table"]["tableRows"][0]["tableCells"])), None)
    if not tbl:
        raise SystemExit(f"no table with header containing {header_text!r}")
    return [{"insertTableRow": {"tableCellLocation": {"tableStartLocation": {"index": tbl["startIndex"], "tabId": tab},
                                                      "rowIndex": int(after_row), "columnIndex": 0},
                                "insertBelow": True}} for _ in range(int(count))]


def delete_rows(content, tab, needles):
    reqs = []
    for t in walk_tables(content):
        for ri, r in enumerate(t["table"]["tableRows"]):
            if any(n in cell_text(r["tableCells"][0]) for n in needles):
                reqs.append((t["startIndex"], ri))
    reqs.sort(key=lambda x: (-x[0], -x[1]))
    return [{"deleteTableRow": {"tableCellLocation": {"tableStartLocation": {"index": s, "tabId": tab},
                                                      "rowIndex": ri, "columnIndex": 0}}} for s, ri in reqs]


def delete_paragraphs(content, tab, needles, after=None):
    hits = []
    armed = after is None
    for p in walk_paragraphs(content):
        t = ptext(p["paragraph"]).strip()
        if not armed:
            armed = t.startswith(after)
            continue
        if any(t == n or t.startswith(n) for n in needles):
            hits.append([p["startIndex"], p["endIndex"], p.get("_last_in_cell", False)])
    hits.sort()
    merged = []
    for h in hits:
        if merged and h[0] == merged[-1][1]:
            merged[-1][1], merged[-1][2] = h[1], h[2]
        else:
            merged.append(h)
    hits = [((s - 1, e - 1) if last else (s, e)) for s, e, last in merged]
    hits.sort(key=lambda x: -x[0])
    return [{"deleteContentRange": {"range": {"startIndex": s, "endIndex": e, "tabId": tab}}} for s, e in hits]


def delete_block(content, tab, start_text):
    """Delete the paragraph starting with start_text and every following
    paragraph up to and including the next empty one (a module block)."""
    paras = list(walk_paragraphs(content))
    for i, p in enumerate(paras):
        if ptext(p["paragraph"]).strip().startswith(start_text):
            j = i
            while j + 1 < len(paras) and ptext(paras[j]["paragraph"]).strip():
                j += 1
            s0 = p["startIndex"]
            e0 = paras[j]["endIndex"]
            if paras[j].get("_last_in_cell"):
                s0, e0 = s0 - 1, e0 - 1
            return [{"deleteContentRange": {"range": {"startIndex": s0, "endIndex": e0, "tabId": tab}}}]
    raise SystemExit(f"no paragraph starts with {start_text!r}")


def clear_highlight(content, tab):
    end = content[-1]["endIndex"] - 1
    return [{"updateTextStyle": {"range": {"startIndex": 1, "endIndex": end, "tabId": tab},
                                 "textStyle": {}, "fields": "backgroundColor"}}]


def main():
    content, tab = load(sys.argv[1])
    cmd = sys.argv[2]
    if cmd == "fill-table":
        out = fill_table(content, tab, sys.argv[3], json.load(open(sys.argv[4])))
    elif cmd == "insert-rows":
        out = insert_rows(content, tab, sys.argv[3], sys.argv[4], sys.argv[5])
    elif cmd == "revision":
        print(revision(sys.argv[1])); return
    elif cmd == "delete-rows":
        out = delete_rows(content, tab, sys.argv[3:])
    elif cmd == "delete-paragraphs":
        args = sys.argv[3:]
        after = None
        if "--after" in args:
            k = args.index("--after"); after = args[k + 1]; args = args[:k] + args[k + 2:]
        out = delete_paragraphs(content, tab, args, after)
    elif cmd == "delete-block":
        out = delete_block(content, tab, sys.argv[3])
    elif cmd == "clear-highlight":
        out = clear_highlight(content, tab)
    else:
        raise SystemExit(__doc__)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
