#!/usr/bin/env python3
"""Forecast against actual, by driver and month. Applies the two-month rule.

  pace.py counts.json

{"short": 0.10, "asof": "2026-06-24",
 "drivers": [{"name": "Deals qualified", "good": "up", "fmt": "num",
   "months": [["May-26", 100, 80], ["Jun-26", 100, 60, "2026-06-30"]]}]}      name, forecast, actual. A fourth value is the last day of a month still open.

short     how far under forecast counts as a miss. Ask the owner. 0.10 is a starting point
good      up (more is better) or down (less is better, such as churn or cost)
Exit 1 when a driver has missed two months in a row.
"""
import datetime, json, math, sys

def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    d = json.load(open(sys.argv[1], encoding='utf8')); tol = d.get('short', .10); decide = []
    day = datetime.date.fromisoformat(d['asof']) if d.get('asof') else None
    print('| Driver | ' + ' | '.join(['Month', 'Forecast', 'Actual', 'Read']) + ' |\n|---|---|---|---|---|')
    for x in d['drivers']:
        up = x.get('good', 'up') == 'up'; whole = x.get('fmt', 'num') == 'num'; run = 0; q = lambda v: f'{v:,.0f}' if whole else f'{v:.1%}'
        for m in x['months']:
            name, plan, act = m[:3]; end = datetime.date.fromisoformat(m[3]) if len(m) > 3 and m[3] else None
            if act is None: print(f"| {x['name']} | {name} | {q(plan)} | – | No actual yet |"); continue
            floor = plan * (1 - tol) if up else plan * (1 + tol); miss = act < floor - 1e-9 if up else act > floor + 1e-9
            still = end and day and day < end
            if still and miss and up:
                need = math.ceil(floor - 1e-9) if whole else floor
                read = f'Open, {(end - day).days} days left. Needs {q(need)} to avoid a miss' + (', which would be two in a row' if run else '')
            elif still and not miss and up: read = 'Open, already in range'; run = 0
            elif still: read = 'Open'
            elif miss: run += 1; read = 'Short' if run == 1 else f'Short, {run} in a row: decide'
            else: run = 0; read = 'On forecast' if abs(act - plan) <= abs(plan) * tol else 'Ahead' if up else 'Better than forecast'
            print(f"| {x['name']} | {name} | {q(plan)} | {q(act)} | {read} |")
        if run >= 2: decide.append(x['name'])
    print('\nDecide: ' + (', '.join(decide) if decide else 'nothing has missed two months in a row.'))
    sys.exit(1 if decide else 0)
if __name__ == '__main__': main()
