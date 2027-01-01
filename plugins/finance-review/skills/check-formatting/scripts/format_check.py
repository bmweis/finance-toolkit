#!/usr/bin/env python3
"""Find formatting left behind when cells were moved, inserted or written over. Reads only.

  format_check.py AFTER                     one file: errant fills, leftovers, wrong font colors, broken rules
  format_check.py AFTER --before BEFORE     also lists every cell whose format changed
  format_check.py AFTER --twin OTHER        two copies that should match: formulas, formats, rules, charts
  --rows "Tab!12:40"                        look only at these rows (repeat as needed)
  --values                                  with --twin, compare shown values too

Files: .xlsx, or a saved Google Sheets answer (get_spreadsheet) with sheets.properties.title, data.startRow,
data.startColumn, userEnteredValue, formattedValue, userEnteredFormat, conditionalFormats and charts.
PASS and FAIL are printed. REVIEW means a person decides."""
import argparse, json, re, sys
from collections import Counter, defaultdict

COLORS = {'typed': {'0000FF'}, 'link': {'009B00', '009A00'}, 'file': {'FF0000'}}      # change to the house palette
COUNT = r'\b(leads|mqls|deals|wins|logos|customers|sites|opportunities|meetings|heads|headcount|hc)\b'      # rows that count whole things
NOT_COUNT = r'%|\$|\brate|share|\bper\b|cost|conversion|acv|arr\b|size|term|fee|commission|unrounded|before rounding|average|÷|attach'
HEAD = {'FFFFFF'}                                                                    # white text on a header band is never judged

def hx(c):
    if not c: return None
    c = c.get('rgbColor', c) if isinstance(c, dict) else c
    return '%02X%02X%02X' % tuple(round(255 * c.get(k, 0)) for k in ('red', 'green', 'blue'))

def col(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s

def from_json(path):
    d = json.load(open(path)); d = d.get('content', d); out = {}
    for s in d['sheets']:
        cells = {}
        for b in s.get('data', []):
            for i, r in enumerate(b.get('rowData', [])):
                for j, c in enumerate(r.get('values', [])):
                    f = c.get('userEnteredFormat', {}); t = f.get('textFormat', {}); u = c.get('userEnteredValue', {})
                    v = next(iter(u.values()), None)
                    cells[b.get('startRow', 0) + i + 1, b.get('startColumn', 0) + j + 1] = dict(
                        v=v, num='numberValue' in u, shown=c.get('formattedValue'), raw=c.get('effectiveValue', {}).get('numberValue'),
                        fill=hx(f.get('backgroundColorStyle') or f.get('backgroundColor')), font=hx(t.get('foregroundColorStyle') or t.get('foregroundColor')),
                        bold=bool(t.get('bold')), ital=bool(t.get('italic')), nf=f.get('numberFormat', {}).get('pattern'), edge=tuple(sorted(k for k, x in f.get('borders', {}).items() if x.get('style', 'NONE') != 'NONE')))
        rules = [dict(ranges=[(g.get('startRowIndex', 0) + 1, g.get('endRowIndex', 10**6), g.get('startColumnIndex', 0) + 1, g.get('endColumnIndex', 10**4)) for g in r.get('ranges', [])], rule=json.dumps(r.get('booleanRule') or r.get('gradientRule'), sort_keys=True)) for r in s.get('conditionalFormats', [])]
        out[s['properties']['title']] = dict(cells=cells, rules=rules, charts=s.get('charts', []))
    return out

def from_xlsx(path):
    import openpyxl
    wb = openpyxl.load_workbook(path); out = {}
    def rgb(c): return c.rgb[-6:] if c is not None and isinstance(c.rgb, str) else None
    for w in wb.worksheets:
        cells = {}
        for r in w.iter_rows():
            for c in r:
                if c.value is None and not c.has_style: continue
                cells[c.row, c.column] = dict(v=c.value, num=isinstance(c.value, (int, float)), shown=None, raw=c.value if isinstance(c.value, (int, float)) else None, fill=rgb(c.fill.fgColor) if c.fill.fill_type else None, font=rgb(c.font.color) if c.font.color else None,
                    bold=bool(c.font.b), ital=bool(c.font.i), nf=None if c.number_format == 'General' else c.number_format, edge=tuple(k for k in ('bottom', 'left', 'right', 'top') if getattr(c.border, k) and getattr(c.border, k).style))
        rules = [dict(ranges=[(g.min_row, g.max_row, g.min_col, g.max_col) for g in cr.sqref.ranges], rule=json.dumps([x.type, x.operator, x.formula])) for cr, rs in w.conditional_formatting._cf_rules.items() for x in rs]
        out[w.title] = dict(cells=cells, rules=rules, charts=[])
    return out

load = lambda p: from_xlsx(p) if p.lower().endswith(('.xlsx', '.xlsm')) else from_json(p)
LOOK = ('fill', 'font', 'bold', 'ital', 'nf', 'edge')
white = lambda f: f in (None, 'FFFFFF')
isf = lambda c: isinstance(c['v'], str) and c['v'].startswith('=')

def one_file(book, keep):
    out = []
    for tab, s in book.items():
        rows = defaultdict(dict)
        for (r, c), x in s['cells'].items():
            if keep(tab, r): rows[r][c] = x
        for r, cs in rows.items():
            full = {c: x for c, x in cs.items() if x['v'] not in (None, '')}
            if not full:
                dirty = [c for c, x in cs.items() if not white(x['fill'])]
                if dirty: out.append(('REVIEW', 'empty row still shaded', tab, f'row {r}', f'{len(dirty)} cells'))
                continue
            label = next((full[c]['v'] for c in sorted(full) if c <= 4 and isinstance(full[c]['v'], str) and not isf(full[c])), '')
            if re.search(COUNT, label, re.I) and not re.search(NOT_COUNT, label, re.I):
                part = [c for c, x in full.items() if isinstance(x.get('raw'), (int, float)) and abs(x['raw'] - round(x['raw'])) > 1e-6]
                if part: out.append(('REVIEW', 'count is not a whole number', tab, f'{col(min(part))}{r}', f'{label.strip()[:40]}, {len(part)} cells'))
            run = [c for c in sorted(full) if c > 2]                                   # past the label column
            if len(run) >= 4:
                for key, what in (('fill', 'fill'), ('nf', 'number format'), ('bold', 'bold')):
                    n = Counter(full[c][key] if key != 'fill' or not white(full[c]['fill']) else None for c in run if full[c]['num'] or isf(full[c]))
                    if len(n) < 2: continue
                    top, k = n.most_common(1)[0]
                    odd = [c for c in run if (full[c]['num'] or isf(full[c])) and (None if key == 'fill' and white(full[c]['fill']) else full[c][key]) != top]
                    if len(odd) <= 2 and k >= 4 * len(odd): out.append(('FAIL', f'one-off {what}', tab, ', '.join(f'{col(c)}{r}' for c in odd), 'the rest of the row differs'))
            for c, x in full.items():
                if x['font'] in HEAD or not white(x['fill']): continue
                if x['num'] and x['font'] not in COLORS['typed'] and isinstance(x['v'], (int, float)) and c > 2: out.append(('REVIEW', 'typed number not in input color', tab, f'{col(c)}{r}', str(x['v'])[:20]))
                elif isf(x) and x['font'] in COLORS['typed'] and not re.search(r'(?<![A-Za-z$:!\d.])\d+(?:\.\d+)?(?![\d:A-Za-z!])', re.sub(r'"[^"]*"|\'[^\']*\'|\$?[A-Z]{1,3}\$?\d+', '', x['v'])): out.append(('FAIL', 'formula in input color', tab, f'{col(c)}{r}', x['v'][:50]))
        seen = {}
        for i, r in enumerate(s['rules']):
            if '#REF' in r['rule']: out.append(('FAIL', 'conditional format points at a deleted cell', tab, f'rule {i+1}', r['rule'][:80]))
            if len(r['ranges']) > 5: out.append(('REVIEW', 'conditional format split into pieces', tab, f'rule {i+1}', f"{len(r['ranges'])} ranges: rows were moved or inserted through it"))
            if r['rule'] in seen: out.append(('REVIEW', 'same conditional format twice', tab, f"rules {seen[r['rule']]} and {i+1}", ''))
            seen.setdefault(r['rule'], i + 1)
        for c in s['charts']:
            sp = c.get('spec', {}); b = sp.get('basicChart')
            if b:
                n = sum(not (x.get('colorStyle') or x.get('color')) for x in b.get('series', []))
                if n: out.append(('FAIL', 'chart series lost its color', tab, sp.get('title', '?'), f'{n} series: send the settings again'))
    return out

def compare(a, b, keep, keys, words, charts):
    out = []
    for tab in a:
        if tab not in b: out.append(('REVIEW', 'tab only in one file', tab, '', '')); continue
        A, B = a[tab]['cells'], b[tab]['cells']; hit = defaultdict(list); no = dict.fromkeys(LOOK); no.update(v=None, shown=None, bold=False, ital=False, edge=())
        for k in set(A) | set(B):
            if not keep(tab, k[0]): continue
            x, y = A.get(k, no), B.get(k, no)
            for q in keys:
                if x[q] != y[q] and not (q == 'fill' and white(x[q]) and white(y[q])): hit[q].append(k)
        for q, ks in hit.items():
            ks.sort(); out.append(('REVIEW' if words == 'changed' else 'FAIL', f'{NAMES[q]} {words}', tab, ', '.join(f'{col(c)}{r}' for r, c in ks[:6]) + (' …' if len(ks) > 6 else ''), f'{len(ks)} cells'))
        if [r['rule'] for r in a[tab]['rules']] != [r['rule'] for r in b[tab]['rules']] or [r['ranges'] for r in a[tab]['rules']] != [r['ranges'] for r in b[tab]['rules']]: out.append(('REVIEW', f'conditional formats {words}', tab, '', ''))
        if charts:
            def spec(c):
                t = json.dumps(c.get('spec', {}), sort_keys=True); return re.sub(r'-?\d+\.\d+', lambda m: f'{float(m[0]):.2f}', t)
            P, Q = ({c.get('spec', {}).get('title', '?'): spec(c) for c in z[tab]['charts']} for z in (a, b))
            for t in sorted(set(P) | set(Q)):
                if P.get(t) != Q.get(t): out.append(('FAIL', 'chart only in one file' if None in (P.get(t), Q.get(t)) else 'chart settings differ', tab, t, ''))
    return out
NAMES = dict(fill='fill', font='font color', bold='bold', ital='italic', nf='number format', edge='borders', v='content', shown='shown value')

def main():
    p = argparse.ArgumentParser(); p.add_argument('after'); p.add_argument('--before'); p.add_argument('--twin'); p.add_argument('--rows', action='append', default=[]); p.add_argument('--values', action='store_true'); a = p.parse_args()
    want = [(m[1].strip("'"), int(m[2]), int(m[3] or m[2])) for m in (re.match(r"(.+)!(\d+)(?::(\d+))?$", x) for x in a.rows)]
    keep = lambda tab, r: not want or any(tab == t and lo <= r <= hi for t, lo, hi in want)
    now = load(a.after); found = one_file(now, keep)
    if a.before: found += compare(now, load(a.before), keep, LOOK, 'changed', False)
    if a.twin: found += compare(now, load(a.twin), keep, LOOK + ('v',) + (('shown',) if a.values else ()), 'differs', True)
    g = defaultdict(list)
    for lvl, what, tab, where, note in found: g[lvl, what, tab].append((where, note))
    for (lvl, what, tab), xs in sorted(g.items()): print(f'{lvl:7}{tab}: {what} ({len(xs)}): ' + '; '.join(w + (f' [{n}]' if n else '') for w, n in xs[:5]) + (' …' if len(xs) > 5 else ''))
    fails = sum(k[0] == 'FAIL' for k in g); n = sum(1 for t, s in now.items() for r, c in s['cells'] if keep(t, r))
    print(f"\n{'FAIL' if fails else 'PASS'}: {n:,} cells, {sum(len(s['charts']) for s in now.values())} charts, {fails} to fix, {len(g) - fails} to look at"); return 1 if fails else 0
if __name__ == '__main__': sys.exit(main())
