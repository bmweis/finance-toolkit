#!/usr/bin/env python3
"""Check a template or a built draft against standards read from the project this run.

This script holds no contract standards. Every sentence, entity name and limit it checks
comes from check.json, which Claude fills from the project docs on each run
(`SKILL.md`, step 4, says where each value comes from). Text it compares against the
template (Exhibit B, the module list) comes from the live template itself.

Usage:
  python3 doctext.py DOC_JSON > doc.md                  # Docs API read_doc JSON -> text
  python3 check_draft.py --template template.md check.json
  python3 check_draft.py draft.md template.md check.json [draft_read_doc.json]

check.json:
{
  "deal": {"kind": "amendment_addon|amendment_renewal|msa", "customer": "...",
           "title_must_contain": ["..."], "tcv": "173453.50"},
  "standards": {
    "source": "which docs and sections, read on what date",
    "required_sentences": ["..."],           # must appear in the draft, exactly
    "forbidden_sentences": ["..."],          # must not appear
    "entity_name": "...",                    # the contracting entity for this paper
    "other_entity_names": ["..."],           # must not appear on this paper
    "stale_names": ["..."],                  # may appear only right after fka_text's marker
    "fka_text": "...", "fka_required": false,
    "placeholder_patterns": ["..."],         # regexes for unfilled placeholders (deal-desk-playbook section 3)
    "blank_ok_labels": ["..."],              # labels whose line may stay blank until signing (section 3)
    "must_fill_labels": ["..."],             # labels whose line must be filled before it goes out (section 3)
    "required_modules": ["..."],             # modules Exhibit A must list (section 3), unless waived
    "waived_required_modules": ["..."],      # required modules the approver approved leaving out, with the thread
    "max_period_months": 12,
    "price_table_must_have": ["..."],        # column headers the price table must carry
    "approved_extra_modules": [],            # module lines the approver approved beyond the template's list
    "legacy_package": false,                 # true when the requester kept a Legacy Package
    "legacy_heading": "...",                 # the Legacy Package heading, quoted from playbook section 5
    "module_includes": {"<module>": ["<line it includes>"]},   # section 5 "No duplicate add-ons"
    "legacy_addons_heading": "...",          # the Legacy add-ons heading, quoted from section 5
    "template_must_contain": ["..."],        # for --template: what a current template carries
    "template_must_not_contain": ["..."]
  }
}
Optional 4th argument: the draft's read_doc JSON, to catch highlight left on filled text.
Exit code 0 = no BLOCK findings. Prints BLOCK / WARN / OK lines.
"""
import json, re, sys
from datetime import date, timedelta

# No placeholder patterns, blank-line rules or required modules live here: all come from check.json.
NEEDED = ("placeholder_patterns", "blank_ok_labels", "must_fill_labels", "required_modules")


def norm(t):
    return re.sub(r"\s+", " ", t.replace("\u00a0", " ").replace("’", "'")).strip()


def modules(text, keep_blank=False):
    m = re.search(r"\| Modules / Features Included \|(.*)\|", text)
    if not m:
        return []
    items = [norm(x) for x in m.group(1).split(" / ")]
    return items if keep_blank else [x for x in items if x]


def exhibit_b(text):
    i = text.find("SERVICE LEVEL AGREEMENT")
    if i < 0:
        return ""
    s = text[i:].split("[FOOTER]")[0]
    s = re.sub(r"\[NOTE:[^\]]*\]", "", s)
    return norm(s)


def add_months_end(start, months):
    y, m = divmod(start.month - 1 + months, 12)
    try:
        nxt = start.replace(year=start.year + y, month=m + 1)
    except ValueError:
        nxt = start.replace(year=start.year + y, month=m + 1, day=28)
    return nxt - timedelta(days=1)


def template_check(path, cfg):
    t = norm(open(path).read())
    st = cfg["standards"]
    res = [f"missing: {x}" for x in st.get("template_must_contain", []) if norm(x) not in t]
    res += [f"carries: {x}" for x in st.get("template_must_not_contain", []) if norm(x) in t]
    for r in res:
        print(f"[BLOCK] Template {r}")
    print(f"Standards source: {st.get('source', 'not stated')}")
    print("RESULT: " + ("BLOCK" if res else "OK"))
    sys.exit(1 if res else 0)


def main():
    if sys.argv[1] == "--template":
        return template_check(sys.argv[2], json.load(open(sys.argv[3])))
    draft, tmpl = open(sys.argv[1]).read(), open(sys.argv[2]).read()
    cfg = json.load(open(sys.argv[3]))
    deal, st = cfg["deal"], cfg["standards"]
    kind = deal["kind"]
    res = []
    B = lambda m: res.append(("BLOCK", m))
    W = lambda m: res.append(("WARN", m))
    OK = lambda m: res.append(("OK", m))

    body = "\n".join(l for l in draft.split("[FOOTER]")[0].splitlines() if not l.startswith(("[HEADER]", "### TAB")))
    footer = "\n".join(l for l in draft.splitlines() if l.startswith("[FOOTER]"))
    header = "\n".join(l for l in draft.splitlines() if l.startswith("[HEADER]"))
    tfooter = "\n".join(l for l in tmpl.splitlines() if l.startswith("[FOOTER]"))
    nbody = norm(body)

    missing = [k for k in NEEDED if k not in st]
    if missing:
        B("check.json lacks " + ", ".join(missing) + ": read them from the playbook (SKILL.md, step 4) and re-run.")

    # placeholders and blanks (patterns and labels from the playbook, via check.json)
    found = sorted({m.group(0) for p in st.get("placeholder_patterns", []) for m in re.finditer(p, body)})
    B("Unfilled placeholders: " + "; ".join(found[:25])) if found else OK("No unfilled placeholders.")
    ok_labels, fill_labels = st.get("blank_ok_labels", []), st.get("must_fill_labels", [])
    def is_blank(line, label):
        after = line.split(label, 1)[1]
        for other in ok_labels + fill_labels:          # stop at the next label on the same line
            if other != label and other in after:
                after = after.split(other, 1)[0]
        return re.sub(r"[|_:\s.]", "", after) == ""
    unfilled = sorted({lab for l in body.splitlines() for lab in fill_labels if lab in l and is_blank(l, lab)})
    if fill_labels:
        B("Must be filled before it goes out: " + "; ".join(unfilled)) if unfilled else OK("Must-fill lines are filled.")
    blanks = [l.strip() for l in body.splitlines() if re.search(r"_{5,}", l)
              and not any(z in l for z in ok_labels) and not any(z in l for z in fill_labels)]
    if blanks:
        W("Other blank lines: " + " | ".join(blanks[:8]))

    # footer and header must match the template's (content drifting into them)
    if norm(footer) != norm(tfooter):
        B("Footer differs from the template's (content drifted into the footer?): " + norm(footer)[:120])
    if header and re.sub(r"[\s\u000b\u200b\ue000-\uf8ff]", "", header.replace("[HEADER]", "")):
        W("Header isn't empty: " + norm(header)[:120])

    # entity
    ent = st.get("entity_name")
    if ent:
        OK(f"Entity named: {ent}.") if norm(ent) in nbody else B(f"Entity \"{ent}\" not found.")
    for other in st.get("other_entity_names", []):
        if norm(other) in nbody:
            B(f"Names another paper's entity: {other}.")
    fka = st.get("fka_text")
    for stale in st.get("stale_names", []):
        for m in re.finditer(re.escape(stale), nbody):
            if not (fka and fka in nbody[max(0, m.start() - len(fka) - 5): m.end()]):
                B(f"Stale entity name outside the f/k/a: {stale}.")
                break
    if st.get("fka_required") and fka and fka not in nbody:
        B(f"Needs \"{fka}\".")
    if fka and not st.get("fka_required") and fka in nbody:
        B(f"\"{fka}\" used where the standards say it isn't needed.")

    # title
    top = norm(body[:400])
    for t in deal.get("title_must_contain", []):
        OK(f"Title has \"{t}\".") if t in top else B(f"Title should contain \"{t}\".")

    # required and forbidden sentences
    for s_ in st.get("required_sentences", []):
        OK(f"Has: {s_[:70]}…") if norm(s_) in nbody else B(f"Missing standard text: \"{s_}\"")
    for s_ in st.get("forbidden_sentences", []):
        if norm(s_) in nbody:
            B(f"Carries text the standards exclude here: \"{s_}\"")
    for h in st.get("price_table_must_have", []):
        if h not in nbody:
            B(f"Price table lacks the \"{h}\" column.")

    # Exhibit B word for word against the live template
    db, tb = exhibit_b(body), exhibit_b(tmpl)
    if tb:
        if not db:
            B("Exhibit B missing.")
        elif db != tb:
            k = next((i for i, (a, b) in enumerate(zip(db, tb)) if a != b), min(len(db), len(tb)))
            B(f"Exhibit B differs from the template near: …{db[max(0, k - 60):k + 60]}…")
        else:
            OK("Exhibit B matches the template word for word.")

    # modules: only the live template's list, plus approved extras
    tm, allowed = modules(tmpl), set(st.get("approved_extra_modules", []))
    def ok_line(line):
        if line in tm or line in allowed:
            return True
        for t in tm:
            m = re.match(r"^(.*?)[\[(]", t)
            if m and m.group(1).strip() and line.startswith(m.group(1).strip()):
                return True
        return False
    raw, legacy_lines, in_legacy = modules(body, keep_blank=True), [], False
    lh = st.get("legacy_heading")
    for x in raw:
        if lh and x == norm(lh):
            in_legacy = True
            continue
        if in_legacy:
            if not x:
                in_legacy = False
            else:
                legacy_lines.append(x)
    if legacy_lines and not st.get("legacy_package"):
        B("Exhibit A carries a Legacy Package, but the requester didn't keep one.")
    elif legacy_lines:
        W("Legacy Package bullets rewritten for this customer (check them against the feature ledger): " + "; ".join(legacy_lines))
    lah = st.get("legacy_addons_heading")
    if lah and st.get("module_includes"):
        after = raw[raw.index(norm(lah)) + 1:] if norm(lah) in raw else []
        after = after[:after.index("")] if "" in after else after
        for mod, inc in st["module_includes"].items():
            if norm(mod) in raw:
                dup = [i for i in inc if norm(i) in after]
                if dup:
                    B(f"{mod} is in the order, so don't also list as Legacy add-ons: " + "; ".join(dup))
    legacy_ok = {norm(lh)} if (lh and st.get("legacy_package")) else set()
    stray = [l for l in modules(body) if not ok_line(l) and l not in legacy_lines and l not in legacy_ok]
    if stray:
        B("Exhibit A lists modules that aren't on the current template's list: " + "; ".join(stray)
          + ". The approver decides whether they stay (approved_extra_modules).")
    elif modules(body):
        OK("Exhibit A modules are all on the template's list.")

    # required modules (e.g. the Core Package's), unless the approver approved leaving one out
    listed = norm(" ".join(raw)) + " " + nbody
    waived = {norm(x) for x in st.get("waived_required_modules", [])}
    gone = [x for x in st.get("required_modules", []) if norm(x) not in waived and norm(x) not in listed]
    if gone:
        B("Exhibit A leaves out required module(s): " + "; ".join(gone)
          + ". Needs the requester's ask and the approver's OK (waived_required_modules).")
    elif st.get("required_modules"):
        OK("Required modules all listed.")

    # price table: periods and totals
    rows = re.findall(r"^\|([^|\n]+)\|\s*(\d{2}/\d{2}/\d{4})\s*\|\s*(\d{2}/\d{2}/\d{4})\s*\|(.*)$", body, flags=re.M)
    pd = lambda s: date(int(s[6:]), int(s[:2]), int(s[3:5]))
    maxm = st.get("max_period_months")
    amounts, prev_end = [], None
    for name, s, e, rest in rows:
        sd, ed = pd(s), pd(e)
        if maxm and ed > add_months_end(sd, int(maxm)):
            B(f"{name.strip()} runs longer than {maxm} months ({s}–{e}).")
        if prev_end and sd != prev_end + timedelta(days=1) and "(Add-On)" not in name:
            W(f"Gap or overlap before {name.strip()} ({prev_end} → {sd}).")
        prev_end = ed
        amounts.append([x.replace(",", "") for x in re.findall(r"\$?\(?\$?([\d,]+\.\d{2}|[\d,]{4,})\)?", rest)])
    if rows:
        OK(f"{len(rows)} priced period(s) read.")
        if kind == "amendment_addon":
            bad = [r[0].strip() for r, a in zip(rows, amounts) if len(a) >= 3 and abs(float(a[0]) - float(a[1]) - float(a[2])) > 0.005]
            if bad:
                B("Rows where TCV − credit ≠ net: " + ", ".join(bad))
            net = sum(float(a[2]) for a in amounts if len(a) >= 3)
            if deal.get("tcv") and abs(net - float(deal["tcv"])) > 0.005:
                B(f"Net Fees sum {net:,.2f} ≠ expected {float(deal['tcv']):,.2f}.")
        else:
            # one-time fees sit in the same table with no service dates, and count toward the total
            one_time = [float(m.replace(",", "")) for m in re.findall(
                r"^\|(?![^|\n]*Total)[^|\n]+\|\s*(?:One-time|N/A|—|-)?\s*\|\s*(?:One-time|N/A|—|-)?\s*\|\s*\$\s*([\d,]+(?:\.\d{2})?)\s*\|\s*$",
                body, flags=re.M)]
            if one_time:
                OK(f"{len(one_time)} one-time fee(s) read: {sum(one_time):,.2f}.")
            total = sum(float(a[-1]) for a in amounts if a) + sum(one_time)
            if deal.get("tcv") and abs(total - float(deal["tcv"])) > 0.005:
                B(f"Rows sum to {total:,.2f}; expected {float(deal['tcv']):,.2f}.")
            m = re.search(r"Total Contract Value:\s*\$\s*([\d,]+(?:\.\d{2})?)", body)
            if m and abs(float(m.group(1).replace(",", "")) - total) > 0.005:
                B(f"Stated TCV {m.group(1)} ≠ rows {total:,.2f}.")
    else:
        W("No dated price rows found; check the table by eye.")

    # highlight left on filled text
    if len(sys.argv) > 4:
        dj = json.load(open(sys.argv[4]))
        dj = dj.get("content", dj)
        n = 0
        def walk(c):
            nonlocal n
            for el in c:
                if "paragraph" in el:
                    for e in el["paragraph"]["elements"]:
                        tr = e.get("textRun", {})
                        if tr.get("textStyle", {}).get("backgroundColor", {}).get("color") and tr.get("content", "").strip():
                            n += 1
                elif "table" in el:
                    for r in el["table"]["tableRows"]:
                        for cell in r["tableCells"]:
                            walk(cell["content"])
        walk(dj["tabs"][0]["documentTab"]["body"]["content"])
        B(f"{n} highlighted text run(s) left: docs_ops.py clear-highlight.") if n else OK("No highlight left.")

    worst = "BLOCK" if any(r[0] == "BLOCK" for r in res) else "WARN" if any(r[0] == "WARN" for r in res) else "OK"
    for lvl, msg in res:
        print(f"[{lvl}] {msg}")
    print(f"Standards source: {st.get('source', 'not stated')}")
    print(f"RESULT: {worst}")
    sys.exit(1 if worst == "BLOCK" else 0)


if __name__ == "__main__":
    main()
