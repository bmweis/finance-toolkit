#!/usr/bin/env python3
"""Read the approval rules from the contract positions playbook. Holds no rules itself.

Usage: python3 read_rules.py PLAYBOOK.md > rules.json
  PLAYBOOK.md = contract-positions-playbook.md as read this run (Projects project_read,
  saved to a file). Parses the table under the heading that contains
  "Approval rules for priced options", plus its "Gap rates:" and
  "One-year renewal aim:" lines. Rows with an approver become rules; rows with "—" become notes.
  Also reads the "Choices the requester makes" table in the same section into "choices":
  the builder asks each one whose "Ask when" applies, with its options.
Exits with an error if the section or table is missing: then stop and tell the project owner.
"""
import json, re, sys


def main():
    text = open(sys.argv[1]).read()
    m = re.search(r"^##+ .*Approval rules for priced options.*$", text, flags=re.M)
    if not m:
        raise SystemExit("No 'Approval rules for priced options' section in the playbook.")
    nxt = re.search(r"^## ", text[m.end():], flags=re.M)
    sec = text[m.end(): m.end() + (nxt.start() if nxt else len(text))]
    blocks, cur = [], []
    for l in sec.splitlines():
        if l.startswith("|"):
            cur.append(l)
        elif cur:
            blocks.append(cur); cur = []
    if cur:
        blocks.append(cur)
    def parse(block):
        head = [c.strip().lower() for c in block[0].strip("|").split("|")]
        out_rows = []
        for r in block[2:]:
            cells = [c.strip() for c in r.strip().strip("|").split("|")]
            if len(cells) != len(head):
                raise SystemExit(f"Row has {len(cells)} cells, header has {len(head)}: {r}")
            out_rows.append(dict(zip(head, cells)))
        return head, out_rows
    out = {"source": sys.argv[1], "rules": [], "notes": [], "choices": []}
    found_rules = False
    for b in blocks:
        head, rows = parse(b)
        if {"id", "rule", "when", "approver", "status", "says"} <= set(head):
            found_rules = True
            for row in rows:
                appr = row["approver"]
                item = {"id": row["id"], "name": row["rule"], "when": row["when"], "status": row["status"], "say": row["says"]}
                if appr in ("—", "-", ""):
                    out["notes"].append(item)
                else:
                    item["approvers"] = [a.strip() for a in re.split(r"\bor\b|\band\b|,", appr) if a.strip()]
                    item["any_of"] = " or " in appr
                    out["rules"].append(item)
        elif {"id", "choice", "ask when", "options"} <= set(head):
            for row in rows:
                out["choices"].append({"id": row["id"], "choice": row["choice"], "ask_when": row["ask when"],
                                       "options": [o.strip() for o in row["options"].split(" / ")],
                                       "standard": row.get("standard", "")})
    if not found_rules:
        raise SystemExit("Approval rules table not found (header: ID | Rule | When | Approver | Status | Says).")
    g = re.search(r"Gap rates:\s*([^.\n]+)", sec)
    a = re.search(r"One-year renewal aim:\s*([\d.]+)%", sec)
    if not g or not a:
        raise SystemExit("Missing 'Gap rates:' or 'One-year renewal aim:' line under the table.")
    out["gap_rates"] = [float(x) for x in re.findall(r"([\d.]+)%", g.group(1))]
    out["aim_pct"] = float(a.group(1))
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
