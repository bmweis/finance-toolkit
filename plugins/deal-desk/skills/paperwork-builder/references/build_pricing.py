#!/usr/bin/env python3
"""Deal Desk pricing engine for the paperwork builder.

Usage:  python3 build_pricing.py spec.json rules.json           (markdown to stdout)
        python3 build_pricing.py spec.json rules.json --json    (machine-readable)

rules.json comes from read_rules.py, which reads the approval rules table in
contract-positions-playbook.md section 1a on every run. This script holds no
pricing standards: no rates, thresholds or approvers of its own.

Turns a deal spec (one or more options) into:
  - the Section 2 price table rows for the right template
  - totals that tie (TCV, credit, net)
  - the playbook's approval rules evaluated against each option
  - the CRM line plan to enter once the customer picks an option

Proration and rounding: every prorated period is computed by the deal-desk-price-proration
skill's own script (prorate.py), never re-implemented here. Escalated years follow the
rounding in contract-positions-playbook section 1 (prior rounded year x (1 + step), to the cent).
If prorate.py can't be found, the script stops: reinstall the deal-desk plugin.

Spec (JSON):
{
  "deal_type": "renewal" | "addon" | "new",
  "customer": "Sample Valley Water District",
  "paper": "entity-a" | "entity-b",           # from the MSA party
  "prior_annual": 40000,                    # renewal: the expiring year's fee (from the agreement)
  "crm_current_arr": 40000,             # renewal: Expiring Amount on the CRM deal, cross-checked
  "contract_escalator_pct": 5,              # from the Original Contract / MSA, if stated
  "term_dates_confirmed": false,            # true once the requester confirms term dates prorate.py warned
                                            # about (e.g. MSA years 6/1-5/30); ask first
  "existing_commitment": [                  # addon: current-term years from the MSA or prior amendment
     {"start": "2026-07-01", "end": "2027-06-30", "amount": 30000}, ...],
  "options": [
    {
      "name": "Option 1",
      "label": "1-yr, Core + Analytics",
      "start": "2027-01-10",                # renewal/new: first service day
      "years": 1,                           # full 12-month years
      "stub_end": null,                     # optional: a separately priced stub BEFORE the full years ends here
      "stub_price": null,                   # optional: stub price; default = year-1 annual prorated by days
      "year1_price": 44000,                 # or "uplift_pct": 15 (renewal: on prior_annual),
                                            # or "list_price" + "discount_pct" (net = list less discount)
      "overrides": {"Platform Yr. 2": 57000},  # requester's override by row label; calculated value kept and flagged
      "escalator_pct": 5,                   # number, or a list per step [7, 7]
      "adds_scope": true,                   # new modules added (matters for flat multi-year)
      "service_name": "Platform",       # row label root; addon rows use the add-on name
      "skus": {"year": "<product code, {n} = year>", "stub": "<product code>", "addon": "<product code>", "one_time": "<product code>"},
                                            # copied from your product list this run
      "addons": [{"name": "Analytics", "annual_price": 6000, "start": "2026-11-01",
                  "hold_flat": true}],      # renewal/new paper: add-ons (section 1 standards); hold_flat is
                                            # the requester's answer to choice Q1 (required); if false, give
                                            # "yr1_price" or "escalate_pct". Needs spec "current_period_start"
                                            # when an add-on starts before the paper.
      "addon": {                            # addon deals only
         "name": "Reporting API",
         "start": "2026-11-01",
         "annual_price": 5000,
         "escalator_pct": 5,                # the Original Contract's rate; or "prices": [...] per period
         "hold_flat": true                  # choice Q1 (required): hold flat in the stub and first full year
      },
      "first_year_number": 1,               # addon: Yr. N label of the first full period (match the Original Contract's year numbering)
      "one_time": [{"name": "Implementation", "amount": 8000}],
      "floor_module_price": null,              # price of the module that has a price floor, when it is priced alone
      "changes": [{"motion": "swap", "from": "<old module>", "to": "<new module>"}],
                                            # motions: add | swap | decrease | drop (tags in the preview)
      "exit_requested": false, "payment_net_days": 30, "late_fee_waived": false, "price_cap_requested": false
    }
  ]
}
"""
import json, sys
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
ONE = Decimal("1")


def D(x):
    return Decimal(str(x))


def rnd(x, mode="cents"):
    return x.quantize(CENT, rounding=ROUND_HALF_UP)


def d(s):
    return date.fromisoformat(s)


def add_years(dt, n):
    try:
        return dt.replace(year=dt.year + n)
    except ValueError:  # Feb 29 start
        return dt.replace(year=dt.year + n, day=28)


def year_end(start):
    """Last day of a 12-month period that starts on `start`."""
    return add_years(start, 1) - timedelta(days=1)


def days(a, b):
    return (b - a).days + 1


def over_12_months(start, end):
    return end > year_end(start)


def has_feb29(a, b):
    y = a.year
    while y <= b.year:
        try:
            f = date(y, 2, 29)
            if a <= f <= b:
                return True
        except ValueError:
            pass
        y += 1
    return False


def money(x):
    return f"${x:,.2f}"


def fmt(dt):
    return dt.strftime("%m/%d/%Y")


def steps(esc, n):
    if esc is None:
        esc = 0
    if isinstance(esc, list):
        out = [D(e) for e in esc]
        if len(out) < n:
            out += [out[-1] if out else D(0)] * (n - len(out))
        return out[:n]
    return [D(esc)] * n


import glob, os, subprocess

PRORATE_GLOBS = [
    # same plugin: skills/deal-desk-price-proration sits next to this skill
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "deal-desk-price-proration", "references", "prorate.py"),
    os.path.expanduser("~/.claude/plugins/**/deal-desk/skills/deal-desk-price-proration/references/prorate.py"),
    os.path.expanduser("~/.claude/**/deal-desk-price-proration/references/prorate.py"),
    "/mnt/**/deal-desk-price-proration/references/prorate.py",
]


def find_prorate():
    env = os.environ.get("PRORATE_PY")
    if env and os.path.exists(env):
        return env
    for g in PRORATE_GLOBS:
        hits = sorted(glob.glob(g, recursive=True))
        if hits:
            return hits[0]
    raise SystemExit("deal-desk-price-proration's prorate.py not found. Install the deal-desk plugin "
                     "(or set PRORATE_PY to its path). Prorations always come from that skill.")


def prorate(price, ts, te, us, ue):
    """Run the plugin's prorate.py and parse its key: value output."""
    out = subprocess.check_output(["python3", find_prorate(), str(price), ts.isoformat(), te.isoformat(),
                                   us.isoformat(), ue.isoformat()], text=True)
    r = {}
    for line in out.splitlines():
        if ": " in line:
            k, v = line.split(": ", 1)
            r[k.strip()] = v.strip()
    issues = r.get("issues", "[]")
    if issues not in ("[]", ""):
        raise SystemExit(f"prorate.py flagged: {issues} ({price}, {ts}–{te}, {us}–{ue}). Ask before continuing.")
    warnings = r.get("warnings", "[]")
    if warnings not in ("[]", "") and not TERM_DATES_CONFIRMED:
        raise SystemExit(f"prorate.py warned: {warnings} ({ts}–{te}). Ask the requester which term dates to use "
                         "(the paper as signed, or corrected in the Notes box), then set \"term_dates_confirmed\": "
                         "true in the spec and re-run.")
    r["prorated"] = D(r["prorated"])
    return r


def leap_note(r):
    t, u = r.get("term_feb29") == "True", r.get("upsell_feb29") == "True"
    if t and u:
        return f"both periods include Feb 29; prorated on {r['term_days']} days"
    if t:
        return f"the term includes Feb 29, the prorated period doesn't; prorated on {r['term_days']} days"
    return f"no leap day; prorated on {r['term_days']} days"


RULES = None  # set in main() from the rules.json argument
TERM_DATES_CONFIRMED = False  # set in main() from spec "term_dates_confirmed"


def sku(opt, kind, n=None):
    t = (opt.get("skus") or {}).get(kind)
    if not t:
        return "SKU: pick from your product list"
    return t.replace("{n}", str(n)) if n else t


def base_vars(spec, opt):
    return {
        "deal_type": spec["deal_type"], "adds_scope": bool(opt.get("adds_scope")),
        "floor_module_price": float(opt["floor_module_price"]) if opt.get("floor_module_price") is not None else 99999.0,
        "payment_net_days": int(opt.get("payment_net_days") or 0),        # 0 = not asked; template terms apply
        "original_net_days": int(spec.get("original_net_days") or 0),
        "late_fee_waived": bool(opt.get("late_fee_waived")),
        "price_cap_requested": bool(opt.get("price_cap_requested")),
        "addon_after_term": False, "prior_annual": D(spec.get("prior_annual") or 0),
        "uplift_pct": 0.0, "min_step_pct": 99.0, "all_flat": False, "over_12_months": False,
        "has_decrease": any(c.get("motion") == "decrease" for c in opt.get("changes", [])),
        "has_swap": any(c.get("motion") == "swap" for c in opt.get("changes", [])),
        "has_drop": any(c.get("motion") == "drop" for c in opt.get("changes", [])),
        "has_exit": bool(opt.get("exit_requested")),
    }


def evaluate(v, checks):
    """Run the playbook's approval rules (rules.json). Returns fired rules; adds notes to checks."""
    rules = RULES
    env = dict(v)
    env["prior_annual_fmt"] = money(D(v.get("prior_annual") or 0))
    fmtenv = {k: (money(x) if isinstance(x, Decimal) and k != "prior_annual" else x) for k, x in env.items()}
    safe = {"__builtins__": {}, "max": max, "min": min}
    fired = []
    for r in rules["rules"]:
        if eval(r["when"], safe, env):
            who = " or ".join(r["approvers"]) if r.get("any_of") else " and ".join(r["approvers"])
            fired.append({"id": r["id"], "rule": r["name"], "approver": who, "status": r["status"],
                          "source": "contract-positions-playbook §1a", "detail": r["say"].format(**fmtenv)})
            checks.append(("NEEDS " + who, f"{r['id']} {r['name']}: {r['say'].format(**fmtenv)} ({r['status']})"))
    for r in rules.get("notes", []):
        if eval(r["when"], safe, env):
            checks.append(("NOTE", r["say"].format(**fmtenv)))
    if not fired:
        checks.insert(0, ("PRE-APPROVED", "No approval rule in the playbook (section 1a) fires on pricing."))
    return fired


def build_option(spec, opt):
    dt = spec["deal_type"]
    mode = "cents"
    checks, rows, lines = [], [], []
    name_root = opt.get("service_name", "Platform")

    if dt in ("renewal", "new"):
        start = d(opt["start"])
        n = int(opt["years"])
        # Year 1 price
        if opt.get("list_price") is not None and opt.get("discount_pct") is not None:
            lp = rnd(D(opt["list_price"]), mode)
            y1 = rnd(lp * (1 - D(str(opt["discount_pct"])) / 100), mode)
            y1_basis = f"list {money(lp)} less {opt['discount_pct']}% = net"
            checks.append(("INFO", f"Discount: list {money(lp)}, {opt['discount_pct']}% off, net {money(y1)}. CRM: list in Unit price, discount in Unit discount. Whether the discount shows in the paper follows the playbook (section 1)."))
        elif "year1_price" in opt and opt["year1_price"] is not None:
            y1 = rnd(D(opt["year1_price"]), mode)
            y1_basis = "given"
        elif dt == "renewal" and opt.get("uplift_pct") is not None:
            y1 = rnd(D(spec["prior_annual"]) * (1 + D(opt["uplift_pct"]) / 100), mode)
            y1_basis = f"prior {money(D(spec['prior_annual']))} + {opt['uplift_pct']}%"
        else:
            raise SystemExit(f"{opt['name']}: need year1_price (or uplift_pct on a renewal)")

        cursor = start
        # optional stub before full years
        if opt.get("stub_end"):
            s_end = d(opt["stub_end"])
            if s_end < start:
                raise SystemExit(f"{opt['name']}: stub_end before start")
            if opt.get("stub_price") is not None:
                s_price = rnd(D(opt["stub_price"]), "cents")
                s_basis = "given"
            else:
                # the stub is part of the 12-month period that ends on stub_end
                t_start = add_years(s_end, -1) + timedelta(days=1)
                pr = prorate(y1, t_start, s_end, start, s_end)
                s_price = pr["prorated"]
                s_basis = (f"deal-desk-price-proration: {money(y1)} x {pr['upsell_days']} / {pr['term_days']} days "
                           f"(term {fmt(t_start)}–{fmt(s_end)}; {leap_note(pr)})")
            rows.append({"service": f"{name_root} (prorated)", "start": start, "end": s_end, "fees": s_price, "basis": s_basis, "tag": "Stub"})
            lines.append({"name": f"{name_root} stub", "sku": sku(opt, "stub"), "start": start, "end": s_end, "price": s_price,
                          "billing": "One-time (dated stub before full years)", "year1": False, "final": False})
            cursor = s_end + timedelta(days=1)

        esc = steps(opt.get("escalator_pct"), n - 1)
        prices = [y1]                      # base (continuing) product, per year
        for s_ in esc:
            prices.append(rnd(prices[-1] * (1 + s_ / 100), mode))

        # add-ons on renewal or new paper (contract-positions-playbook section 1, add-on standards)
        comps = []                         # (addon dict, per-year schedule, folded into the Yr. 1 row?)
        for a_ in opt.get("addons") or []:
            if "hold_flat" not in a_:
                raise SystemExit(f"{opt['name']}: ask the requester choice Q1 (playbook section 1a) for {a_['name']}: "
                                 "escalate it in its stub and first full year, or hold it flat? Set hold_flat.")
            a_start, ann = d(a_["start"]), rnd(D(str(a_["annual_price"])), mode)
            if a_start > start:
                raise SystemExit(f"{opt['name']}: {a_['name']} starts after the paper starts; the approver picks the structure.")
            if a_["hold_flat"]:
                y1a = ann
            elif a_.get("yr1_price") is not None:
                y1a = rnd(D(str(a_["yr1_price"])), mode)
            elif a_.get("escalate_pct") is not None:
                y1a = rnd(ann * (1 + D(str(a_["escalate_pct"])) / 100), mode)
            else:
                raise SystemExit(f"{opt['name']}: {a_['name']} escalates in Yr. 1; ask for its Yr. 1 price (yr1_price) or rate (escalate_pct).")
            folded = a_start < start
            if folded:
                if not spec.get("current_period_start"):
                    raise SystemExit("current_period_start (start of the current annual period) is needed to prorate an add-on that starts before the renewal.")
                pe = start - timedelta(days=1)
                pr = prorate(ann, d(spec["current_period_start"]), pe, a_start, pe)
                rows.append({"service": f"{a_['name']} (Add-On)", "start": a_start, "end": pe, "fees": pr["prorated"], "tag": "Add-on",
                             "basis": f"deal-desk-price-proration: {money(ann)} x {pr['upsell_days']} / {pr['term_days']} days ({leap_note(pr)})"})
                lines.append({"name": f"{a_['name']} (prorated)", "sku": a_.get("sku") or sku(opt, "addon"), "start": a_start, "end": pe,
                              "price": pr["prorated"], "billing": "One-time (dated stub before full years)", "year1": False, "final": False})
            sched = [y1a]
            for s_ in esc:
                sched.append(rnd(sched[-1] * (1 + s_ / 100), mode))
            comps.append((a_, sched, folded))
        if comps:
            checks.append(("INFO", "Add-ons follow contract-positions-playbook section 1: "
                           + "; ".join(f"{c[0]['name']} {'held flat' if c[0]['hold_flat'] else 'escalated'} in Yr. 1, "
                                       f"{'added to the Yr. 1 row' if c[2] else 'own Yr. 1 row'}" for c in comps)
                           + ". Later years: one combined row per year; each component escalated to the cent so the paper ties to the lines."))

        ov = opt.get("overrides") or {}
        totals = []
        for i in range(n):
            folded_i = sum(c[1][i] for c in comps if c[2]) if i == 0 else sum(c[1][i] for c in comps)
            lab = f"{name_root} Yr. {i + 1}"
            if lab in ov:
                calc = prices[i] + folded_i
                prices[i] = rnd(D(str(ov[lab])), mode) - folded_i
                checks.append(("INFO", f"{lab}: requester's override {money(prices[i] + folded_i)} (calculated {money(calc)}); the approval rules run on the override."))
            totals.append(prices[i] + folded_i)

        for i, p in enumerate(totals, start=1):
            e = year_end(cursor)
            parts = f" (base {money(prices[i-1])} + add-ons {money(p - prices[i-1])})" if p != prices[i-1] else ""
            rows.append({"service": f"{name_root} Yr. {i}", "start": cursor, "end": e, "fees": p,
                         "tag": "Renewal" if dt == "renewal" else "New",
                         "basis": (y1_basis if i == 1 else f"Yr. {i-1} x (1 + {esc[i-2]}%)") + parts})
            lines.append({"name": f"{name_root} Year {i}", "sku": sku(opt, "year", i), "start": cursor, "end": e, "price": prices[i-1],
                          "billing": "Annually", "year1": i == 1, "final": i == n})
            for a_, sched, folded in comps:
                if i == 1 and not folded:
                    rows.append({"service": f"{a_['name']} (Add-On)", "start": cursor, "end": e, "fees": sched[0], "tag": "Add-on",
                                 "basis": "first-year price, starts with the paper (own row; not in the Yr. 1 row)"})
                lines.append({"name": f"{a_['name']} Year {i}", "sku": a_.get("sku") or sku(opt, "addon"), "start": cursor, "end": e,
                              "price": sched[i-1], "billing": "Annually", "year1": i == 1, "final": i == n})
            cursor = e + timedelta(days=1)
        y1_total = totals[0] + sum(c[1][0] for c in comps if not c[2])
        series = [y1_total] + totals[1:]

        for ot in opt.get("one_time", []) or []:
            amt = rnd(D(ot["amount"]), "cents")
            rows.append({"service": ot["name"] + " (one-time)", "start": None, "end": None, "fees": amt, "basis": "one-time", "tag": "One-time"})
            lines.append({"name": ot["name"], "sku": ot.get("sku") or sku(opt, "one_time"), "start": None, "end": None, "price": amt,
                          "billing": "One-time, no dates, Non-recurring? checked", "year1": False, "final": False})

        if start.day != 1:
            checks.append(("CONFIRM", f"Start {fmt(start)} isn't the 1st of a month: confirm it against the agreement."))
        if dt == "renewal" and spec.get("crm_current_arr") is not None and spec.get("prior_annual") is not None \
                and D(str(spec["crm_current_arr"])) != D(str(spec["prior_annual"])):
            checks.append(("CONFIRM", f"CRM Expiring Amount {money(D(str(spec['crm_current_arr'])))} ≠ the agreement's final-year fee {money(D(str(spec['prior_annual'])))}: ask which is right; don't pick."))
        tcv = sum(r["fees"] for r in rows)
        final_end = [r for r in rows if r["end"]][-1]["end"]
        st = steps(opt.get("escalator_pct"), n - 1)
        prior = D(spec.get("prior_annual") or 0)
        v = base_vars(spec, opt)
        v.update({
            "years": n, "quote_arr": y1_total, "tcv": tcv, "prior_annual": prior, "adds_scope": bool(opt.get("adds_scope")) or bool(comps),
            "uplift_pct": float((y1 / prior - 1) * 100) if dt == "renewal" and prior else 0.0,
            "min_step_pct": float(min((series[i + 1] / series[i] - 1) * 100 for i in range(n - 1))) if n > 1 else 99.0,
            "all_flat": n > 1 and all(series[i + 1] == series[i] for i in range(n - 1)),
            "over_12_months": any(r["start"] and over_12_months(r["start"], r["end"]) for r in rows),
            "gap_aim": max(rnd(prior * (1 + D(str(RULES["aim_pct"])) / 100), "cents") - y1, D(0)) if prior else D(0),
        })
        for rate in RULES["gap_rates"]:
            sched = [y1_total]
            for _ in range(n - 1):
                sched.append(rnd(sched[-1] * (1 + D(str(rate)) / 100), "cents"))
            v[f"gap_{int(rate) if float(rate).is_integer() else rate}"] = sum(sched) - sum(series)
        fired = evaluate(v, checks)
        return {"name": opt["name"], "label": opt.get("label", ""), "deal_type": dt, "table": "fees",
                "rows": rows, "tcv": tcv, "year1_arr": y1_total, "final_end": final_end, "checks": checks,
                "approvals": fired, "lines": lines}

    # ---------------- add-on (gross / credit / net) ----------------
    ad = opt["addon"]
    a_start = d(ad["start"])
    periods = [(d(p["start"]), d(p["end"]), D(p["amount"])) for p in spec["existing_commitment"]]
    periods.sort()
    first = [p for p in periods if p[0] <= a_start <= p[1]]
    if not first:
        raise SystemExit(f"{opt['name']}: add-on start {ad['start']} isn't inside any existing-commitment period")
    idx = periods.index(first[0])
    ps, pe, _ = first[0]  # needed below by the hold-flat test (was assigned after its first use)
    later = periods[idx + 1:]
    n_full = len(later)
    # a_prices[0] = add-on annual price in the period the add-on starts in;
    # a_prices[k] = annual price in the k-th later period.
    if "prices" in ad:
        a_prices = [rnd(D(x), mode) for x in ad["prices"]]
        if len(a_prices) < n_full + 1:
            raise SystemExit(f"{opt['name']}: 'prices' needs {n_full + 1} values (start period + each later period)")
    else:
        if "hold_flat" not in ad:
            raise SystemExit(f"{opt['name']}: ask the requester choice Q1 (playbook section 1a) for {ad['name']}: "
                             "escalate it in its stub and first full year, or hold it flat? Set hold_flat.")
        base = rnd(D(ad["annual_price"]), mode)
        a_prices = [base]
        for k, s in enumerate(steps(ad.get("escalator_pct"), n_full)):
            hold = ad["hold_flat"] and k == 0 and a_start != ps
            a_prices.append(base if hold else rnd(a_prices[-1] * (1 + s / 100), mode))
    if a_start == ps:
        # add-on starts with a full period: no stub
        full = [first[0]] + later
        stub = None
    else:
        full = later
        pr = prorate(a_prices[0], ps, pe, a_start, pe)
        stub_amt = pr["prorated"]
        stub = {"service": f"{ad['name']} (Add-On)", "start": a_start, "end": pe, "gross": stub_amt, "tag": "Add-on",
                "credit": D(0), "net": stub_amt,
                "basis": f"deal-desk-price-proration: {money(a_prices[0])} x {pr['upsell_days']} / {pr['term_days']} days ({leap_note(pr)})"}
        rows.append(stub)
        lines.append({"name": f"{ad['name']} (prorated)", "sku": sku(opt, "addon"), "start": a_start, "end": pe, "price": stub_amt,
                      "billing": "One-time (dated stub before full years)" if full else "Annually (stub-only: Year 1? and Final year?)",
                      "year1": not full, "final": not full})
    price_iter = a_prices if stub is None else a_prices[1:]
    for i, (s, e, existing) in enumerate(full, start=1):
        ap = price_iter[i - 1]
        yr = i - 1 + int(opt.get("first_year_number", 1))
        rows.append({"service": f"{name_root} + {ad['name']} Yr. {yr}", "start": s, "end": e,
                     "gross": existing + ap, "credit": existing, "net": ap, "tag": "Add-on", "basis": f"existing {money(existing)} + add-on {money(ap)}"})
        lines.append({"name": f"{ad['name']} Year {i}", "sku": sku(opt, "addon"), "start": s, "end": e, "price": ap,
                      "billing": "Annually", "year1": i == 1, "final": i == len(full)})

    tot = {k: sum(r[k] for r in rows) for k in ("gross", "credit", "net")}
    assert tot["gross"] - tot["credit"] == tot["net"], "table doesn't tie"
    checks.append(("OK", f"Table ties: {money(tot['gross'])} - ({money(tot['credit'])}) = {money(tot['net'])}. Net Fees is what goes in the CRM."))
    y1_line = [l for l in lines if l["year1"]]
    v = base_vars(spec, opt)
    ast = [D(x) for x in (ad.get("escalator_pct") if isinstance(ad.get("escalator_pct"), list) else [ad.get("escalator_pct") or 0] * max(n_full, 1))]
    if "prices" in ad and len(a_prices) > 1:
        ast = [(a_prices[i + 1] / a_prices[i] - 1) * 100 for i in range(len(a_prices) - 1)]
    v.update({
        "years": len(full), "quote_arr": y1_line[0]["price"] if y1_line else a_prices[0], "tcv": tot["net"],
        "min_step_pct": float(min(ast)) if len(full) > 1 else 99.0,
        "all_flat": len(full) > 1 and all(x == 0 for x in ast),
        "over_12_months": any(over_12_months(r["start"], r["end"]) for r in rows),
        "addon_after_term": a_start > first[0][1],
        "gap_aim": D(0),
    })
    for rate in RULES["gap_rates"]:
        v[f"gap_{int(rate) if float(rate).is_integer() else rate}"] = D(0)
    if ad.get("has_price_floor"):
        v["floor_module_price"] = float(a_prices[0])
    fired = evaluate(v, checks)
    return {"name": opt["name"], "label": opt.get("label", ""), "deal_type": dt, "table": "gross_credit_net",
            "rows": rows, "totals": tot, "tcv": tot["net"], "year1_arr": y1_line[0]["price"] if y1_line else None,
            "final_end": rows[-1]["end"], "checks": checks, "approvals": fired, "lines": lines}


def render(res):
    out = [f"## {res['name']}: {res['label']}".rstrip(": ")]
    if res["table"] == "fees":
        out.append("| Service | Service Period Start | Service Period End | Fees |")
        out.append("|---|---|---|---|")
        for r in res["rows"]:
            out.append(f"| {r['service']} | {fmt(r['start']) if r['start'] else ''} | {fmt(r['end']) if r['end'] else ''} | {money(r['fees'])} |")
        out.append(f"| Total Contract Value: {money(res['tcv'])} | | | |")
    else:
        out.append("| Service | Service Period Start | Service Period End | Total Contract Value | Credit (Existing Commitment) | Net Fees |")
        out.append("|---|---|---|---|---|---|")
        for r in res["rows"]:
            out.append(f"| {r['service']} | {fmt(r['start'])} | {fmt(r['end'])} | {money(r['gross'])} | ({money(r['credit'])}) | {money(r['net'])} |")
        t = res["totals"]
        out.append(f"| Total | | | {money(t['gross'])} | ({money(t['credit'])}) | {money(t['net'])} |")
    out.append(f"\nFinal Service Period End: {fmt(res['final_end'])}. Year 1 ARR: {money(res['year1_arr']) if res['year1_arr'] is not None else 'n/a'}.")
    out.append("\nMath:")
    for r in res["rows"]:
        out.append(f"- {r['service']}: {r['basis']}")
    out.append("\nChecks:")
    for lvl, msg in res["checks"]:
        out.append(f"- [{lvl}] {msg}")
    out.append("\nCRM line plan (applied to the open deal on the requester's yes):")
    for l in res["lines"]:
        dates = f"{fmt(l['start'])}–{fmt(l['end'])}" if l["start"] else "no dates"
        flags = ", ".join(x for x, y in (("Year 1?", l["year1"]), ("Final year?", l["final"])) if y) or "no flags"
        out.append(f"- {l['name']} [{l.get('sku','')}]: {money(l['price'])}, {dates}, {l['billing']}, {flags}")
    return "\n".join(out)


def main():
    global RULES, TERM_DATES_CONFIRMED
    spec = json.load(open(sys.argv[1]))
    TERM_DATES_CONFIRMED = bool(spec.get("term_dates_confirmed"))
    RULES = json.load(open(sys.argv[2]))
    results = [build_option(spec, o) for o in spec["options"]]
    if "--json" in sys.argv:
        def enc(o):
            if isinstance(o, (date,)):
                return o.isoformat()
            if isinstance(o, Decimal):
                return str(o)
            raise TypeError(type(o))
        print(json.dumps(results, default=enc, indent=1))
        return
    print(f"# {spec.get('customer', '')} pricing options ({spec['deal_type']})\n")
    if len(results) > 1:
        print("| Option | Term | Year 1 | TCV | Ends | Needs |")
        print("|---|---|---|---|---|---|")
        for r in results:
            needs = sorted({a["approver"] for a in r["approvals"]}) or ["Pre-approved"]
            yrs = len([x for x in r["rows"] if x.get("start")])
            print(f"| {r['name']} {r['label']} | {yrs} period(s) | {money(r['year1_arr']) if r['year1_arr'] is not None else 'n/a'} | {money(r['tcv'])} | {fmt(r['final_end'])} | {', '.join(needs)} |")
        print()
    for r in results:
        print(render(r))
        print()


if __name__ == "__main__":
    main()
