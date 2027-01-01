#!/usr/bin/env python3
"""Test closed-won deals against the signed contract. Reads files, writes files, touches nothing else.

Usage: python3 check_deals.py deals.json [--previous state.json] [--out state.json] [--run-date YYYY-MM-DD]

deals.json is described in rules.md ("The check file"). R4 = deal-desk-playbook section 4, rule 4.
state.json holds the findings, fingerprints and runs, so the next run can dedupe and spot changes.
Rules marked "By reading" in rules.md aren't tested here; the report lists them every time.
"""
import argparse, hashlib, json
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

BY_READING = "R5, R6, R8, R10, R18, R19, R20"
NO_CONTRACT = ("R1", "R2", "R3", "R4", "R12")           # what a contracting-stage deal can be tested on
NEEDS_CONTRACT = ("R7", "R9", "R11", "R15", "R16")
HANDS_OFF = ("Owner decision", "Accepted open", "Not an issue")
DEAL_FIELDS = ("type", "start", "end", "term_months", "auto_renew", "amount", "one_time_fees", "contract_link")
LINE_FIELDS = ("product", "kind", "start", "end", "list_price", "quantity", "discount", "billing_frequency", "year1", "final_year")


class Missing(Exception):
    """The field wasn't pulled, so the rule can't be tested."""


def get(obj, key, what):
    if key not in obj:
        raise Missing(f"{what}: {key} wasn't pulled")
    return obj[key]


def d(s):
    return date.fromisoformat(s)


def us(s):
    x = d(s)
    return f"{x.month}/{x.day}/{x.year}"


def add_months(dt, n):
    y, m = divmod(dt.month - 1 + n, 12)
    y, m = dt.year + y, m + 1
    last = (date(y + m // 12, m % 12 + 1, 1) - timedelta(days=1)).day
    return date(y, m, min(dt.day, last))


def period_end(start, months):
    return add_months(d(start), months) - timedelta(days=1)


def money(x):
    x = Decimal(str(x)).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return f"${x:,.2f}".replace(".00", "")


def net(l):
    what = l.get("label") or l.get("product", "a line")
    price, qty = get(l, "list_price", what), get(l, "quantity", what)
    off = get(l, "discount", what)
    if price is None or qty is None:
        return None
    return (Decimal(str(price)) - Decimal(str(off or 0))) * Decimal(str(qty))


def label(l):
    return l.get("label") or l["product"]


def subs(lines):
    return [l for l in lines if l["kind"] == "subscription"]


def dated(lines):
    return sorted((l for l in subs(lines) if l.get("start") and l.get("end")), key=lambda l: (l["product"], l["start"]))


def first_full_years(lines):
    """The first 12-month line of each product, or its only line."""
    out, by = [], {}
    for l in dated(lines):
        by.setdefault(l["product"], []).append(l)
    for ls in by.values():
        full = [l for l in ls if d(l["end"]) == period_end(l["start"], 12)]
        out += full[:1] or (ls if len(ls) == 1 else [])
    return out


def committed(deal, con):
    """The deal's lines, less any that start after the contract's committed term."""
    end = con.get("end") if con else None
    return [l for l in get(deal, "lines", "deal") if not (end and l.get("start") and l["start"] > end)]


# ---- the tests: each returns a list of (what's wrong, the exact fix) ----
def r1(deal, con):
    out, ls = [], dated(get(deal, "lines", "deal"))
    for l in ls:
        if d(l["end"]) < d(l["start"]):
            out.append((f"{label(l)} ends before it starts", f"Check {label(l)}'s start and end against the contract"))
        elif d(l["end"]) > period_end(l["start"], 12):
            out.append((f"{label(l)} runs longer than 12 months", f"Split {label(l)} into one line per contract year"))
    for a, b in zip(ls, ls[1:]):
        if a["product"] == b["product"] and d(b["start"]) <= d(a["end"]):
            out.append((f"{label(a)} and {label(b)} overlap", f"Start {label(b)} the day after {label(a)} ends"))
    return out


def r2(deal, con):
    out = []
    for l in get(deal, "lines", "deal"):
        s, e = get(l, "start", label(l)), get(l, "end", label(l))
        if l["kind"] == "subscription" and not (s and e):
            out.append((f"{label(l)} is missing a start or end date", f"Add {label(l)}'s dates from the contract"))
        if l["kind"] == "one_time" and (s or e):
            out.append((f"{label(l)} is a one-time fee with dates", f"Clear the start and end dates on {label(l)}"))
    return out


def r3(deal, con):
    out, ls = [], committed(deal, con)
    # the contract decides which year is which; without one, the deal's own lines do
    first = {(l["product"], l["start"]) for l in first_full_years(con["lines"] if con else ls)}
    ends = [l["end"] for l in dated(con["lines"] if con else ls)]
    for l in get(deal, "lines", "deal"):
        y1, fin = get(l, "year1", label(l)), get(l, "final_year", label(l))
        want1 = l["kind"] == "subscription" and (l["product"], l.get("start")) in first
        wantf = l["kind"] == "subscription" and bool(ends) and l.get("end") == max(ends)
        for have, want, name in ((y1, want1, "Year 1"), (fin, wantf, "final year")):
            if bool(have) != want:
                out.append((f"{label(l)} is {'' if have else 'not '}flagged as {name}",
                            f"{'Set' if want else 'Clear'} the {name} flag on {label(l)}"))
    return out


def r4(deal, con):
    return [(f"{label(l)} has no billing frequency", f"Set billing frequency on {label(l)}")
            for l in subs(get(deal, "lines", "deal")) if not get(l, "billing_frequency", label(l))]


def r7(deal, con):
    end = get(con, "end", "contract")
    return [(f"{label(l)} starts {us(l['start'])}, after the committed term ends {us(end)}", f"Remove {label(l)}")
            for l in dated(get(deal, "lines", "deal")) if l["start"] > end]


def r9(deal, con):
    have, want = get(deal, "type", "deal"), get(con, "kind", "contract")
    return [] if have == want else [(f"Deal type is {have or 'blank'}; the paper is {want}", f"Change deal type to {want}")]


def r11(deal, con):
    have, want = get(deal, "auto_renew", "deal"), get(con, "auto_renew", "contract")
    w = {True: "Yes", False: "No", None: "blank"}
    return [] if have is want else [(f"Auto-renew is {w[have]}; the contract says {w[want]}", f"Set auto-renew to {w[want]}")]


def r12(deal, con):
    have = get(deal, "amount", "deal")
    nets = ([Decimal(str(l["net"])) for l in first_full_years(con["lines"])] if con
            else [net(l) for l in first_full_years(get(deal, "lines", "deal"))])
    if not nets or None in nets:
        raise Missing("no priced Year 1 line to add up")
    want = sum(nets)
    if have is not None and Decimal(str(have)) == want:
        return []
    return [(f"Amount is {money(have) if have is not None else 'blank'}; Year 1 adds up to {money(want)}",
             f"Fix the lines first, then let the CRM recalculate Amount to {money(want)}. Check the field history for a typed value")]


def r14(deal, con):
    if not get(deal, "contract_link", "deal"):
        return [("No contract link on the deal", "Attach the signed agreement")]
    return [] if con else [("The linked contract couldn't be read", "Attach a readable signed copy")]


def r15(deal, con):
    out = []
    for f, name in (("start", "start"), ("end", "end")):
        have, want = get(deal, f, "deal"), get(con, f, "contract")
        if have != want:
            out.append((f"Deal {name} is {us(have) if have else 'blank'}; the contract says {us(want)}", f"Change deal {name} to {us(want)}"))
    have, want = get(deal, "term_months", "deal"), get(con, "term_months", "contract")
    if have != want:
        out.append((f"Term is {have or 'blank'} months; the contract says {want}", f"Change term to {want} months"))
    if period_end(con["start"], want).isoformat() != con["end"]:
        out.append((f"The contract's own dates don't agree: {us(con['start'])} plus {want} months isn't {us(con['end'])}",
                    "Ask the approver which date the parties meant"))
    prior = con.get("prior_end")
    if prior and d(con["start"]) != d(prior) + timedelta(days=1):
        out.append((f"Starts {us(con['start'])}, but the prior contract ended {us(prior)}", "Confirm the gap or overlap with the approver"))
    return out


def r16(deal, con):
    out = []
    key = lambda l: (l["product"], l["kind"])
    have, want = {}, {}
    for l in committed(deal, con):
        have.setdefault(key(l), []).append(l)
    for l in get(con, "lines", "contract"):
        want.setdefault(key(l), []).append(l)
    for k in sorted(set(have) | set(want)):
        h = sorted(have.get(k, []), key=lambda l: l.get("start") or "")
        w = sorted(want.get(k, []), key=lambda l: l.get("start") or "")
        # pair lines by start date; pair what's left in order only when the counts agree
        starts = {b.get("start"): b for b in w}
        pairs = [(a, starts[a.get("start")]) for a in h if a.get("start") in starts]
        h = [a for a in h if not any(a is x for x, _ in pairs)]
        w = [b for b in w if not any(b is y for _, y in pairs)]
        if len(h) == len(w):
            pairs, h, w = pairs + list(zip(h, w)), [], []
        for a, b in pairs:
            if net(a) is None or net(a) != Decimal(str(b["net"])):
                out.append((f"{label(a)} is {money(net(a)) if net(a) is not None else 'blank'}; the contract says {money(b['net'])}",
                            f"Change {label(a)} to {money(b['net'])}"))
            if a["kind"] == "subscription":
                for f in ("start", "end"):
                    if a.get(f) and a[f] != b[f]:
                        out.append((f"{label(a)} {f} is {us(a[f])}; the contract says {us(b[f])}", f"Change {label(a)} {f} to {us(b[f])}"))
        for a in h:
            out.append((f"{label(a)} isn't in the signed price table", f"Remove {label(a)}, or show where it was agreed"))
        for b in w:
            when = f" {us(b['start'])}–{us(b['end'])}" if b.get("start") else ""
            out.append((f"{b['product']}{when} is in the contract but not on the deal", f"Add {b['product']}{when} at {money(b['net'])}"))
    return out


def r17(deal, con):
    have = get(deal, "one_time_fees", "deal")
    nets = [net(l) for l in get(deal, "lines", "deal") if l["kind"] == "one_time"]
    if None in nets:
        raise Missing("a one-time line has no price")
    want = sum(nets, Decimal(0))
    return [] if Decimal(str(have or 0)) == want else [
        (f"One-time fees is {money(have or 0)}; the one-time lines add up to {money(want)}", f"Change one-time fees to {money(want)}")]


TESTS = {"R1": r1, "R2": r2, "R3": r3, "R4": r4, "R7": r7, "R9": r9, "R11": r11, "R12": r12, "R14": r14, "R15": r15, "R16": r16, "R17": r17}


# ---- fingerprints ----
def snapshot(deal):
    clean = lambda v: "" if v is None else str(v).strip().lower()
    num = lambda v: clean(v) if isinstance(v, bool) or not isinstance(v, (int, float)) else f"{Decimal(str(v)).normalize():f}"
    head = "; ".join(f"{f}={num(deal.get(f))}" for f in DEAL_FIELDS)
    lines = sorted("|".join(num(l.get(f)) for f in LINE_FIELDS) for l in deal["lines"])
    return " || ".join([head] + lines)


def fingerprint(snap):
    return hashlib.sha256(snap.encode()).hexdigest()[:16]


def changes(old, new):
    a, b = old.split(" || "), new.split(" || ")
    out = [f"{x} → {y}" for x, y in zip(a[0].split("; "), b[0].split("; ")) if x != y]
    gone, came = [x for x in a[1:] if x not in b[1:]], [x for x in b[1:] if x not in a[1:]]
    for i in range(max(len(gone), len(came))):
        x, y = gone[i].split("|") if i < len(gone) else None, came[i].split("|") if i < len(came) else None
        if x and y:
            out.append(f"{x[0]} line starting {y[2] or 'undated'}: " + ", ".join(
                f"{f} {p or 'blank'} → {q or 'blank'}" for f, p, q in zip(LINE_FIELDS, x, y) if p != q))
        else:
            z = x or y
            out.append(f"{z[0]} line starting {z[2] or 'undated'} {'removed' if x else 'added'}")
    return "; ".join(out)


# ---- one run ----
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deals"); ap.add_argument("--previous"); ap.add_argument("--out")
    ap.add_argument("--run-date", default=date.today().isoformat())
    a = ap.parse_args()
    today = a.run_date
    state = json.load(open(a.previous)) if a.previous else {"findings": [], "fingerprints": {}, "runs": []}
    rows, prints = state["findings"], state["fingerprints"]
    count = dict(checked=0, clean=0, opened=0, fixed=0, regressed=0)
    report, skipped = [], []

    for item in json.load(open(a.deals)):
        deal, con = item["deal"], item.get("contract")
        did, open_stage = deal["id"], deal.get("stage") == "contracting"
        results = {}
        for rule, test in TESTS.items():
            if open_stage and rule not in NO_CONTRACT:
                continue
            if not con and rule in NEEDS_CONTRACT:
                skipped.append(f"{did} {rule}: no readable contract")
                continue
            try:
                results[rule] = test(deal, None if open_stage else con)
            except Missing as m:
                skipped.append(f"{did} {rule}: {m}")
        count["checked"] += 1
        snap = snapshot(deal); fp = fingerprint(snap); old = prints.get(did)
        changed = changes(old["fields"], snap) if old and old["fingerprint"] != fp else ""
        failing = {r for r, f in results.items() if f}

        for rule, found in results.items():
            mine = [x for x in rows if x["deal_id"] == did and x["rule"] == rule]
            live = [x for x in mine if x["status"] != "Fixed"]
            if not found:
                for x in live:
                    if x["status"] not in HANDS_OFF:
                        x.update(status="Fixed", fixed_on=today); count["fixed"] += 1
                        report.append(("Fixed", x))
                continue
            wrong, fix = "; ".join(w for w, _ in found), "; ".join(f for _, f in found)
            if live:
                live[-1]["last_seen"] = today
                if live[-1]["status"] not in HANDS_OFF:
                    live[-1].update(problem=wrong, fix=("Before this deal closes: " if open_stage else "") + fix)
                    report.append(("Still open", live[-1]))
                continue
            was_clean = bool(old and old["last_result"] == "Pass")
            status = "Regressed" if mine or (was_clean and changed) else "Open"
            notes = [f"Fixed before as {mine[-1]['id']}"] if mine else []
            if status == "Regressed" and changed:
                notes.append(f"Changed since it last passed: {changed}. Look up who changed it")
            quote = (con or {}).get("quotes", {}).get(rule)
            row = {"id": f"F-{today.replace('-', '')}-{sum(x['first_seen'] == today for x in rows) + 1:03d}",
                   "deal_id": did, "deal": deal["name"], "owner": deal.get("owner", ""), "rule": rule, "problem": wrong,
                   "evidence": ((con or {}).get("source", "") + (f': "{quote}"' if quote else "")).strip() or "CRM record",
                   "fix": ("Before this deal closes: " if open_stage else "") + fix, "status": status,
                   "first_seen": today, "last_seen": today, "fixed_on": "", "notes": ". ".join(notes)}
            rows.append(row); report.append((status, row))
            count["regressed" if status == "Regressed" else "opened"] += 1

        not_tested = [s for s in skipped if s.startswith(did + " ")]
        if not failing and not not_tested:
            count["clean"] += 1
        if open_stage:
            continue
        if not failing and not not_tested:
            prints[did] = {"deal": deal["name"], "fingerprint": fp, "fields": snap, "last_passed": today, "last_result": "Pass"}
            if changed:
                report.append(("Changed, still passes", {"id": "", "deal": deal["name"], "rule": "", "problem": changed, "fix": "", "owner": "", "notes": ""}))
        elif old:
            old["last_result"] = "Open findings" if failing else old["last_result"]

    state["runs"].append({"run_date": today, "type": "Weekly check", **count})
    if a.out:
        json.dump(state, open(a.out, "w"), indent=1, ensure_ascii=False)

    c = count
    print(f"Checked {c['checked']} · clean {c['clean']} · new {c['opened']} · regressed {c['regressed']} · fixed {c['fixed']}\n")
    if report:
        print("| Status | Deal | Rule | What's wrong | Fix |\n|---|---|---|---|---|")
        for st, x in report:
            print(f"| {st} | {x['deal']} | {x['rule']} | {x['problem']} | {'' if st == 'Fixed' else x['fix']} |")
        for st, x in report:
            if x.get("notes"):
                print(f"\n{x['id']}: {x['notes']}.")
    print("\nNot checked by the script: " + BY_READING + (", R7, R9, R11 and R14 to R17 on open deals" if any(i["deal"].get("stage") == "contracting" for i in json.load(open(a.deals))) else "")
          + ". Billing isn't checked either.")
    for s in skipped:
        print(f"- Not checked: {s}")


if __name__ == "__main__":
    main()
