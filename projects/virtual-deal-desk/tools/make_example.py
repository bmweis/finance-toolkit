#!/usr/bin/env python3
"""Rebuild the made-up example. Usage: python3 tools/make_example.py   (needs python-docx and openpyxl)

Every company, person, price and date here is invented. Change the story here, not in the files it writes.
"""
import copy, csv, json, os, subprocess, sys, tempfile
from datetime import date
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX, IN = os.path.join(KIT, "example"), os.path.join(KIT, "example", "inputs")
SKILLS = os.path.join(os.path.dirname(os.path.dirname(KIT)), "plugins", "deal-desk", "skills")
VENDOR, CUST = "Example Software, Inc.", "Sample Valley Water District"

SENT = {
    "payment": "3.2 Payment. Customer will pay each invoice within thirty (30) days of the invoice date.",
    "notice": "5.2 Security incidents. Vendor will notify Customer within seventy-two (72) hours after it confirms a security incident that affects Customer Data.",
    "cap": "6.1 Limit. Each party's total liability under this Agreement is limited to the fees paid in the twelve (12) months before the claim. This limit does not apply to fraud or willful misconduct.",
    "data": "6.2 Data claims. For claims that arise from a security incident, the limit in Section 6.1 is $500,000 instead.",
    "cause": "7.1 For cause. Either party may end this Agreement if the other materially breaches it and does not fix the breach within thirty (30) days after written notice.",
    "exit": "7.2 No other exit. Neither party may end this Agreement early except as Section 7.1 allows.",
    "logo": "8.1 Publicity. Vendor may list Customer by name and logo as a customer.",
    "contact": "Billing contact: ______________",
    "y3": "$44,944.00",
}
SIGNED = dict(SENT,
    payment="3.2 Payment. Customer will pay each invoice within forty (40) days of the invoice date.",
    notice="5.2 Security incidents. Vendor will notify Customer within forty-eight (48) hours after it confirms a security incident that affects Customer Data.",
    logo="8.1 Publicity. Vendor may list Customer by name and logo as a customer after Customer agrees in writing.",
    contact="Billing contact: Accounts Payable, ap@samplevalley.example")

# The customer's markup. Text, then what happened to it: "" same, "+" inserted, "-" deleted.
MARKUP = {
    "payment": [("3.2 Payment. Customer will pay each invoice within ", ""), ("thirty (30)", "-"), ("sixty (60)", "+"), (" days of the invoice date.", "")],
    "notice": [("5.2 Security incidents. Vendor will notify Customer within ", ""), ("seventy-two (72)", "-"), ("twenty-four (24)", "+"),
               (" hours after it confirms a security incident that affects Customer Data.", "")],
    "cap": [(SENT["cap"][:-1], ""), (", or to a breach of Section 5", "+"), (".", "")],
    "exit": [("7.2 ", ""), ("No other exit. Neither party may end this Agreement early except as Section 7.1 allows.", "-"),
             ("For convenience. Customer may end this Agreement at any time on sixty (60) days' written notice.", "+")],
    "logo": [("8.1 Publicity. Vendor may list Customer by name and logo as a customer", ""), (" after Customer agrees in writing", "+"), (".", "")],
}
# Two edits the customer made without tracking them. Only the clean text shows them.
UNTRACKED = {"cause": SENT["cause"].replace("thirty (30)", "ten (10)"), "y3": "$44,494.00"}


def agreement(path, c, title_note="", markup=None, comment=None, sign=None):
    doc = Document()
    doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Calibri", Pt(11)
    p = lambda t: doc.add_paragraph(t)

    def clause(key):
        para = doc.add_paragraph()
        if not markup or key not in markup:
            para.add_run(c[key])
            return para
        for i, (text, how) in enumerate(markup[key]):
            r = para.add_run(text)
            if how:
                wrap = OxmlElement("w:ins" if how == "+" else "w:del")
                for k, v in (("w:id", str(100 + i)), ("w:author", "Sample Valley Water Procurement"), ("w:date", "2026-06-04T10:00:00Z")):
                    wrap.set(qn(k), v)
                r._r.addprevious(wrap); wrap.append(r._r)
                if how == "-":
                    for t in r._r.findall(qn("w:t")):
                        t.tag = qn("w:delText"); t.set(qn("xml:space"), "preserve")
        return para

    doc.sections[0].footer.paragraphs[0].text = "Made-up example. Not a real agreement."
    doc.add_heading("Master Services Agreement", 0)
    if title_note:
        p(title_note)
    p(f"This Agreement is between {VENDOR} (\"Vendor\") and {CUST} (\"Customer\"). It starts July 1, 2026.")
    doc.add_heading("1. Services", 1)
    p("1.1 Vendor will provide the Services in Exhibit A.")
    doc.add_heading("2. Term", 1)
    p("2.1 Term. This Agreement runs for thirty-six (36) months, from July 1, 2026 through June 30, 2029.")
    p("2.2 Renewal. This Agreement does not renew automatically. It renews only if both parties sign a renewal.")
    p("2.3 Optional year. Customer may add a fourth year at $47,640.64 if it asks in writing by March 31, 2029.")
    doc.add_heading("3. Fees and payment", 1)
    p("3.1 Fees. The fees are in Exhibit A. Vendor invoices the first year and one-time fees at signature, and each later year in advance.")
    clause("payment")
    doc.add_heading("4. Service levels", 1)
    p("4.1 Exhibit B applies. Service credits are the only money remedy for downtime.")
    doc.add_heading("5. Data", 1)
    p("5.1 Customer owns Customer Data. Vendor uses it only to provide the Services.")
    clause("notice")
    doc.add_heading("6. Liability", 1)
    capp = clause("cap")
    clause("data")
    doc.add_heading("7. Ending the agreement", 1)
    clause("cause"); clause("exit")
    doc.add_heading("8. General", 1)
    clause("logo")
    p("8.2 Law. The law of Customer's state governs this Agreement.")
    p("8.3 This Agreement is the parties' whole agreement on its subject and replaces earlier discussions about it.")
    if comment:
        note = doc.add_comment(capp.runs[0], text=comment, author="Sample Valley Water Procurement", initials="SVW")
        note._comment_elm.set(qn("w:date"), "2026-06-04T10:00:00Z")

    doc.add_heading("Signatures", 1)
    p(f"{VENDOR}: {sign[0] if sign else '______________'}")
    p(f"{CUST}: {sign[1] if sign else '______________'}")

    doc.add_heading("Exhibit A: Order form", 1)
    rows = [("Service", "Service Period Start", "Service Period End", "Fees"),
            ("Platform Yr. 1", "07/01/2026", "06/30/2027", "$40,000.00"),
            ("Platform Yr. 2", "07/01/2027", "06/30/2028", "$42,400.00"),
            ("Platform Yr. 3", "07/01/2028", "06/30/2029", c["y3"]),
            ("Implementation", "", "", "$8,000.00"),
            ("Total Contract Value: $135,344.00", "", "", "")]
    t = doc.add_table(rows=0, cols=4); t.style = "Table Grid"
    for i, r in enumerate(rows):
        for cell, text in zip(t.add_row().cells, r):
            cell.text = text
            if i == 0:
                cell.paragraphs[0].runs[0].bold = True
    p("")
    t2 = doc.add_table(rows=1, cols=2); t2.style = "Table Grid"
    t2.rows[0].cells[0].text, t2.rows[0].cells[1].text = "Modules / Features Included", "Core platform\nSingle sign-on"
    p("")
    p(c["contact"])
    doc.add_heading("Exhibit B: SERVICE LEVEL AGREEMENT", 1)
    p("Vendor will keep the Services available 99.5% of each month. For each full hour below that, Customer may ask for a credit of 2% of that month's fees, up to 20%.")
    doc.core_properties.author = "Example"; doc.core_properties.comments = "Made-up example"
    doc.save(path)


# ---- the CRM, as it looked on three weekly runs ----
def line(product, label, kind, s, e, price, freq, y1, fin):
    return {"product": product, "label": label, "kind": kind, "start": s, "end": e, "list_price": price, "quantity": 1,
            "discount": 0, "billing_frequency": freq, "year1": y1, "final_year": fin}


CONTRACT = {"source": "signed-agreement.docx, signed 6/15/2026", "kind": "new", "start": "2026-07-01", "end": "2029-06-30",
            "term_months": 36, "auto_renew": False, "prior_end": None,
            "quotes": {"R7": "Customer may add a fourth year at $47,640.64 if it asks in writing by March 31, 2029.",
                       "R11": "This Agreement does not renew automatically.",
                       "R15": "from July 1, 2026 through June 30, 2029", "R16": "Exhibit A price table"},
            "lines": [{"product": "Platform", "kind": "subscription", "start": "2026-07-01", "end": "2027-06-30", "net": 40000},
                      {"product": "Platform", "kind": "subscription", "start": "2027-07-01", "end": "2028-06-30", "net": 42400},
                      {"product": "Platform", "kind": "subscription", "start": "2028-07-01", "end": "2029-06-30", "net": 44944},
                      {"product": "Implementation", "kind": "one_time", "start": None, "end": None, "net": 8000}]}
RIGHT = {"id": "D-1001", "name": f"{CUST}: Platform", "owner": "Account rep", "stage": "closed-won", "type": "new",
         "start": "2026-07-01", "end": "2029-06-30", "term_months": 36, "auto_renew": False, "amount": 40000, "one_time_fees": 8000,
         "contract_link": "signed-agreement.docx",
         "lines": [line("Platform", "Platform Year 1", "subscription", "2026-07-01", "2027-06-30", 40000, "Annual", True, False),
                   line("Platform", "Platform Year 2", "subscription", "2027-07-01", "2028-06-30", 42400, "Annual", False, False),
                   line("Platform", "Platform Year 3", "subscription", "2028-07-01", "2029-06-30", 44944, "Annual", False, True),
                   line("Implementation", "Implementation", "one_time", None, None, 8000, "One-time", False, False)]}


def crm_runs():
    wrong = copy.deepcopy(RIGHT)
    wrong.update(end="2029-07-01", auto_renew=True, amount=135344)
    ls = wrong["lines"]
    ls[2].update(list_price=44494, billing_frequency=None, final_year=False)
    ls[3].update(start="2026-07-01", end="2026-09-30")
    ls.append(line("Platform", "Platform Year 4 (optional)", "subscription", "2029-07-01", "2030-06-30", 47640.64, "Annual", False, True))
    later = copy.deepcopy(RIGHT)
    later["lines"][1]["list_price"] = 42000
    return [("2026-07-14", wrong), ("2026-07-21", RIGHT), ("2026-07-28", later)]


def dump(name, obj):
    with open(os.path.join(IN, name), "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False); f.write("\n")


def ledger():
    """Sixteen made-up contracts for develop-standards. Three are held back."""
    asks = {"Payment days": ("GGgGG.GG.g.....", "both"), "Breach notice": ("GPG.PH..G.....", "public"), "Liability cap": ("HHP.HH.........", "both"),
            "Termination for convenience": ("PH.P.H.........", "public"), "Logo use": ("GG.G..G........", "both"), "Governing law": ("...............", "both")}
    word = {"G": "given", "g": "given", "P": "partial", "H": "held"}
    with open(os.path.join(IN, "ledger.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["contract", "set", "segment", "clause", "asked", "outcome"])
        for i in range(16):
            for clause, (pat, _) in asks.items():
                k = pat[i] if i < len(pat) else "."
                w.writerow([f"Contract {i + 1:02d}", "holdout" if i in (3, 8, 13) else "build", "public" if i % 2 == 0 else "private", clause,
                            "no" if k == "." else "yes", word.get(k, "")])


# ---- the findings sheet, written from the check's own output ----
def findings_sheet():
    tmp = tempfile.mkdtemp(); state = os.path.join(tmp, "state.json")
    for n, (day, _) in enumerate(crm_runs(), 1):
        cmd = [sys.executable, os.path.join(SKILLS, "closed-won-check", "references", "check_deals.py"),
               os.path.join(IN, f"crm-run-{n}.json"), "--out", state, "--run-date", day] + (["--previous", state] if n > 1 else [])
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    s = json.load(open(state))
    wb = Workbook(); wb.remove(wb.active)

    def tab(name, note, head, rows, widths):
        ws = wb.create_sheet(name)
        ws["A1"] = note; ws["A1"].font = Font(italic=True, color="666666")
        ws.append([]); ws.append(head)
        for c in ws[3]:
            c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3A5F")
        for r in rows:
            ws.append(r)
        for i, wd in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = wd
        for row in ws.iter_rows(min_row=3):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A4"
        return ws

    tint = {"Open": "FFF2CC", "Regressed": "F8CBAD", "Fixed": "D9EAD3"}
    ws = tab("Findings", "Made-up example. One row per deal and rule. R4 means rule 4 in section 4 of the deal desk playbook.",
             ["ID", "Deal ID", "Deal", "Owner", "Rule", "What's wrong", "Evidence", "Fix", "Status", "First seen", "Last seen", "Fixed on", "Notes"],
             [[x[k] for k in ("id", "deal_id", "deal", "owner", "rule", "problem", "evidence", "fix", "status", "first_seen", "last_seen", "fixed_on", "notes")]
              for x in s["findings"]], [17, 9, 22, 12, 7, 42, 42, 42, 12, 12, 12, 12, 48])
    for r in ws.iter_rows(min_row=4):
        r[8].fill = PatternFill("solid", fgColor=tint.get(r[8].value, "FFFFFF"))
    tab("Fingerprints", "Made-up example. The last time each deal passed every rule.",
        ["Deal ID", "Deal", "Fingerprint", "Fields", "Last passed", "Last result"],
        [[k, v["deal"], v["fingerprint"], v["fields"], v["last_passed"], v["last_result"]] for k, v in s["fingerprints"].items()], [9, 26, 20, 90, 12, 15])
    tab("Runs", "Made-up example. One row per run.", ["Run date", "Type", "Deals checked", "Clean", "Opened", "Fixed", "Regressed"],
        [[r[k] for k in ("run_date", "type", "checked", "clean", "opened", "fixed", "regressed")] for r in s["runs"]], [12, 15, 14, 9, 9, 9, 11])
    tab("Release gate", "Made-up example. Only the monthly audit fills this in.", ["Month", "Audited through", "Released", "Released by", "Date"],
        [["July 2026", "", "No", "", ""]], [12, 16, 10, 14, 12])
    tab("Config", "Made-up example.", ["Setting", "Value"], [["Lag, business days", 3], ["Check runs on", "Tuesday"]], [22, 14])
    wb.save(os.path.join(EX, "findings-sheet.xlsx"))


def main():
    os.makedirs(IN, exist_ok=True)
    agreement(os.path.join(IN, "agreement-we-sent.docx"), SENT)
    agreement(os.path.join(EX, "customer-redline.docx"), dict(SENT, **UNTRACKED), markup=MARKUP,
              comment="Our IT office needs data breaches carved out of the limit.")
    agreement(os.path.join(EX, "signed-agreement.docx"), SIGNED, sign=("signed 6/15/2026, Chief Financial Officer", "signed 6/12/2026, VP Administration"))
    for n, (_, deal) in enumerate(crm_runs(), 1):
        dump(f"crm-run-{n}.json", [{"deal": deal, "contract": CONTRACT}])
    dump("billing.json", {"note": "What the billing system shows for D-1001", "customer": CUST, "start": "2026-07-01", "end": "2029-06-30", "term_months": 36,
                          "years": [{"start": "2026-07-01", "amount": 40000, "status": "Paid"}, {"start": "2027-07-01", "amount": 42000, "status": "Scheduled"},
                                    {"start": "2028-07-01", "amount": 44944, "status": "Scheduled"}],
                          "one_time": [{"item": "Implementation", "amount": 8000, "status": "Paid"}]})
    dump("pricing-new-deal.json", {"deal_type": "new", "customer": CUST, "paper": "entity-a", "original_net_days": 30, "options": [
        {"name": "Option 1", "label": "3 years, 6% a year", "start": "2026-07-01", "years": 3, "year1_price": 40000, "escalator_pct": 6,
         "service_name": "Platform", "one_time": [{"name": "Implementation", "amount": 8000}]},
        {"name": "Option 2", "label": "3 years, flat, Net 60", "start": "2026-07-01", "years": 3, "year1_price": 40000, "escalator_pct": 0,
         "service_name": "Platform", "payment_net_days": 60, "one_time": [{"name": "Implementation", "amount": 8000}]}]})
    dump("pricing-add-on.json", {"deal_type": "addon", "customer": CUST, "paper": "entity-a", "existing_commitment": [
        {"start": l["start"], "end": l["end"], "amount": l["net"]} for l in CONTRACT["lines"][:3]], "options": [
        {"name": "Add-on", "label": "Analytics from 11/1/2026", "service_name": "Platform", "first_year_number": 2,
         "addon": {"name": "Analytics", "start": "2026-11-01", "annual_price": 6000, "escalator_pct": 6, "hold_flat": True}}]})
    dump("draft-check.json", {"deal": {"kind": "msa", "customer": CUST, "title_must_contain": ["Master Services Agreement"], "tcv": "135344.00"},
        "standards": {"source": "contract-positions-playbook sections 2, 4 and 5; deal-desk-playbook section 3; read for this example",
                      "required_sentences": ["This Agreement is the parties' whole agreement on its subject and replaces earlier discussions about it."],
                      "entity_name": VENDOR, "stale_names": ["Example Software LLC"], "placeholder_patterns": [r"\[[A-Z][A-Z /]+\]"],
                      "blank_ok_labels": [VENDOR + ":", CUST + ":"], "must_fill_labels": ["Billing contact:"], "required_modules": ["Core platform"],
                      "max_period_months": 12, "price_table_must_have": ["Service Period Start", "Service Period End"]}})
    ledger(); findings_sheet()


if __name__ == "__main__":
    main()
