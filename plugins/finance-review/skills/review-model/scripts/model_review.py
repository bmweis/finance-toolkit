#!/usr/bin/env python3
"""Review a whole model: how it flows, what's broken, what breaks the rules.

  model_review.py NAME OUTDIR SOURCE... [--sheet URL] [--drivers FILE]

SOURCE: saved get_spreadsheet answers (title, startRow, startColumn, userEnteredValue, effectiveValue),
        a backup folder of .tsv files, or an .xlsx file.
--drivers the key assumptions to test against history and peers (format: extras.py). Can also hold
          "findings": problems you confirmed by reading that the script can't see.
--sheet   the Google Sheet's link. Tabs and sections in the map then open that spot in the file.
Writes OUTDIR/review.json and OUTDIR/review.html, and prints the scorecard.
"""
import collections, glob, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, '..', '..', 'check-formulas', 'scripts')): sys.path.append(p)
try: import formula_check as FC
except ImportError: FC = None
import extras

LAYERS = [('Data', 'Data', ('data', 'import', 'raw')), ('Drivers', 'Drivers', ('drivers', 'inputs', 'assumptions', 'get started')),
          ('Builds', 'Builds', ()), ('Summary', 'Summaries', ('summary', 'key', 'statements', 'report', 'dashboard')),
          ('Export', 'Exports', ('export',))]
SKIP = ('index', 'readme', 'glossary', 'changelog')
NUM = re.compile(r'-?[\d.]+(e[+-]?\d+)?', re.I)
REF = re.compile(r"(?:'([^']+)'!|(?<![A-Za-z0-9_'.])([A-Za-z_][A-Za-z0-9_]*)!)?\$?([A-Z]{1,3})?\$?(\d+)?(?::\$?([A-Z]{1,3})?\$?(\d+)?)?")

def num(s):
    n = 0
    for ch in s: n = n * 26 + ord(ch) - 64
    return n
def let(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s

def one(v):
    if not v: return ''
    k, x = next(iter(v.items()))
    if k == 'errorValue': return '#' + {'N_A': 'N/A', 'DIVIDE_BY_ZERO': 'DIV/0!'}.get(x.get('type'), str(x.get('type')) + '!')
    return str(x)

GID = {}; CHARTS = []; NAMED = []
def load(paths):                    # {tab: {(row, col): (entered, shown)}}
    m = collections.defaultdict(dict)
    for p in paths:
        if os.path.isdir(p):
            for f in glob.glob(os.path.join(p, '*.tsv')):
                tab = None
                for line in open(f, encoding='utf8'):
                    q = line.rstrip('\n').split('\t')
                    if tab is None: tab = q[0][2:]; m[tab]; continue
                    a = re.fullmatch(r'([A-Z]+)(\d+)', q[0])
                    if a and len(q) > 1: m[tab][int(a[2]), num(a[1])] = (q[1].lstrip("'"), (q[2] if len(q) > 2 and q[2] else q[1]).lstrip("'"))
        elif p.endswith('.xlsx'):
            import openpyxl
            A, B = openpyxl.load_workbook(p), openpyxl.load_workbook(p, data_only=True)
            for w in A.worksheets:
                m[w.title]
                for row in w.iter_rows():
                    for c in row:
                        if c.value is not None:
                            u = getattr(c.value, 'text', c.value); v = B[w.title].cell(c.row, c.column).value
                            u = re.sub(r'_xlfn\.|_xlws\.|_xlpm\.', '', str(u)); m[w.title][c.row, c.column] = (str(u), '' if v is None else str(v))
        else:
            raw = open(p, encoding='utf8').read()
            if raw.startswith('[OUTPUT TRUNCATED'): sys.exit(f'TRUNCATED, ask for a smaller range: {p}')
            d = json.loads(raw); d = d.get('content', d)
            NAMED.extend((x['name'], x['range'].get('sheetId', 0), x['range'].get('startRowIndex', 0) + 1, x['range'].get('startColumnIndex', 0) + 1) for x in d.get('namedRanges', []))
            for s in d['sheets']:
                t = m[s['properties']['title']]
                if 'sheetId' in s['properties']: GID[s['properties']['title']] = s['properties']['sheetId']
                CHARTS.extend((s['properties']['title'], s['properties'].get('sheetId', 0), c) for c in s.get('charts', []))
                for g in s.get('data', []):
                    r0, c0 = g.get('startRow', 0) + 1, g.get('startColumn', 0) + 1
                    for i, row in enumerate(g.get('rowData', [])):
                        for j, v in enumerate(row.get('values', [])):
                            if v.get('userEnteredValue') or v.get('effectiveValue'):
                                t[r0 + i, c0 + j] = (one(v.get('userEnteredValue')), one(v.get('effectiveValue')))
    return m

def layer(t):
    w = t.lower()
    if w.startswith(SKIP): return None
    for k, _, words in LAYERS:
        if w.startswith(words) and words: return k
    return 'Builds'

def rows(cells):                    # [(row, col)] -> short text
    by = collections.defaultdict(list)
    for r, c in cells: by[r].append(c)
    out = [f'{let(min(c))}{r}' + (f' to {let(max(c))}{r}' if len(c) > 1 else '') for r, c in sorted(by.items())]
    return ', '.join(out[:3]) + (f' and {len(out) - 3} more rows' if len(out) > 3 else '')

def main():
    if len(sys.argv) < 4: sys.exit(__doc__)
    a = sys.argv[1:]; url = ''
    if '--sheet' in a: i = a.index('--sheet'); url = re.match(r'https://docs\.google\.com/spreadsheets/d/[\w-]+', a[i + 1])[0]; del a[i:i + 2]
    spec = None
    if '--drivers' in a: i = a.index('--drivers'); spec = json.load(open(a[i + 1])); del a[i:i + 2]
    name, out, src = a[0], a[1], a[2:]
    M = load(src); tabs = list(M); found = []
    def add(area, level, tab, what, where='', n=1, fix=''): found.append(dict(area=area, level=level, tab=tab, what=what, where=where, n=n, fix=fix))
    label = lambda t, r: next((M[t][r, c][1] for c in range(1, 6) if (r, c) in M[t] and M[t][r, c][1] and not NUM.fullmatch(M[t][r, c][1]) and not M[t][r, c][1].startswith('#')), '')

    # --- links between tabs
    link = collections.Counter(); missing = collections.defaultdict(list); used = collections.defaultdict(set); total = 0
    drv = [t for t in tabs if layer(t) == 'Drivers']
    for t in tabs:
        for (r, c), (u, v) in M[t].items():
            if not u.startswith('='): continue
            total += 1
            b = re.sub(r'"[^"]*"', '""', u)
            for s in set(re.findall(r"'([^']+)'!", b)) | set(re.findall(r"(?<![A-Za-z0-9_'.\]])([A-Za-z_][A-Za-z0-9_]*)!", b)):
                if s in M: link[s, t] += s != t
                elif s.upper() not in ('REF', 'N', 'DIV', 'VALUE') and 'IMPORTRANGE' not in b: missing[t, s].append((r, c))
            if t in drv or any(d in b for d in drv):
                for m in REF.finditer(b):
                    if not (m[3] or m[4]) or (not m[4] and not (m[5] or m[6])): continue
                    s = m[1] or m[2] or t
                    if s in drv: used[s].add((m[3], m[4], m[5], m[6]))
    link += collections.Counter()
    for (t, s), cells in missing.items(): add('Breakage', 'major', t, f'points at a tab that isn\'t here: {s}', rows(cells), len(cells), 'Point it at the right tab')

    order = {k: i for i, (k, _, _) in enumerate(LAYERS)}
    back = [(s, t, n) for (s, t), n in link.items() if layer(s) and layer(t) and order[layer(s)] > order[layer(t)] and layer(s) != 'Export' and (layer(s), layer(t)) != ('Drivers', 'Data')]
    for t in dict.fromkeys(t for _, t, _ in sorted(back, key=lambda x: -x[2])):
        b = sorted([(n, s) for s, q, n in back if q == t], reverse=True)
        add('Flow', 'minor', t, 'reads backward from ' + ', '.join(s for _, s in b[:2]) + (f' and {len(b) - 2} more' if len(b) > 2 else ''), '', sum(n for n, _ in b), 'Read the build or driver itself, or note why')
    feeds = {s for s, _ in link}
    for t in tabs:
        if layer(t) in ('Data', 'Drivers', 'Builds') and t not in feeds: add('Flow', 'minor', t, 'nothing in this file reads this tab', fix='Confirm another file reads it, or delete it')

    # --- breakage
    for t in tabs:
        bad = collections.defaultdict(list); ref = []
        for k, (u, v) in M[t].items():
            if u.startswith('=') and '#REF!' in u: ref.append(k)
            if u.startswith('=') and re.fullmatch(r'#(REF|N/A|DIV/0|VALUE|NAME|NUM|NULL|ERROR|LOADING)[!?]*', v):
                if v == '#N/A' and ('chart' in t.lower() or 'NA()' in u.replace(' ', '')): continue   # a chart skips it on purpose
                bad[v].append(k)
        if ref: add('Breakage', 'major', t, 'formula has a broken reference', rows(ref), len(ref), 'Repair the link')
        for v, k in bad.items(): add('Breakage', 'major', t, f'shows {v}', rows(k), len(k), 'Find the first one and fix it')

    # --- the model's own checks
    ran = 0
    for t in tabs:
        fail = []
        for r in {r for r, _ in M[t]}:
            l = label(t, r)
            if not (re.match(r'\s*check\b', l, re.I) or re.search(r'\(0 = ok\)', l, re.I)) or re.search(r'\bchecks\b', l, re.I) or re.search(r'1 = ok', l): continue
            vals = [((r, c), v[1]) for (q, c), v in M[t].items() if q == r and v[0].startswith('=') and NUM.fullmatch(v[1])]
            if not vals: continue
            ran += 1
            hit = [k for k, v in vals if abs(float(v)) >= 1]
            note = next((v[1] for (q, c), v in M[t].items() if q == r and len(v[1]) > 12 and v[1] != l and not v[0].startswith('=') and not NUM.fullmatch(v[1])), '')
            if hit: fail.append((l.strip(), hit, note))
        for l, hit, note in fail:
            if note: add('Checks', 'minor', t, f'known, with a note: "{l[:70]}"', rows(hit), len(hit), note[:90])
            else: add('Checks', 'major', t, f'isn\'t 0: "{l[:80]}"', rows(hit), len(hit), 'Trace it before trusting the output')

    # --- formula rules
    if FC:
        flat = {(t, f'{let(c)}{r}'): u for t in tabs for (r, c), (u, v) in M[t].items() if u and not (u[0] != '=' and not NUM.fullmatch(u))}
        g = collections.defaultdict(list)
        for (t, a), u in flat.items():
            for lvl, why, _ in FC.check(t, a, u):
                if why != 'broken reference': g[t, lvl, why].append(tuple(reversed(FC.split(a))))
        for t, a, lvl, why, _ in FC.odd_cells(flat, flat): g[t, lvl, why].append(tuple(reversed(FC.split(a))))
        cols = collections.Counter((t, c) for (t, _, why), k in g.items() if why.startswith('differs') for _, c in k)
        merged = collections.defaultdict(dict); worst = collections.defaultdict(set)
        for (t, lvl, why), k in g.items():
            if why.startswith('differs'): k = [x for x in k if cols[t, x[1]] < 5]          # a whole column that differs is a total, not a slip
            if why.startswith('link to') and layer(t) in ('Data', 'Export'): continue
            if why.startswith('typed number on'): k = [(r, c) for r, c in k if 'typed' not in label(t, r).lower() and not re.fullmatch(r'[34567]\d{4}', M[t][r, c][0])]
            if not k: continue
            if why.startswith(('longer', 'more than')): why = 'formula is long or has IFs nested deep'
            elif 'LET' in why or 'LAMBDA' in why: why = 'uses LET'
            elif why.startswith('fixed list'): why = 'list typed inside a formula'
            if why.startswith(('array function', 'array built', 'whole column', 'includes its own')): worst[t, 'array formula' if 'array' in why else why].update(k)
            else: merged[why.replace(' not allowed in a new formula', ' used')].setdefault(t, set()).update(k)
        fix = {'number': 'Move the number to a driver', 'formula': 'Split into rows as you touch them', 'differs': 'Confirm it\'s on purpose', 'typed': 'Move it to a build or driver tab', 'uses': 'Swap for plain rows as you touch them', 'list': 'Fine if it never changes'}
        for (t, why), k in worst.items(): add('Formulas', 'major', t, why, rows(k), len(k), 'Add up the months only, so its own column is outside the range' if 'own' in why else 'Rewrite with plain SUMIFS or INDEX')
        for why, by in merged.items():
            top = sorted(by, key=lambda t: -len(by[t]))
            where = f'{top[0]}: {rows(by[top[0]])}' if len(top) == 1 or len(by[top[0]]) < 9 else ', '.join(f'{t} ({len(by[t]):,})' for t in top[:3])
            add('Formulas', 'minor', f'{len(top)} tabs' if len(top) > 1 else top[0], why, where, sum(map(len, by.values())), fix.get(why.split()[0], ''))

    # --- drivers nothing reads
    for t in drv:
        area = []
        for a, b, c, d in used[t]:
            c1, c2 = num(a) if a else 1, num(c or a) if (c or a) else 9999
            r1, r2 = int(b) if b else 1, int(d or (b if not (c or d) else 0) or 10**7)
            area.append((min(r1, r2), max(r1, r2), min(c1, c2), max(c1, c2)))
        area = sorted(set(area)); dead = []
        area += [(r, r, c, c) for x, g, r, c in NAMED if GID.get(t) == g and any(re.search(r'\b' + re.escape(x) + r'\b', u) for q in tabs for u, _ in M[q].values() if u.startswith('='))]
        read = lambda r, c: any(x[0] <= r <= x[1] and x[2] <= c <= x[3] for x in area)
        live = {r for (r, c), (u, _) in M[t].items() if (NUM.fullmatch(u) or u.startswith('=')) and read(r, c)}   # history beside an input that is read is context, not a dead driver
        for (r, c), (u, v) in M[t].items():
            if NUM.fullmatch(u) and r not in live and any((r, x) in M[t] for x in range(1, c)) and not read(r, c): dead.append((r, c))
        if dead: add('Drivers', 'minor', t, 'typed number nothing reads', rows(dead), len(dead), 'Connect it, or delete it')

    # --- labels
    for t in tabs:
        if layer(t) in (None, 'Data', 'Export'): continue
        cell, caps = [], []
        for k, (u, v) in M[t].items():
            if not u or u.startswith('=') or NUM.fullmatch(u): continue
            if re.search(r'\b(cells?|rows?|columns?|cols?)\s+[A-Z]{0,3}\d+\b|\b[A-Z]{1,2}\d{1,4}:[A-Z]{1,2}\d{1,4}\b|\bcolumns? [A-Z]{1,2}\b', u): cell.append(k)
            if len(u) > 12 and u.isupper() and ' ' in u: caps.append(k)
        if cell: add('Labels', 'minor', t, 'label or note names a cell, row or column', rows(cell), len(cell), 'Name the tab and the label')
        if caps: add('Labels', 'minor', t, 'heading in all caps', rows(caps), len(caps), 'Use sentence case')

    # --- are the assumptions reasonable
    assume, trouble = extras.reasonable(spec, M) if spec else ([], [])
    for x in assume:
        if x['level'] == 'tidy': add('Assumptions', 'minor', x['name'], x['say'][:1].lower() + x['say'][1:], '', 1, x['why'] or 'Back it with evidence, or bring it closer')
    for x in (spec or {}).get('findings', []): add(x['area'], x['level'], x['tab'], x['what'], x.get('where', ''), x.get('n', 1), x.get('fix', ''))

    # --- are the charts clear
    seen = set(); raw = [c for c in CHARTS if c[2].get('chartId') not in seen and not seen.add(c[2].get('chartId'))]
    pics, same, pairs = extras.charts(raw, M)
    say = dict(alt=('no alt text for a screen reader', 'Add one line: what it shows and the takeaway'), key=('more than one series and no legend', 'Add a legend at the bottom'), pale=('colors too pale to see on white', 'Darken them, or add a label or outline'),
               legend=('a legend for a single series', 'Remove it: the title says enough'), dual=('two different axes on one chart', 'Split into two charts, or drop the line'), many=('more than four series', 'Group the small ones'), same=('different series share one color', 'Combine them into one series, or tell them apart'),
               zero=('bars that may not start at zero', 'Set the axis minimum to 0'), words=('subtitle too long to scan', 'Cut to one line'), unit=('axis with no unit', 'Name the unit'), title=('no title', 'Add one'), pie=('pie or donut', 'Use sorted bars'), blind=('colors that merge with color blindness', 'Change one'))
    say['echo'] = ('two series with the same numbers for most periods', 'Show only the periods where they differ'); say['3d'] = ('3D effect', 'Flatten it')
    for k, (what, how) in say.items():
        for lvl in ('major', 'minor'):
            w = [c['title'] for c in pics if any(p[0] == lvl and p[1] == k for p in c['problems'])]
            if w: add('Charts', lvl, f'{len(w)} of {len(pics)} charts', what, '; '.join(w[:3]) + (f' and {len(w) - 3} more' if len(w) > 3 else ''), 1, how)
    for n, w in same: add('Charts', 'minor', f'{len(w)} charts', f'draw the same series{": " + n if n else ""}', '; '.join(w), 1, 'Keep it on one chart, unless each answers a different question')
    for z, a in pairs: add('Charts', 'minor', z, f'is the running total of "{a}"', '', 1, 'Keep the one people use')

    # --- accepted on purpose: minor only, with a reason and a cap. It comes back when it grows
    kept = []
    for a in (spec or {}).get('accepted', []):
        for x in [x for x in found if x['level'] == 'minor' and x['area'] == a['area'] and a['what'].lower() in (x['tab'] + ' | ' + x['what']).lower()]:
            if a.get('why') and x['n'] <= a.get('max', x['n']): x['accepted'] = a['why']; found.remove(x); kept.append(x)
            elif a.get('why'): x['fix'] = f"Accepted up to {a['max']:,}, now {x['n']:,}. Look at what's new"

    areas = [('Flow', 'Data runs one way, and every tab is used'), ('Breakage', 'No errors or broken links'), ('Checks', f'The model\'s own checks read 0 ({ran} found)'),
             ('Formulas', 'Plain, short and consistent'), ('Drivers', 'Every input drives something'), ('Labels', 'Readable without a cell address'),
             ('Assumptions', 'Drivers match history or peers, or say why'), ('Charts', f'Clear at a glance, and for everyone ({len(pics)} checked)')]
    score = []
    for a, good in areas:
        f = [x for x in found if x['area'] == a]; mj = sum(x['level'] == 'major' for x in f)
        st = 'fix' if mj else 'tidy' if f else 'good'
        if (a == 'Formulas' and not FC) or (a == 'Checks' and not ran) or (a == 'Drivers' and not drv) or (a == 'Assumptions' and not assume) or (a == 'Charts' and not pics): st = 'not run'
        score.append(dict(area=a, status=st, major=mj, minor=len(f) - mj, good=good))
    mj = sum(s['major'] for s in score); mn = sum(s['minor'] for s in score)
    verdict = 'Needs work' if mj else 'Sound, reasons on file' if kept and not mn else 'Elegant' if mn <= 4 and not kept and all(s['status'] != 'not run' for s in score) else 'Sound, with cleanup' if mn else 'Sound'
    found.sort(key=lambda x: (x['level'] != 'major', [a for a, _ in areas].index(x['area']), -x['n']))
    data = dict(name=name, verdict=verdict, major=mj, minor=mn, formulas=total, score=score, findings=found, accepted=kept,
                layers=[dict(key=k, title=ti, tabs=[t for t in tabs if layer(t) == k]) for k, ti, _ in LAYERS],
                links=[[s, t, n] for (s, t), n in link.items()], back=[[s, t] for s, t, _ in back])
    parts = {}
    for t in tabs:                      # a section heading: a short label alone in its row
        by = collections.defaultdict(list)
        for (r, c), (u, v) in M[t].items():
            if v: by[r].append((c, u, v))
        parts[t] = [[r, x[0][2].strip()] for r, x in sorted(by.items()) if len(x) == 1 and x[0][0] <= 4 and not x[0][1].startswith('=') and 2 < len(x[0][2]) < 48
                    and not NUM.fullmatch(x[0][2]) and not re.search(r'[.:;]$|^(check|memo|note)', x[0][2].strip(), re.I) and layer(t) in ('Drivers', 'Builds', 'Summary')][:60]
    data.update(assume=assume, assume_note=(spec or {}).get('note', ''), charts=pics, url=url, gid={t: g for t, g in GID.items() if t in M}, parts=parts)
    os.makedirs(out, exist_ok=True)
    json.dump(data, open(os.path.join(out, 'review.json'), 'w'), indent=1)
    page = open(os.path.join(HERE, 'report.html'), encoding='utf8').read()
    open(os.path.join(out, 'review.html'), 'w', encoding='utf8').write(page.replace('/*DATA*/null', json.dumps(data).replace('</', '<\\/')).replace('{{NAME}}', html.escape(name)))
    icon = {'good': '✅', 'tidy': '🟡', 'fix': '🔴', 'not run': '⚪'}
    print(f'{name}: {verdict}. {mj} major, {mn} minor, {len(kept)} accepted with a reason, {total:,} formulas on {len(tabs)} tabs\n\n| Area | | Major | Minor |\n|---|---|---|---|')
    for s in score: print(f"| {s['area']} | {icon[s['status']]} | {s['major']} | {s['minor']} |")
    if assume:
        print('\n| Assumption | Read | Plan | Recent | Before | Peers |\n|---|---|---|---|---|---|')
        q = lambda x: '–' if x is None else f'{x:,.1f}'
        for x in assume: print(f"| {x['name']} | {x['read']} | {q(x['plan'])} | {q(x['recent'])} | {q(x['before'])} | {'–'.join(f'{z:g}' for z in (x['peer'][0], x['peer'][2])) if x['peer'] else '–'} |")
    for x in trouble: print('NOT TESTED', x)
    print()
    for x in found[:80]: print(f"{x['level'].upper():5} {x['area']:9} {x['tab']}: {x['what']} ({x['n']:,}) {x['where']}")
    for x in kept: print(f"KEPT  {x['area']:9} {x['tab']}: {x['what']} ({x['n']:,}) {x['accepted']}")
main()
