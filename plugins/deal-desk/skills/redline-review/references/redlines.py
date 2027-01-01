#!/usr/bin/env python3
"""List every tracked change and comment in a customer's redline.

  python3 redlines.py redline.docx            # Word tracked changes + comments
  python3 redlines.py read_doc.json           # Google Doc suggestions (read_doc saved with
                                              #   suggestionsViewMode SUGGESTIONS_INLINE)
  add --json for machine-readable output

Output, one block per changed paragraph, in document order:
  [n] Section: <nearest heading or clause number>
      before: <paragraph as we sent it>
      after:  <paragraph as the customer wants it>
      marks:  <paragraph with [-deleted-] and {+inserted+}>
      by: <author, date>
Comments follow, each with the text it is anchored to.

Mechanics only: it finds changes, it doesn't judge them.
"""
import json
import re
import sys
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NUM_RE = re.compile(r"^\s*((?:Section\s+)?\d+(?:\.\d+)*[.)]?|[A-Z]\.|\([a-z]\)|Exhibit\s+[A-Z]|Appendix\s+[A-Z])\s")


def tidy(s):
    return re.sub(r"\s+", " ", s).strip()


def heading_of(text, style):
    if style and style.lower().startswith(("heading", "title")):
        return tidy(text)[:90]
    m = NUM_RE.match(text)
    if m:
        return tidy(text)[:90]
    return None


# ---------- Word (.docx) ----------
def docx_changes(path):
    from lxml import etree
    z = zipfile.ZipFile(path)
    doc = etree.fromstring(z.read("word/document.xml"))
    comments = {}
    if "word/comments.xml" in z.namelist():
        cx = etree.fromstring(z.read("word/comments.xml"))
        for c in cx.iter(W + "comment"):
            comments[c.get(W + "id")] = {
                "author": c.get(W + "author", ""), "date": (c.get(W + "date") or "")[:10],
                "text": tidy("".join(t.text or "" for t in c.iter(W + "t"))), "anchor": ""}
    changes, section = [], ""
    open_comments = set()
    body = doc.find(W + "body")
    for p in body.iter(W + "p"):
        style = ""
        ppr = p.find(W + "pPr")
        if ppr is not None and ppr.find(W + "pStyle") is not None:
            style = ppr.find(W + "pStyle").get(W + "val", "")
        before, after, marks, who = [], [], [], set()
        changed = False
        # walk runs in order, tracking whether we're inside w:ins / w:del
        for el in p.iter():
            tag = el.tag
            if tag == W + "commentRangeStart":
                open_comments.add(el.get(W + "id"))
            elif tag == W + "commentRangeEnd":
                open_comments.discard(el.get(W + "id"))
            elif tag in (W + "t", W + "delText", W + "tab"):
                txt = "\t" if tag == W + "tab" else (el.text or "")
                anc = [a for a in el.iterancestors() if a.tag in (W + "ins", W + "del", W + "moveFrom", W + "moveTo")]
                kind = anc[0].tag if anc else None
                if kind in (W + "ins", W + "moveTo"):
                    after.append(txt); marks.append(("ins", txt)); changed = True
                    who.add((anc[0].get(W + "author", ""), (anc[0].get(W + "date") or "")[:10]))
                elif kind in (W + "del", W + "moveFrom") or tag == W + "delText":
                    before.append(txt); marks.append(("del", txt)); changed = True
                    if anc:
                        who.add((anc[0].get(W + "author", ""), (anc[0].get(W + "date") or "")[:10]))
                else:
                    before.append(txt); after.append(txt); marks.append(("same", txt))
                for cid in open_comments:
                    if cid in comments:
                        comments[cid]["anchor"] += txt
        # paragraph-level insert/delete (whole paragraph mark)
        if ppr is not None:
            rpr = ppr.find(W + "rPr")
            if rpr is not None and (rpr.find(W + "ins") is not None or rpr.find(W + "del") is not None):
                changed = True
        a_text = "".join(after)
        h = heading_of(a_text or "".join(before), style)
        if h:
            section = h
        if changed:
            changes.append(_block(section, "".join(before), a_text, marks, who))
    cl = [dict(v, id=k, anchor=tidy(v["anchor"])[:200]) for k, v in comments.items()]
    return changes, cl


def _block(section, before, after, marks, who):
    m, last = [], None
    for kind, txt in marks:
        if kind == last and kind != "same":
            m[-1] = (kind, m[-1][1] + txt)
        else:
            m.append((kind, txt))
        last = kind
    mk = "".join(t if k == "same" else ("[-%s-]" % t if k == "del" else "{+%s+}" % t) for k, t in m)
    return {"section": section, "before": tidy(before), "after": tidy(after), "marks": tidy(mk),
            "by": sorted("%s %s" % w for w in who if any(w))}


# ---------- Google Doc (read_doc JSON) ----------
def unwrap(obj):
    if isinstance(obj, dict) and "content" in obj and isinstance(obj["content"], dict) and "tabs" in obj["content"]:
        return obj["content"]
    if isinstance(obj, dict) and "tabs" in obj:
        return obj
    if isinstance(obj, list):
        for x in obj:
            if isinstance(x, dict) and x.get("type") == "text":
                try:
                    return unwrap(json.loads(x["text"]))
                except Exception:
                    pass
    if isinstance(obj, dict) and "text" in obj:
        return unwrap(json.loads(obj["text"]))
    raise SystemExit("not a read_doc result")


def gdoc_changes(path):
    d = unwrap(json.load(open(path)))
    changes, section = [], ""

    def walk(content):
        nonlocal section
        for el in content:
            if "paragraph" in el:
                p = el["paragraph"]
                style = p.get("paragraphStyle", {}).get("namedStyleType", "")
                before, after, marks, changed = [], [], [], False
                for e in p.get("elements", []):
                    tr = e.get("textRun")
                    if not tr:
                        continue
                    t = tr.get("content", "").replace("\n", "")
                    if tr.get("suggestedInsertionIds"):
                        after.append(t); marks.append(("ins", t)); changed = True
                    elif tr.get("suggestedDeletionIds"):
                        before.append(t); marks.append(("del", t)); changed = True
                    else:
                        before.append(t); after.append(t); marks.append(("same", t))
                a = "".join(after)
                h = heading_of(a or "".join(before), style if style.startswith("HEADING") else "")
                if h:
                    section = h
                if changed:
                    changes.append(_block(section, "".join(before), a, marks, set()))
            elif "table" in el:
                for r in el["table"]["tableRows"]:
                    for c in r["tableCells"]:
                        walk(c["content"])

    for tab in d.get("tabs", []):
        walk(tab["documentTab"]["body"]["content"])
    return changes, []


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    path = args[0]
    changes, comments = docx_changes(path) if path.lower().endswith(".docx") else gdoc_changes(path)
    if "--json" in sys.argv:
        print(json.dumps({"changes": changes, "comments": comments}, indent=1))
        return
    print("%d changed paragraph(s), %d comment(s)\n" % (len(changes), len(comments)))
    for i, c in enumerate(changes, 1):
        print("[%d] Section: %s" % (i, c["section"] or "(before the first heading)"))
        print("    before: %s" % (c["before"] or "(new paragraph)"))
        print("    after:  %s" % (c["after"] or "(deleted)"))
        print("    marks:  %s" % c["marks"])
        if c["by"]:
            print("    by: %s" % "; ".join(c["by"]))
        print()
    for c in comments:
        print("Comment %s (%s %s) on \"%s\": %s" % (c["id"], c["author"], c["date"], c["anchor"], c["text"]))


if __name__ == "__main__":
    main()
