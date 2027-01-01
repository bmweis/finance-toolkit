#!/usr/bin/env python3
"""Count what customers asked for and what was agreed, clause by clause.

Usage: python3 tally.py ledger.csv [--holdout]

ledger.csv: one row per contract and clause, including clauses nobody changed.
  contract   short name for the agreement
  set        build | holdout
  segment    the customer type you sampled by
  clause     one consistent name per clause
  asked      yes | no
  outcome    given | partial | held | unknown   (blank when asked = no)

The last column of the output is a prompt for the owner, never a rule. Counts say what
happened. They don't say whether it should have.
"""
import csv, sys
from collections import defaultdict

NEED = {"contract", "set", "segment", "clause", "asked", "outcome"}
OUT = ("given", "partial", "held", "unknown")
THIN = 3  # fewer asks than this can't support a pattern


def main():
    rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
            for r in csv.DictReader(open(sys.argv[1], newline="", encoding="utf-8-sig"))]
    if not rows or NEED - set(rows[0]):
        raise SystemExit("ledger.csv needs the columns: " + ", ".join(sorted(NEED)))
    want = "holdout" if "--holdout" in sys.argv else "build"
    seen, by = set(), defaultdict(list)
    for n, r in enumerate(rows, 2):
        for k in ("set", "asked", "outcome"):
            r[k] = r[k].lower()
        if r["set"] not in ("build", "holdout") or r["asked"] not in ("yes", "no"):
            raise SystemExit(f"Line {n}: set must be build or holdout, asked must be yes or no.")
        if (r["asked"] == "yes") != (r["outcome"] in OUT):
            raise SystemExit(f"Line {n}: an ask needs an outcome ({', '.join(OUT)}); no ask leaves it blank.")
        key = (r["contract"], r["clause"])
        if key in seen:
            raise SystemExit(f"Line {n}: {key} appears twice. Keep one row per contract and clause.")
        seen.add(key)
        if r["set"] == want:
            by[r["clause"]].append(r)
    if not by:
        raise SystemExit(f"No {want} rows.")
    print("| Clause | Read | Asked | Given | Partial | Held | Unknown | Asked by segment | Look at |")
    print("|---|---|---|---|---|---|---|---|---|")
    for clause, rs in sorted(by.items(), key=lambda x: (-sum(r["asked"] == "yes" for r in x[1]), x[0])):
        asks = [r for r in rs if r["asked"] == "yes"]
        c = {o: sum(r["outcome"] == o for r in asks) for o in OUT}
        known = len(asks) - c["unknown"]
        seg = defaultdict(lambda: [0, 0])
        for r in rs:
            seg[r["segment"]][1] += 1
            seg[r["segment"]][0] += r["asked"] == "yes"
        if not asks:
            hint = "Keep the template; nobody pushed"
        elif known < THIN:
            hint = "Too few to call; owner's judgment"
        elif c["held"] == known:
            hint = "Hold; write the reason and a fallback"
        elif c["given"] == known:
            hint = "Change the template?" if len(asks) * 2 >= len(rs) else "Let reps agree?"
        else:
            hint = "Name an approver and a fallback"
        print(f"| {clause} | {len(rs)} | {len(asks)} | " + " | ".join(str(c[o]) for o in OUT) + " | "
              + ", ".join(f"{s} {a}/{t}" for s, (a, t) in sorted(seg.items())) + f" | {hint} |")


if __name__ == "__main__":
    main()
