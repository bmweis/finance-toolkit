#!/usr/bin/env python3
"""Build the kit's packages, then check the kit before you share it.

  python3 tools/kit.py build                      rebuild downloads/deal-desk.plugin and deal-desk-no-plugin.md
  python3 tools/kit.py check [--names FILE]       run before every push

FILE is your own private list, one per line, of names that must never appear: customers, people,
products, your company. Keep it outside this folder. Without it, only patterns are checked.
The example checks need Word and Excel libraries only if you rebuild the example (make_example.py).
"""
import io, json, os, re, subprocess, sys, tempfile, zipfile

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(KIT))
SRC = os.path.join(ROOT, "plugins", "deal-desk")
PLUGIN, PASTE = os.path.join(ROOT, "downloads", "deal-desk.plugin"), os.path.join(KIT, "deal-desk-no-plugin.md")
SKIP = {"__pycache__", ".git", ".DS_Store"}
ORDER = ["paperwork-builder", "deal-desk-price-proration", "contract-review", "redline-review",
         "closed-won-check", "closed-won-audit", "develop-standards", "housekeeping"]
# rules that must be written once across the project docs and the skills
ONE_HOME = {"close dates": r"close dates?", "credits and discounts": r"credit is not a discount|credits are not discounts",
            "exact days": r"assume[d]? (?:a )?365", "optional years": r"committed years go in"}
LEAKS = {"email address": r"[\w.+-]+@(?!samplevalley\.example)[\w-]+\.[\w.]+", "link": r"https?://(?!claude\.ai/plugins|support\.claude\.com|schemas\.openxmlformats\.org)[^\s)>\"]+",
         "chat ID": r"\b[CDGU]0[A-Z0-9]{8,}\b", "long number": r"(?<![\w.,-])\d{8,}(?![\w-])",
         "file ID": r"\b(?=[\w-]*\d)(?=[\w-]*[a-z])(?=[\w-]*[A-Z])[\w-]{25,}\b",
         "pay": r"\b(?:salary|salaries|base pay|bonus|bonuses|OTE|quota|commission rate)\b"}


def files(root):
    for d, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if x not in SKIP)
        for f in sorted(fs):
            if f not in SKIP and not f.endswith(".pyc"):
                yield os.path.join(d, f)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def paste_text():
    ver = json.loads(read(os.path.join(SRC, ".claude-plugin", "plugin.json")))["version"]
    out = [f"# Deal desk skills, for people who can't install plugins\n\nVersion {ver}. Built from `plugins/deal-desk/` by `tools/kit.py`. Don't edit this copy.\n\n"
           "**Claude:** when a request fits a skill below, follow its steps. A path like `references/rules.md` means the section with that name in this file. "
           "If you can't run a script it names, do the same work by reading, show the math, and say it was done by hand.\n"]
    deeper = lambda t: re.sub(r"^(#+) ", r"#\1 ", t, flags=re.M)
    for s in ORDER:
        base = os.path.join(SRC, "skills", s)
        head, body = re.match(r"---\n(.*?)\n---\n(.*)", read(os.path.join(base, "SKILL.md")), re.S).groups()
        use = json.loads(re.search(r"^description: (.*)$", head, re.M).group(1))
        out.append(f"\n---\n\n# Skill: {s}\n\n*{use}*\n{deeper(body)}")
        for p in files(base):
            if p.endswith(".md") and not p.endswith("SKILL.md"):
                out.append(f"\n## File: {s}/{os.path.relpath(p, base)}\n\n{deeper(deeper(read(p)))}")
    out.append(f"\n---\n\n# File: references/contracts-tracker.md\n\n{deeper(read(os.path.join(SRC, 'references', 'contracts-tracker.md')))}")
    return "".join(out)


def plugin_bytes():
    """Files only, no folder entries, fixed dates: the same source always gives the same package."""
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files(SRC):
            i = zipfile.ZipInfo(os.path.relpath(p, SRC).replace(os.sep, "/"), (2026, 1, 1, 0, 0, 0))
            i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16
            with open(p, "rb") as f:
                z.writestr(i, f.read())
    return b.getvalue()


def same_package():
    """Compare what's inside, not the bytes: two zip libraries can pack the same files differently."""
    def inside(z):
        return {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
    if not os.path.exists(PLUGIN):
        return False
    with zipfile.ZipFile(PLUGIN) as have, zipfile.ZipFile(io.BytesIO(plugin_bytes())) as want:
        return inside(have) == inside(want)


def every():
    """The kit's own files, the plugin's source and its package."""
    yield from files(KIT)
    yield from files(SRC)
    if os.path.exists(PLUGIN):
        yield PLUGIN


def build():
    os.makedirs(os.path.dirname(PLUGIN), exist_ok=True)
    with open(PLUGIN, "wb") as f:
        f.write(plugin_bytes())
    with open(PASTE, "w", encoding="utf-8") as f:
        f.write(paste_text())
    print("Built deal-desk.plugin and deal-desk-no-plugin.md")


def texts():
    """Every readable text in the kit, Word, Excel and the package included."""
    def inside(name, data):
        for n in (z := zipfile.ZipFile(io.BytesIO(data))).namelist():
            if n.endswith((".xml", ".rels")):
                yield f"{name}:{n}", re.sub(r"<[^>]+>", " ", z.read(n).decode("utf-8", "replace"))
                yield f"{name}:{n}", " ".join(re.findall(r'(?:w:author|descr|title)="([^"]*)"', z.read(n).decode("utf-8", "replace")))
            elif not n.endswith("/"):
                yield f"{name}:{n}", z.read(n).decode("utf-8", "replace")
    for p in every():
        name = os.path.relpath(p, ROOT)
        with open(p, "rb") as f:
            data = f.read()
        yield name, name
        if zipfile.is_zipfile(p):
            yield from inside(name, data)
        elif p != os.path.abspath(__file__):   # this file holds the patterns themselves
            yield name, data.decode("utf-8", "replace")


def run(*args):
    r = subprocess.run([sys.executable, "-I", *args], capture_output=True, text=True)
    return r.stdout + r.stderr


def check(names_file):
    bad, S, E = [], os.path.join(SRC, "skills"), os.path.join(KIT, "example")
    I = os.path.join(E, "inputs")
    ver = json.loads(read(os.path.join(SRC, ".claude-plugin", "plugin.json")))["version"]
    m = re.search(r"^## (\d+\.\d+\.\d+)", read(os.path.join(KIT, "CHANGELOG.md")), re.M)
    if not m or m.group(1) != ver:
        bad.append(f"Version: plugin.json says {ver}; the top of CHANGELOG.md says {m.group(1) if m else 'nothing'}")
    git = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)
    old = git("show", "origin/main:plugins/deal-desk/.claude-plugin/plugin.json")
    if old.returncode == 0 and git("diff", "--quiet", "origin/main", "--", "plugins/deal-desk").returncode and json.loads(old.stdout)["version"] == ver:
        bad.append(f"Version: the plugin changed since main, and it's still {ver}")
    if not same_package() or not os.path.exists(PASTE) or read(PASTE) != paste_text():
        bad.append("Packages: out of date. Run: python3 tools/build.py, from the top of the toolkit")
    for d, ds, fs in os.walk(KIT):
        if not ds and not fs:
            bad.append(f"Empty folder: {os.path.relpath(d, KIT)}")

    # one home per rule, and every file a doc points at exists
    rules = [p for r in (os.path.join(KIT, "project"), SRC) for p in files(r) if p.endswith(".md")]
    for name, pat in ONE_HOME.items():
        hits = [f"{os.path.relpath(p, ROOT)}:{n}" for p in rules for n, l in enumerate(read(p).splitlines(), 1) if re.search(pat, l, re.I)]
        if len(hits) != 1:
            bad.append(f"One home: the {name} rule is in {len(hits)} places: {', '.join(hits)}")
    for p in rules:
        if len(read(p)) > 80000:
            bad.append(f"Too long to read in one pass: {os.path.relpath(p, ROOT)} has {len(read(p)):,} characters; the limit is 80,000")
    have = {os.path.basename(p) for p in every()} | {"build.py"}
    own = {"deals.json", "state.json", "rules.json", "spec.json", "check.json", "draft.md", "template.md", "playbook.md", "doc.md", "ledger.csv", "baseline.txt", "customer.txt"}
    for p in every():
        if p.endswith(".md") and p != PASTE:
            for ref in re.findall(r"[\w-]+\.(?:md|py|plugin|docx|xlsx|json)\b", read(p)):
                if ref not in have | own:
                    bad.append(f"Broken pointer: {os.path.relpath(p, ROOT)} names {ref}")

    # leaks
    names = [n.strip() for n in read(names_file).splitlines() if len(n.strip()) > 2] if names_file else []
    big = re.compile(r"(?<!\w)(?:" + "|".join(sorted(map(re.escape, names), key=len, reverse=True)) + r")(?!\w)", re.I) if names else None
    for where, t in texts():
        for what, pat in LEAKS.items():
            for hit in set(re.findall(pat, t)):
                bad.append(f"Leak? {what} in {where}: {hit}")
        if big:
            for hit in set(big.findall(t)):
                bad.append(f"Leak? private name in {where}: {hit}")

    # the example still gives the answers its README promises
    with tempfile.TemporaryDirectory() as tmp:
        T = lambda f: os.path.join(tmp, f)
        def save(f, text):
            with open(T(f), "w") as h:
                h.write(text)
            return T(f)
        P, C, R = (os.path.join(S, x, "references") for x in ("paperwork-builder", "closed-won-check", "redline-review"))
        def expect(skill, out, *want):
            for w in want:
                if w not in out:
                    bad.append(f"Example, {skill}: expected \"{w}\"")
        rules_json = save("rules.json", run(os.path.join(P, "read_rules.py"), os.path.join(KIT, "project", "docs", "contract-positions-playbook.md")))
        expect("paperwork-builder", run(os.path.join(P, "build_pricing.py"), os.path.join(I, "pricing-new-deal.json"), rules_json), "$135,344.00", "PRE-APPROVED", "NEEDS CFO or CRO", "NEEDS CFO]")
        expect("paperwork-builder", run(os.path.join(P, "build_pricing.py"), os.path.join(I, "pricing-add-on.json"), rules_json), "$3,978.08", "$16,338.08")
        tx = lambda f: run(os.path.join(P, "doctext.py"), f)
        ours, signed, theirs = tx(os.path.join(I, "agreement-we-sent.docx")), tx(os.path.join(E, "signed-agreement.docx")), tx(os.path.join(E, "customer-redline.docx"))
        a, b, c = save("ours.md", ours), save("signed.md", signed), save("theirs.md", theirs)
        ck = lambda d: run(os.path.join(P, "check_draft.py"), d, a, os.path.join(I, "draft-check.json"))
        expect("contract-review", ck(a), "[BLOCK] Must be filled before it goes out: Billing contact:", "RESULT: BLOCK")
        expect("contract-review", ck(b), "RESULT: OK")
        expect("contract-review", ck(c), "Rows sum to 134,894.00")
        expect("redline-review", run(os.path.join(R, "redlines.py"), os.path.join(E, "customer-redline.docx")), "5 changed paragraph(s), 1 comment(s)")
        expect("redline-review", run(os.path.join(R, "paper_diff.py"), a, c), "[-thirty (30)-] {+ten (10)+}", "[-$44,944.00-]")
        expect("deal-desk-price-proration", run(os.path.join(S, "deal-desk-price-proration", "references", "prorate.py"), "6000", "2026-07-01", "2027-06-30", "2026-11-01", "2027-06-30"), "prorated: 3978.08")
        st = T("state.json")
        for n, day, want in ((1, "2026-07-14", "new 8 · regressed 0"), (2, "2026-07-21", "clean 1"), (3, "2026-07-28", "regressed 1")):
            out = run(os.path.join(C, "check_deals.py"), os.path.join(I, f"crm-run-{n}.json"), "--out", st, "--run-date", day, *(["--previous", st] if n > 1 else []))
            expect("closed-won-check", out, want)
        expect("develop-standards", run(os.path.join(S, "develop-standards", "references", "tally.py"), os.path.join(I, "ledger.csv")), "| Payment days | 13 | 7 | 7 |", "| Liability cap | 13 | 5 |")

    for b in bad:
        print("FAIL  " + b)
    print(f"\n{'FAILED: ' + str(len(bad)) + ' to fix' if bad else 'PASSED'} · version {ver} · {len(names)} private names checked"
          + ("" if names else " (add --names before you share)"))
    print("A pass means the patterns matched. Open the example and read the output before you send it.")
    return 1 if bad else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["build"]:
        build()
    elif a[:1] == ["check"]:
        sys.exit(check(a[a.index("--names") + 1] if "--names" in a else None))
    else:
        raise SystemExit(__doc__)
