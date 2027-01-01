#!/usr/bin/env python3
"""Rank a model's drivers by how far they move the numbers that matter.

  driver_impact.py SOURCE... --spec spec.json [--out result.json] [--list]

SOURCE  an .xlsx file, a backup folder of .tsv files, or saved get_spreadsheet answers
        (title, startRow, startColumn, userEnteredValue, effectiveValue). The source is never changed: it works on a copy.
--list  show the drivers it would test and stop. Run this first.
--out   saves after each driver and picks up where it stopped. Delete it to start again.

spec.json
{"nudge": 0.10, "major": 1.0, "minor": 0.1,                 sizes are in points. Shown are the defaults
 "outputs": [{"name": "Revenue", "is": "revenue", "tab": "Summary", "row": "Revenue", "col": "FY2027"}],
      is    arr, revenue, margin (a rate), ebitda or cash. revenue is required: it is the yardstick for ebitda and cash
      later true for a year after the one you score. It never ranks a driver, but it shows which ones only matter later
      row   the label, or [label, 2] for its second match. col is a year header (FY2027), a month (2027-12) or a letter
 "driver_tabs": ["Drivers"],                                 every typed row on tabs that start with these words
 "drivers": [{"name": "Win rate", "tab": "Drivers", "row": "Win rate", "cols": "2027-01:2027-12",
              "recent": 0.40, "last_year": 0.45, "plan": 0.50}],   extra rows, or a better name for one found above.
                                                              recent, last_year and plan are optional: actuals beside the plan
                                                              "under": "Salary" in place of row takes the typed numbers below that heading
 "history": "review.json",                                    fills recent, last_year and plan from review-model, matched by name
 "skip": ["Exchange rate as of"],                              labels to leave out
 "rename": {"EUR": "Euro exchange rate"}}                     clearer names for labels that only make sense in their block

How it scores: each driver goes up, then down, by the nudge. ARR moves are a percent of ARR. Everything else is a percent of
revenue, so a point means the same thing in every column. A driver's score is its largest move.
Needs LibreOffice.
"""
import argparse, collections, glob, json, math, os, re, subprocess, sys, tempfile, time, zipfile
from xml.sax.saxutils import escape

NUM = re.compile(r'-?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?$', re.I)
CANT = re.compile(r'\b(ARRAYFORMULA|FILTER|QUERY|UNIQUE|SORTN?|IMPORT\w+|GOOGLEFINANCE|LAMBDA|MAP|BYROW|BYCOL|REDUCE|SCAN|XLOOKUP|XMATCH|SPLIT|FLATTEN|SEQUENCE|TOCOL|TOROW|VSTACK|HSTACK|TAKE|DROP|REGEX\w+|ARRAY_CONSTRAIN|SPARKLINE)\(')

CTRL = re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f]'); DEFINED = {}

year = lambda v: v == int(v) and 1990 <= v <= 2100
def n2l(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s
def l2n(s):
    n = 0
    for ch in s.upper(): n = n * 26 + ord(ch) - 64
    return n

# ---------------------------------------------------------------- reading
def typed(v):
    if not v: return None
    k, x = next(iter(v.items()))
    if k == 'errorValue': return ('e', '#N/A')
    return ('f' if k == 'formulaValue' else 'b' if k == 'boolValue' else 'n' if k == 'numberValue' else 's', x)
def cell(s):
    if s == '': return None
    if s[0] == "'": return ('s', s[1:])
    if s[0] == '=': return ('f', s)
    if s in ('TRUE', 'FALSE'): return ('b', s == 'TRUE')
    if NUM.match(s): return ('n', float(s))
    return ('e', s) if s[0] == '#' and s.isupper() else ('s', s)
unesc = lambda s: re.sub(r'\\(.)', lambda m: {'t': '\t', 'n': '\n', 'r': '\r'}.get(m[1], m[1]), s)

def named(d):                                      # Google keeps named ranges as grid numbers
    T = {x['properties'].get('sheetId', 0): x['properties']['title'] for x in d.get('sheets', [])}
    for n in d.get('namedRanges', []):
        g = n['range']; t = T.get(g.get('sheetId', 0))
        if not t or 'endRowIndex' not in g or 'endColumnIndex' not in g: continue
        a, b = (f"${n2l(c)}${r}" for c, r in ((g.get('startColumnIndex', 0) + 1, g.get('startRowIndex', 0) + 1), (g['endColumnIndex'], g['endRowIndex'])))
        q = t.replace("'", "''"); DEFINED[n['name']] = f"'{q}'!{a}" + ('' if a == b else ':' + b)

def load(paths):                                   # {tab: {(row, col): (entered, shown)}}
    M = collections.OrderedDict()
    for p in paths:
        if os.path.isdir(p):
            y = os.path.join(p, '_layout.json')
            if os.path.exists(y): d = json.load(open(y, encoding='utf8')); named(d.get('content', d))
            for f in sorted(glob.glob(os.path.join(p, '*.tsv'))):
                L = open(f, encoding='utf8').read().split('\n'); t = M.setdefault(L[0][2:], {})
                for q in (x.split('\t') for x in L[1:] if x):
                    if q[1] == '^': sys.exit(f'{L[0][2:]} is packed in this backup. Restore it to .xlsx first.')
                    a = re.fullmatch(r'([A-Z]+)(\d+)', q[0]); u = cell(unesc(q[1])); e = cell(unesc(q[2])) if len(q) > 2 and q[2] else u
                    t[int(a[2]), l2n(a[1])] = (u, e)
        elif p.endswith('.xlsx'):
            import openpyxl, datetime
            A, B = openpyxl.load_workbook(p), openpyxl.load_workbook(p, data_only=True)
            def c(v, f=False):
                if v is None: return None
                if isinstance(v, bool): return ('b', v)
                if isinstance(v, (int, float)): return ('n', float(v))
                if isinstance(v, datetime.datetime): return ('d', (v - datetime.datetime(1899, 12, 30)).days)
                v = str(getattr(v, 'text', v)); return ('f', re.sub(r'_xlfn\.|_xlws\.|_xlpm\.', '', v)) if f and v[:1] == '=' else ('e', v) if v[:1] == '#' else ('s', v)
            DEFINED.update({k: v.attr_text for k, v in A.defined_names.items() if v.attr_text and '#REF' not in v.attr_text and not k.startswith('_')})
            for w in A.worksheets:
                t = M.setdefault(w.title, {})
                for row in w.iter_rows():
                    for x in row:
                        if x.value is not None: t[x.row, x.column] = (c(x.value, True), c(B[w.title].cell(x.row, x.column).value))
        else:
            d = json.load(open(p, encoding='utf8')); d = d.get('content', d); named(d)
            for s in d['sheets']:
                t = M.setdefault(s['properties']['title'], {})
                for g in s.get('data', []):
                    for i, row in enumerate(g.get('rowData', [])):
                        for j, v in enumerate(row.get('values', [])):
                            u, e = typed(v.get('userEnteredValue')), typed(v.get('effectiveValue'))
                            if u or e: t[g.get('startRow', 0) + 1 + i, g.get('startColumn', 0) + 1 + j] = (u, e)
    return M

# ---------------------------------------------------------------- a plain copy LibreOffice can calculate
TOK = re.compile(r'''"(?:[^"]|"")*"|'(?:[^']|'')*'|[A-Za-z_\\][\w.]*|[(),{}]|[^"'A-Za-z_\\(),{}]+''')
def unlet(f):
    """LET(a, x, a+1) becomes ((x)+1). LibreOffice before 24.8 has no LET."""
    T = TOK.findall(f)
    def args(i):                                   # T[i] is "(" -> the arguments and the index after ")"
        out, cur, d = [], [], 0
        while True:
            t = T2[i]
            if t in '({' and t: d += 1
            if t in ')}' and t: d -= 1
            if d == 0: out.append(cur); return out, i + 1
            if t == ',' and d == 1: out.append(cur); cur = []
            elif not (t == '(' and d == 1): cur.append(t)
            i += 1
    while True:
        i = next((k for k in range(len(T) - 1, -1, -1) if T[k].upper() == 'LET' and k + 1 < len(T) and T[k + 1] == '('), None)   # innermost first
        if i is None: return ''.join(T)
        T2 = T; a, end = args(i + 1); names = {}
        def sub(x):
            o = []
            for k, t in enumerate(x):
                nxt = x[k + 1] if k + 1 < len(x) else ''
                prev = x[k - 1] if k else ''
                hit = names.get(t.lower()) if nxt[:1] not in ('(', '!') and prev[-1:] not in ('$', '!', ':') and nxt[:1] != '$' else None
                o += hit if hit else [t]
            return o
        for k in range(0, len(a) - 1, 2):
            names[''.join(a[k]).strip().lower()] = ['('] + sub(a[k + 1]) + [')'] if len(a[k + 1]) != 1 else sub(a[k + 1])
        T = T[:i] + ['('] + sub(a[-1]) + [')'] + T[end:]
        if len(T) > 60000: raise ValueError('too long')

NEW = re.compile(r'(?<![\w.])(IFNA|IFS|SWITCH|MINIFS|MAXIFS|CONCAT|TEXTJOIN|XOR|DAYS|NUMBERVALUE|ISFORMULA|SHEETS?|CEILING\.MATH|FLOOR\.MATH|STDEV\.[SP]|VAR\.[SP]|PERCENTILE\.(?:INC|EXC)|QUARTILE\.(?:INC|EXC)|RANK\.(?:EQ|AVG)|NORM\.S?\.?(?:DIST|INV)|FORECAST\.LINEAR)(?=\()', re.I)
def close(f):
    p = re.split(r'''("(?:[^"]|"")*"|'(?:[^']|'')*')''', f)
    p[::2] = [re.sub(r'(?<![A-Za-z0-9_.$])(\$?[A-Z]{1,3}\$?\d+:\$?[A-Z]{1,3})(?![A-Za-z0-9_.$(!:])', r'\g<1>$1048576', NEW.sub(lambda m: '_xlfn.' + m[1].upper(), x)) for x in p[::2]]
    return ''.join(p)

def write(M, dest, need=None):
    held = collections.Counter(); names = {t: re.sub(r'[\[\]:*?/\\]', '_', t)[:31] for t in M}
    def val(r, c, v):
        a = f'{n2l(c)}{r}'
        if v is None: return ''
        k, x = v
        if k in 'nd': return f'<c r="{a}"><v>{x!r}</v></c>'
        if k == 'b': return f'<c r="{a}" t="b"><v>{int(x)}</v></c>'
        if k == 'e': return f'<c r="{a}"><f>NA()</f></c>'
        return f'<c r="{a}" t="inlineStr"><is><t xml:space="preserve">{escape(CTRL.sub('', str(x)))}</t></is></c>'
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        T = list(M); ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
        z.writestr('[Content_Types].xml', '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>' + ''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1, len(T) + 1)) + '</Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr('xl/workbook.xml', f'<?xml version="1.0"?><workbook {ns}><sheets>' + ''.join(f'<sheet name="{escape(names[t], {chr(34): "&quot;"})}" sheetId="{i}" r:id="rId{i}"/>' for i, t in enumerate(T, 1)) + '</sheets>' + ('<definedNames>' + ''.join(f'<definedName name="{k}">{escape(v)}</definedName>' for k, v in DEFINED.items()) + '</definedNames>' if DEFINED else '') + '</workbook>')
        z.writestr('xl/_rels/workbook.xml.rels', '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, len(T) + 1)) + '</Relationships>')
        for i, t in enumerate(T, 1):
            by = collections.defaultdict(list)
            for (r, c), v in M[t].items(): by[r].append((c, v))
            with z.open(f'xl/worksheets/sheet{i}.xml', 'w') as h:
                h.write(f'<?xml version="1.0"?><worksheet {ns}><sheetData>'.encode())
                for r in sorted(by):
                    o = [f'<row r="{r}">']
                    for c, (u, e) in sorted(by[r], key=lambda x: x[0]):
                        if u and u[0] == 'f' and need is not None and (r, c) not in need[t]: o.append(val(r, c, e))
                        elif u and u[0] == 'f':
                            f = u[1][1:]
                            try:
                                if CANT.search(f.upper()): raise ValueError
                                if re.search(r'\bLET\(', f, re.I): f = unlet(f)
                                if len(f) > 30000: raise ValueError
                                o.append(f'<c r="{n2l(c)}{r}"><f>{escape(close(f))}</f></c>')
                            except ValueError: held[t] += 1; o.append(val(r, c, e))
                        else: o.append(val(r, c, u or e))
                    o.append('</row>'); h.write(''.join(o).encode('utf8'))
                h.write(b'</sheetData></worksheet>')
    return names, held

# ---------------------------------------------------------------- finding rows and columns
def text(v): return v[1].strip() if v and v[0] == 's' else ''
def label(t, r):
    first = min((c for c in range(1, 12) if (r, c) in t and t[r, c][1] and t[r, c][1][0] == 'n'), default=12)
    words = [x for x in (text(t[r, c][1]) for c in range(1, first) if (r, c) in t) if re.search('[A-Za-z]', x)]
    return next(iter([x for x in words if not re.fullmatch(r'[a-z]+_\w+', x)] or words), '')[:90]
def find_row(t, want):
    w, n = (want, 1) if isinstance(want, str) else want
    hit = sorted({r for (r, c), (u, e) in t.items() if c < 8 and text(e).lower().startswith(w.lower())}); exact = sorted({r for r in hit if any(text(t.get((r, c), (0, None))[1]).lower() == w.lower() for c in range(1, 8))})
    hit = exact if len(exact) >= n else hit
    if len(hit) < n: raise KeyError(f'no row "{w}"')
    return hit[n - 1]
def find_col(t, want):
    if re.fullmatch(r'[A-Z]{1,3}', want): return l2n(want)
    y = re.fullmatch(r'(?:FY|CY)?\s?(20\d\d)[AEFB]?', want); m = re.fullmatch(r'(20\d\d)-(\d\d)', want)
    for (r, c), (u, e) in sorted(t.items()):
        if r > 12 or not e: continue
        if y and e[0] == 's' and re.fullmatch(r'(?:FY|CY)\s?' + y[1] + r'\s?[AEFB]?', e[1].strip()): return c
        if m and e[0] in 'nd' and 36000 < e[1] < 60000:
            import datetime; d = datetime.date(1899, 12, 30) + datetime.timedelta(e[1])
            if (d.year, d.month) == (int(m[1]), int(m[2])): return c
    raise KeyError(f'no column "{want}"')

def drivers(M, S):
    out = collections.OrderedDict(); skip = [s.lower() for s in S.get('skip', [])]; left = []
    def inputs(t, r, lo=1, hi=10**4): return [c for (q, c), (u, e) in M[t].items() if q == r and lo <= c <= hi and u and u[0] == 'n']
    rows = collections.defaultdict(list)
    for t in M:
        if any(t.lower().startswith(p.lower()) for p in S.get('driver_tabs', [])):
            for (r, c), (u, e) in M[t].items():
                if u and u[0] == 'n': rows[t, r].append(c)
    for (t, r), cs in sorted(rows.items()):
        l = label(M[t], r)
        if not l or any(l.lower().startswith(s) for s in skip): continue
        v = [M[t][r, c][0][1] for c in cs]
        if re.search(r'\b(date|as of|actuals? through|start month|end month|first month|last month)\b', l, re.I) and all(36000 < x < 60000 for x in v): left.append((l, t, 'a date')); continue
        if all(map(year, v)): left.append((l, t, 'a date')); continue
        if not any(v): left.append((l, t, 'zero today, so a nudge does nothing. Test it by hand with a real value')); continue
        if len(v) > 3 and abs(sum(v) - 1) < .02: left.append((l, t, 'shares that add up to 100%. Move one against another by hand')); continue
        if set(v) <= {0.0, 1.0}: left.append((l, t, 'a switch. Test it by hand')); continue
        out[t, r] = dict(name=l, tab=t, row=r, cols=sorted(cs))
    for d in S.get('drivers', []):
        if d.get('under'):
            t = M[d['tab']]; h = next(((q, c) for (q, c), (u, e) in sorted(t.items()) if q <= 12 and text(e).lower() == d['under'].lower()), None)
            if not h: left.append((d['name'], d['tab'], f"no column headed {d['under']}")); continue
            d = dict(d, range=f"{n2l(h[1])}{h[0] + 1}:{n2l(h[1])}{max(q for q, _ in t)}")
        if d.get('range'):
            a, b, e, f = re.fullmatch(r'([A-Z]+)(\d+):([A-Z]+)(\d+)', d['range']).groups()
            cells = [(q, c) for (q, c), (u, _) in sorted(M[d['tab']].items()) if int(b) <= q <= int(f) and l2n(a) <= c <= l2n(e) and u and u[0] == 'n' and u[1]]
            if cells: out[d['tab'], d['range']] = dict(d, row=d['range'], cells=cells)
            else: left.append((d['name'], d['tab'], 'no typed number in that range'))
            continue
        try: r = find_row(M[d['tab']], d['row'])
        except KeyError as e: left.append((d['name'], d['tab'], str(e))); continue
        lo, hi = (d['cols'].split(':') + [d['cols']])[:2] if d.get('cols') else ('A', 'ZZZ')
        if '-' in lo: lo, hi = (n2l(find_col(M[d['tab']], x)) for x in (lo, hi))
        key = (d['tab'], r) if not d.get('cols') else (d['tab'], r, d['cols'])
        cs = sorted(inputs(d['tab'], r, l2n(lo), l2n(hi)))
        if not cs: left.append((d['name'], d['tab'], 'no typed number in that row')); continue
        if (d['tab'], r) in out: out.pop((d['tab'], r))
        out[key] = dict(d, tab=d['tab'], row=r, cols=cs)
    return list(out.values()), left

# ---------------------------------------------------------------- only what feeds the outputs
RNG = re.compile(r"(?:(?:'((?:[^']|'')+)'|([A-Za-z_][\w.]*))!)?(?:\$?([A-Z]{1,3})\$?(\d+)(?::\$?([A-Z]{1,3})\$?(\d+)?)?|\$?([A-Z]{1,3}):\$?([A-Z]{1,3})|\$?(\d+):\$?(\d+))(?![\w(!])")
def feeds(M, O):
    """Every formula the outputs depend on. The rest can hold still, which makes each run faster. None if the model uses INDIRECT or OFFSET."""
    cols = {t: collections.defaultdict(list) for t in M}
    for t in M:
        for (r, c), (u, e) in M[t].items():
            if u and u[0] == 'f': cols[t][c].append(r)
            if u and u[0] == 'f' and re.search(r'\b(INDIRECT|OFFSET)\(', u[1], re.I): return None
        for c in cols[t]: cols[t][c].sort()
    import bisect
    seen = {t: set() for t in M}; done = set(); todo = [(o['tab'], o['r'], o['c']) for o in O]; top = 2 ** 21
    for t, r, c in todo: seen[t].add((r, c))
    names = {k.lower(): v for k, v in DEFINED.items()}
    while todo:
        t, r, c = todo.pop(); u = M[t].get((r, c), (None, None))[0]
        if not u or u[0] != 'f': continue
        f = re.sub(r'"[^"]*"', '', u[1])
        for w in set(re.findall(r"(?<![\w!'.$])[A-Za-z_]\w{2,}(?![\w(!'])", f)):
            if w.lower() in names: f += ',' + names[w.lower()]
        for m in RNG.finditer(f):
            q = (m[1] or m[2] or t).replace("''", "'")
            if q not in M: continue
            if m[3]: c1, r1 = l2n(m[3]), int(m[4]); c2 = l2n(m[5]) if m[5] else c1; r2 = int(m[6]) if m[6] else top if m[5] else r1
            elif m[7]: c1, c2, r1, r2 = l2n(m[7]), l2n(m[8]), 1, top
            else: c1, c2, r1, r2 = 1, 20000, int(m[9]), int(m[10])
            k = (q, r1, c1, r2, c2)
            if k in done: continue
            done.add(k)
            for cc in (range(c1, c2 + 1) if c2 - c1 < len(cols[q]) else [x for x in cols[q] if c1 <= x <= c2]):
                L = cols[q].get(cc)
                if L:
                    for rr in L[bisect.bisect_left(L, r1):bisect.bisect_right(L, r2)]:
                        if (rr, cc) not in seen[q]: seen[q].add((rr, cc)); todo.append((q, rr, cc))
    return seen

# ---------------------------------------------------------------- the test
def office(path):
    import uno
    from com.sun.star.beans import PropertyValue
    port = 20000 + os.getpid() % 20000; prof = tempfile.mkdtemp()
    p = subprocess.Popen(['soffice', '--headless', '--norestore', '--nologo', f'-env:UserInstallation=file://{prof}', f'--accept=socket,host=localhost,port={port};urp;'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    c = uno.getComponentContext(); res = c.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', c)
    for _ in range(120):
        try: x = res.resolve(f'uno:socket,host=localhost,port={port};urp;StarOffice.ComponentContext'); break
        except Exception: time.sleep(.5)
    else: sys.exit('LibreOffice did not start')
    desk = x.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', x)
    doc = desk.loadComponentFromURL('file://' + path, '_blank', 0, (PropertyValue('Hidden', 0, True, 0),)); doc.enableAutomaticCalculation(False)
    return p, doc

def whole(d, M):                                   # months, days and counts of people move by one, never by a fraction
    v = [M[d['tab']][x][0][1] for x in (d.get('cells') or [(d['row'], c) for c in d['cols']])]
    return all(x == int(x) and 0 < abs(x) <= 60 for x in v if x) and (max(v) <= 12 or bool(re.search(r'month|day|night|year|#|travelers|attendees|dinners|number of', d['name'], re.I)))
def new(d, v, k, exact=False): return v if k == 1 or not v or year(v) else v * k if exact or not d.get('by_one') else v + (1 if k > 1 else -1)

def save(p, O, base, step, D, left):
    json.dump(dict(outputs=[{k: o[k] for k in ('name', 'is', 'tab', 'col')} | {'base': b} for o, b in zip(O, base)], nudge=step, drivers=D, not_tested=left), open(p, 'w'), indent=1)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('source', nargs='+'); ap.add_argument('--spec', required=True); ap.add_argument('--out'); ap.add_argument('--list', action='store_true'); a = ap.parse_args()
    S = json.load(open(a.spec, encoding='utf8')); M = load(a.source); step = S.get('nudge', .10); major, minor = S.get('major', 1.0), S.get('minor', .1)
    D, left = drivers(M, S)
    if S.get('history'):                            # the review-model assumptions table: plan, last 12 months, the year before
        H = {x['name'].lower(): x for x in json.load(open(S['history'], encoding='utf8'))['assume']}
        for d in D:
            h = H.get(d['name'].lower())
            if h and h.get('plan') and h.get('recent'): d.setdefault('plan', h['plan']); d.setdefault('recent', h['recent']); d.setdefault('last_year', h.get('before'))
    for d in D: d['name'] = S.get('rename', {}).get(d['name'], d['name'])
    if a.list:
        for d in D: print(f"{d['name']}  [{d['tab']} {d['row']}, {len(d.get('cells') or d['cols'])} typed]")
        for l in left: print('Not tested:', *l, sep='  ')
        return
    O = []
    for o in S['outputs']:
        t = M[o['tab']]; O.append(dict(o, r=find_row(t, o['row']), c=find_col(t, o['col'])))
        v = t.get((O[-1]['r'], O[-1]['c']), (0, None))[1]
        if not v or v[0] != 'n': sys.exit(f"{o['name']}: no number at that row and column")
        O[-1]['saved'] = v[1]
    if not any(o['is'] == 'revenue' for o in O): sys.exit('Add a revenue output. It is the yardstick for the others.')
    tmp = os.path.join(tempfile.mkdtemp(), 'copy.xlsx'); t0 = time.time(); need = feeds(M, O); names, held = write(M, tmp, need); proc, doc = office(tmp)
    try:
        sh = {t: doc.Sheets.getByName(names[t]) for t in M}; doc.calculateAll(); load_s = time.time() - t0
        for d in D: d['by_one'] = whole(d, M)
        read = lambda: [sh[o['tab']].getCellByPosition(o['c'] - 1, o['r'] - 1).Value for o in O]
        base = read(); off = [o['name'] for o, b in zip(O, base) if abs(b - o['saved']) > max(1e-6, abs(o['saved']) * .001)]
        print(f'Copy ready in {load_s:.0f}s. ' + ', '.join(f'{k}: {n} formulas held at their saved value' for k, n in held.items()) if held else f'Copy ready in {load_s:.0f}s.', file=sys.stderr)
        if off:
            for o, b in zip(O, base): print(f"  {o['name']}: saved {o['saved']:,.4f}, copy {b:,.4f}", file=sys.stderr)
            if not S.get('allow_gap'): sys.exit('STOP: the copy does not reproduce the model for ' + ', '.join(off) + '. Nothing was ranked.')
        rev = {o['col']: b for o, b in zip(O, base) if o['is'] == 'revenue'}; anyrev = next(iter(rev.values()))
        def size(o, b, v):
            if o['is'] == 'margin': return (v - b) * (100 if abs(b) <= 1.5 else 1)
            return (v - b) / abs(b if o['is'] in ('arr', 'revenue') else rev.get(o['col'], anyrev)) * 100
        def run(d, k, exact=False):
            for q, c in d.get('cells') or [(d['row'], c) for c in d['cols']]: sh[d['tab']].getCellByPosition(c - 1, q - 1).Value = new(d, M[d['tab']][q, c][0][1], k, exact)
            doc.calculate(); v = read()
            if any(sh[o['tab']].getCellByPosition(o['c'] - 1, o['r'] - 1).getError() for o in O): d['breaks'] = True
            return v, [size(o, b, x) for o, b, x in zip(O, base, v)]
        old = {(d['name'], d['tab'], d['row']): d for d in json.load(open(a.out))['drivers']} if a.out and os.path.exists(a.out) else {}
        for n, d in enumerate(D):
            if (d['name'], d['tab'], d['row']) in old: D[n] = old[d['name'], d['tab'], d['row']]; continue
            d.pop('breaks', None); up, U = run(d, 1 + step); dn, W = run(d, 1 - step)
            d['moves'] = [u if abs(u) >= abs(w) else -w for u, w in zip(U, W)]; d['score'] = max(abs(x) for x, o in zip(d['moves'], O) if not o.get('later')); d['later'] = max([abs(x) for x, o in zip(d['moves'], O) if o.get('later')] or [0]); d['dollars'] = [x - b for x, b in zip(up, base)]
            d['uneven'] = any(max(abs(u), abs(w)) > minor and abs(abs(u) - abs(w)) > .5 * max(abs(u), abs(w)) for u, w in zip(U, W))
            ref = d.get('recent'); plan = d.get('plan')
            if ref and plan: rv, R = run(d, ref / plan, True); d['if_recent'] = R; d['recent_dollars'] = [x - b for x, b in zip(rv, base)]
            run(d, 1)
            print(f"{n + 1}/{len(D)} {d['name'][:60]} {d['score']:.2f}", file=sys.stderr, flush=True)
            if a.out: save(a.out, O, base, step, D[:n + 1], left)
        back = read(); assert all(abs(x - b) <= max(1e-6, abs(b) * 1e-9) for x, b in zip(back, base)), 'the copy did not return to its starting point'
    finally:
        try: doc.close(True)
        except Exception: pass
        proc.kill()
    bad = [d for d in D if d.get('breaks')]; D = [d for d in D if not d.get('breaks')]
    for d in bad: left.append((d['name'], d['tab'], 'the outputs turn into errors when it moves. Look at this one'))
    D.sort(key=lambda d: -d['score'])
    for d in D: d['level'] = 'Major' if d['score'] >= major else 'Some' if d['score'] >= minor else 'Later' if d['later'] >= minor else 'Little' if d['score'] > 1e-6 else 'None'
    tot = sum(d['score'] for d in D) or 1; run_, few = 0, 0
    for d in D:
        if run_ < .8 * tot: run_ += d['score']; few += 1
    f = lambda x: '–' if abs(x) < .005 else f'{x:+.1f}' if abs(x) >= .1 else f'{x:+.2f}'
    print(f'**{few} of {len(D)} drivers carry 80% of the movement.** Each was moved {step:.0%} both ways. ARR and revenue: percent. Margin, EBITDA and cash: points of revenue.\n')
    print('| | Driver | Impact | ' + ' | '.join(o['name'] for o in O) + ' |\n|---|---|---|' + '---|' * len(O))
    for i, d in enumerate([d for d in D if d['level'] in ('Major', 'Some')], 1): print(f"| {i} | {d['name']}{' *' if d['uneven'] else ''} | {d['level']} | " + ' | '.join(f(x) for x in d['moves']) + ' |')
    if any(d['uneven'] for d in D): print('\n\\* Up and down move it by different amounts: a cap, a floor or whole-number rounding.')
    B = [d for d in D if d.get('recent') and d.get('plan')]
    if B:
        print('\n**What you need to believe:** the plan beside what has happened, and what it costs if the recent pace holds.\n\n| Driver | Plan | Recent | Same time last year | Impact | If recent holds |\n|---|---|---|---|---|---|')
        for d in sorted(B, key=lambda d: -max(abs(x) for x, o in zip(d['if_recent'], O) if not o.get('later'))):
            k = max((i for i in range(len(O)) if not O[i].get('later')), key=lambda i: abs(d['if_recent'][i])); g = lambda x: '–' if x is None else f'{x:,.3g}' if x < 1000 else f'{x:,.0f}'
            print(f"| {d['name']} | {g(d['plan'])} | {g(d['recent'])} | {g(d.get('last_year'))} | {d['level']} | {f(d['if_recent'][k])} {O[k]['name']} |")
    one = [d for d in D if d.get('by_one') and d['level'] in ('Major', 'Some')]
    if one: print('\nMoved by one instead of a percent (months, days or people): ' + '; '.join(d['name'] for d in one))
    late = [d for d in D if d['level'] == 'Later']
    if late: print(f"\n**Matters later, not this year ({len(late)}):** " + '; '.join(f"{d['name']} ({d['later']:.1f})" for d in late))
    small = [d for d in D if d['level'] == 'Little']; none = [d for d in D if d['level'] == 'None']
    if small: print(f"\n**Little effect ({len(small)}), candidates to simplify:** " + '; '.join(d['name'] for d in small))
    if none: print(f"\n**No effect at all ({len(none)}).** Not wired, or it acts in a number you didn't pick: " + '; '.join(f"{d['name']} ({d['tab']})" for d in none))
    if left: print(f'\n**Not tested ({len(left)}):** ' + '; '.join(f'{l} ({why})' for l, t, why in left))
    if a.out: save(a.out, O, base, step, D, left)

if __name__ == '__main__': main()
