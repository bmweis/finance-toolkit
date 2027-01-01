#!/usr/bin/env python3
"""Compare the customer's version of a document with our baseline, clause by clause.

  python3 paper_diff.py baseline.txt customer.txt [--json] [--context N]

Use it when there are no tracked changes to read: a returned PDF, a clean .docx, a re-issued
draft, or a refreshed security appendix against the signed one. Get plain text first:
  Google Doc  -> the builder's doctext.py on a saved read_doc (or Drive read_file_content)
  .docx       -> pandoc -t plain --wrap=none file.docx -o file.txt
  PDF         -> pdftotext -layout file.pdf file.txt (scans: render the pages and OCR first)

Ignores what isn't a wording change: line wraps, hyphenation, whitespace, curly vs straight
quotes, dash styles,
page numbers, repeated headers and footers. Reports, in document order:
  CHANGED  the baseline clause and the customer's, with [-removed-] {+added+} word marks
  REORDERED same words in a new order (usually a table read differently; listed last)
  ADDED    clauses only in the customer's version
  REMOVED  clauses only in the baseline
each under the nearest clause number or heading. Mechanics only: it finds changes, it doesn't
judge them.
"""
import difflib
import json
import re
import sys
from collections import Counter

NUM_RE = re.compile(r"^\s*((?:Section\s+)?\d+(?:\.\d+)*[.)]?|[A-Z]\.|\([a-z]\)|Exhibit\s+[A-Z]|Appendix\s+[A-Z]|Schedule\s+\d+)\s")


def norm(s):
    s = s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    s = s.replace("\u2013", "-").replace("\u2014", "-").replace("\u00a0", " ")
    s = re.sub(r"\[(HEADER|FOOTER)\]", " ", s)  # doctext.py markers
    s = re.sub(r"[*_#>|]+", " ", s)  # markdown and table punctuation, blanks
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"(?<=[A-Za-z])- (?=[A-Za-z])", "-", s)  # "third- party" from a PDF line break


SENT_RE = re.compile(r'(?<=[.;])\s+(?=["(\[A-Z0-9])')
# A line with money, a date or a percentage is never a running header, however often its shape repeats.
FIGURE_RE = re.compile(r"[$€£]\s?\d|\d{1,3}(?:,\d{3})+|\d{1,2}/\d{1,2}/\d{2,4}|\d\s?%")
SKIP_RE = re.compile(r"^(\[(HEADER|FOOTER)\].*|=+\s*TAB\b.*|TAB Tab \d+|(page\s*)?\d+(\s*of\s*\d+)?)$", re.I)


def units(text, dropped=None):
    """Clauses and sentences, independent of how lines were wrapped.

    PDFs wrap a paragraph across lines and hyphenate words; Google Docs and .docx keep a
    paragraph on one line. Join soft-wrapped lines back into paragraphs, then split every
    paragraph into sentences, so both sides are compared on the same units.
    """
    # running headers and footers ("Page 3 of 26 Company - Confidential"): short lines
    # that repeat once digits are masked; drop them before joining wrapped lines
    lines = [norm(r) for r in text.splitlines()]
    shape = Counter(re.sub(r"\d+", "#", l) for l in lines if l and len(l) < 80)
    paras, cur, last = [], "", ""
    for line in lines:
        if line and len(line) < 80 and shape[re.sub(r"\d+", "#", line)] >= 3 and re.search(r"\d", line) and not FIGURE_RE.search(line):
            if dropped is not None:
                dropped.add(re.sub(r"\d+", "#", line))
            continue
        if not line or (SKIP_RE.match(line) and len(line) < 120):
            if cur:
                paras.append(cur)
            cur, last = "", ""
            continue
        if not cur:
            cur = line
        elif last.endswith("-") and line[:1].islower():
            cur = cur + line
        elif (last.endswith((".", ":", ";", "?", "!")) or NUM_RE.match(line)
              or (len(last) < 60 and not last.endswith((",", "and", "or", "the", "of")))):
            paras.append(cur)
            cur = line
        else:
            cur = cur + " " + line
        last = line
    if cur:
        paras.append(cur)
    out = []
    for p in paras:
        pending = ""
        for sent in SENT_RE.split(p):
            sent = sent.strip()
            if re.fullmatch(r"(Section\s+)?\d+(\.\d+)*\.?|[A-Z]\.|\([a-z0-9]+\)", sent):
                pending = (pending + " " + sent).strip()  # a clause number belongs to its text
                continue
            if pending:
                sent, pending = pending + " " + sent, ""
            if sent and not (SKIP_RE.match(sent) and len(sent) < 120):
                out.append(sent)
        if pending:
            out.append(pending)
    c = Counter(out)
    keep = lambda u: c[u] < 3 or len(u) > 120 or FIGURE_RE.search(u)
    if dropped is not None:
        dropped.update(u for u in out if not keep(u))
    return [u for u in out if keep(u)]  # the rest are running headers and footers


def word_marks(a, b):
    aw, bw = a.split(" "), b.split(" ")
    sm = difflib.SequenceMatcher(None, aw, bw, autojunk=False)
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            out.append(" ".join(aw[i1:i2]))
        if op in ("delete", "replace"):
            out.append("[-%s-]" % " ".join(aw[i1:i2]))
        if op in ("insert", "replace"):
            out.append("{+%s+}" % " ".join(bw[j1:j2]))
    return " ".join(x for x in out if x)


CLAUSE_RE = re.compile(r"^\s*((?:Section\s+)?\d+(?:\.\d+)*\.?|Exhibit\s+[A-Z]|Appendix\s+[A-Z]|Schedule\s+\d+)\s+\S")


def section_of(units_, i):
    """Nearest numbered clause or exhibit at or above unit i (sub-items like (c) are skipped)."""
    for k in range(min(i, len(units_) - 1), -1, -1):
        u = units_[k]
        if CLAUSE_RE.match(u) or (len(u) < 60 and u.isupper() and not u.startswith("(")):
            return u[:90]
    return ""


def diff(base, cust, dropped=None):
    A, B = units(base, dropped), units(cust, dropped)
    sm = difflib.SequenceMatcher(None, [u.lower() for u in A], [u.lower() for u in B], autojunk=False)
    items = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        a_txt, b_txt = " ".join(A[i1:i2]), " ".join(B[j1:j2])
        # the same words split, merged or re-hyphenated differently is reflow, not a change
        if re.sub(r"[\s\-\u00ad]+", "", a_txt.lower()) == re.sub(r"[\s\-\u00ad]+", "", b_txt.lower()):
            continue
        kind = "ADDED" if not a_txt else "REMOVED" if not b_txt else "CHANGED"
        if kind == "CHANGED" and sorted(a_txt.lower().split()) == sorted(b_txt.lower().split()):
            kind = "REORDERED"  # same words, new order: usually a table or columns read differently
        sec = section_of(B, j1) if b_txt else section_of(A, i1)
        items.append({"kind": kind, "section": sec, "baseline": a_txt, "customer": b_txt,
                      "marks": word_marks(a_txt, b_txt) if kind == "CHANGED"
                      else ("{+%s+}" % b_txt if kind == "ADDED" else "[-%s-]" % a_txt)})
    return items, len(A), len(B)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        raise SystemExit(__doc__)
    dropped = set()
    items, na, nb = diff(open(args[0], encoding="utf-8", errors="replace").read(),
                         open(args[1], encoding="utf-8", errors="replace").read(), dropped)
    if "--json" in sys.argv:
        print(json.dumps(items, indent=1))
        return
    c = Counter(i["kind"] for i in items)
    print("Baseline %d clauses, customer %d. %d changed, %d added, %d removed.\n"
          % (na, nb, c["CHANGED"], c["ADDED"], c["REMOVED"]))
    items = [i for i in items if i["kind"] != "REORDERED"] + [i for i in items if i["kind"] == "REORDERED"]
    if c["REORDERED"]:
        print("%d REORDERED block(s) at the end: same words in a new order, usually a table or "
              "columns read differently. Check them against the PDF before treating them as edits.\n"
              % c["REORDERED"])
    if dropped:
        print("Not compared, because they repeat like headers or footers. Check none of these is real text:\n    %s\n"
              % "\n    ".join(sorted(dropped)))
    for n, i in enumerate(items, 1):
        print("[%d] %s · %s" % (n, i["kind"], i["section"] or "(before the first clause number)"))
        print("    %s\n" % i["marks"])


if __name__ == "__main__":
    main()
