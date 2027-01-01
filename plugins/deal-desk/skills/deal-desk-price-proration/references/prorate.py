"""Exact-day proration. Usage: python3 prorate.py PRICE TERM_START TERM_END UPSELL_START UPSELL_END (dates YYYY-MM-DD)."""
import sys
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

def has_feb29(a, b):
    return any(date(y, 2, 29) >= a and date(y, 2, 29) <= b
               for y in range(a.year, b.year + 1)
               if (y % 4 == 0 and y % 100 != 0) or y % 400 == 0)

def prorate(price, ts, te, us, ue):
    price = Decimal(str(price))
    issues, warnings = [], []
    if us > ue: issues.append("upsell start is after upsell end")
    if us < ts or us > te: issues.append("upsell start is outside the term")
    if ue > te: issues.append("upsell end is after the term end (out of scope)")
    term_days = (te - ts).days + 1
    up_days = (ue - us).days + 1
    if not 360 <= term_days <= 370: issues.append(f"term is {term_days} days, not about a year")
    else:
        # A contract year normally ends the day before its anniversary. One day short is a likely typo (e.g. 6/1-5/30).
        try:
            anniv = ts.replace(year=ts.year + 1)
        except ValueError:  # term starts Feb 29
            anniv = date(ts.year + 1, 3, 1)
        if te != anniv - timedelta(days=1):
            warnings.append(f"term ends {te.isoformat()}, not the day before its anniversary "
                          f"({(anniv - timedelta(days=1)).isoformat()}): possible typo, confirm the dates")
    pro = (price * up_days / term_days).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return dict(term_days=term_days, upsell_days=up_days, prorated=pro, not_charged=price - pro,
                not_charged_days=term_days - up_days, term_feb29=has_feb29(ts, te),
                upsell_feb29=has_feb29(us, ue), ends_short=ue < te, issues=issues, warnings=warnings)

if __name__ == "__main__":
    p = sys.argv[1]; d = [date.fromisoformat(x) for x in sys.argv[2:6]]
    for k, v in prorate(p, *d).items(): print(f"{k}: {v}")
