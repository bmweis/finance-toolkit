"""Two more areas for model_review: are the assumptions reasonable, and are the charts clear."""
import collections, datetime, itertools, re

# ---------------------------------------------------------------- assumptions
"""--drivers FILE is JSON:
{"actuals": "2026-10", "plan_year": 2027, "tolerance": 0.10, "note": "...",
 "items": [{"name": "Win rate", "tab": "Revenue", "kind": "month",      month = monthly rows, year = the FY columns
   "num": ["Won deals"], "den": ["Deals closing"],                      row labels (start of the label). [label, 2] = second match. den is optional
   "how": "sum", "fmt": "pct|num|usdk|x|mo", "good": "up|down|",        sum or avg. usdk = the row is already in thousands
   "peer": [25, 30, 40], "source": "Who, year, size band", "link": "https://...",   low, middle, high, in the units shown (43 for 43%)
   "why": "a reason already on file", "near": false when 3 months is too short to mean anything, "actuals": "2026-11", "recent": .8, "before": .9}]}   typed history when the model has none
 "accepted": [{"area": "Formulas", "what": "uses LET", "max": 960, "why": "..."}]   minor findings kept on purpose. what = start of the finding. Reopens past max
"""
def serial(v):
    m = re.match(r'(\d{4})-(\d\d)-\d\d', v)
    if m: return int(m[1]) * 12 + int(m[2]) - 1
    if re.fullmatch(r'\d{5}(\.0)?', v) and 40000 < float(v) < 55000:
        d = datetime.date(1899, 12, 30) + datetime.timedelta(float(v)); return d.year * 12 + d.month - 1

def headers(t):
    by = collections.defaultdict(dict); fy = {}
    for (r, c), (u, v) in t.items():
        if r > 12: continue
        s = serial(v)
        if s is not None and s not in by[r]: by[r][s] = c
        m = re.fullmatch(r'(?:FY|CY)?\s?(20\d\d)[AEFB]?', v.strip())
        if m and (r > 2 or v.strip().startswith('FY')): fy.setdefault((r, int(m[1])), []).append(c)
    mo = max(by.values(), key=len, default={})
    best = collections.Counter(r for r, _ in fy).most_common(1)
    rows = sorted({r for r, _ in fy}, key=lambda r: (-min(len(x) == 1 or x[-1] - x[0] > 1 for (q, _), x in fy.items() if q == r), r))
    fyr = {}
    for r in rows:
        if any(str(t[r, x[0]][1]).strip().startswith(('FY', 'CY')) for (q, _), x in fy.items() if q == r): fyr = {y: x[0] for (q, y), x in fy.items() if q == r}; break
    if not fyr and best: fyr = {y: x[0] for (q, y), x in fy.items() if q == best[0][0]}
    return mo, fyr

def reasonable(spec, M):
    out, trouble = [], []; tol = spec.get('tolerance', .1); H = {}
    ym = lambda s: int(s[:4]) * 12 + int(s[5:7]) - 1
    for it in spec['items']:
        t = M.get(it['tab'])
        if t is None: trouble.append(f"{it['name']}: no tab {it['tab']}"); continue
        mo, fy = H.setdefault(it['tab'], headers(t))
        def find(l):
            l, n = (l, 1) if isinstance(l, str) else l
            hit = sorted({r for (r, c), (u, v) in t.items() if c < 7 and v.strip().lower().startswith(l.lower())})
            if len(hit) < n: trouble.append(f"{it['name']}: no row \"{l}\""); return None
            return hit[n - 1]
        rows = [[find(l) for l in it.get(k, [])] for k in ('num', 'den')]
        if None in rows[0] + rows[1]: continue
        def val(cols):
            def tot(rs):
                x = [float(t[r, c][1]) for r in rs for c in cols if (r, c) in t and re.fullmatch(r'-?[\d.]+(e[+-]?\d+)?', t[r, c][1], re.I)]
                return sum(x) / (len(x) or 1) if it.get('how') == 'avg' else sum(x), len(x)
            if len(cols) == 0 or None in cols: return None
            n, k = tot(rows[0])
            if not k: return None
            if rows[1]: d = tot(rows[1])[0]; return n / d if d else None
            return n
        r = dict(name=it['name'], tab=it['tab'], row=rows[0][0], fmt=it.get('fmt', 'num'), good=it.get('good', ''), why=it.get('why', ''), source=it.get('source', ''), link=it.get('link', ''), peer=it.get('peer'))
        if it.get('kind') == 'year':
            y = spec['plan_year']; r['plan'], r['recent'], r['before'] = [val([fy.get(q)]) for q in (y, y - 1, y - 2)]
            r['names'] = [f'FY{y}', f'FY{y - 1}', f'FY{y - 2}']
        else:
            a = ym(it.get('actuals', spec['actuals'])); w = lambda s, n: val([mo.get(q) for q in range(s, s + n)])
            r['plan'], r['recent'], r['before'] = w(a + 1, 12), w(a - 11, 12), w(a - 23, 12)
            if it.get('near') is not False: r['near'] = [w(a + 1, 3), w(a - 2, 3), w(a - 11, 3)]
            r['names'] = ['Next 12 months', 'Last 12 months', 'Year before']
        for k in ('recent', 'before', 'near'):
            if it.get(k): r[k] = it[k] if k != 'near' else [r['near'][0]] + it[k]
        if it.get('names'): r['names'] = it['names']
        p, b = r['plan'], r['recent']
        if p is None: trouble.append(f"{it['name']}: no plan value"); continue
        if r['fmt'] == 'pct':
            r['plan'], r['recent'], r['before'] = [None if x is None else x * 100 for x in (p, b, r['before'])]
            if r.get('near'): r['near'] = [None if x is None else x * 100 for x in r['near']]
            p, b = r['plan'], r['recent']
        sign = {'up': 1, 'down': -1}.get(r['good'], 0); gap = None if not b else (p - b) / abs(b)
        pr = r['peer']; beyond = pr and sign and (p > pr[2] if sign > 0 else p < pr[0]); short = pr and sign and (p < pr[0] if sign > 0 else p > pr[2])
        if gap is None: read, lvl = 'No history', 'none'
        elif abs(gap) <= tol or (r['fmt'] == 'pct' and abs(p - b) < 2): read, lvl = 'In line', 'good'
        elif not sign: read, lvl = 'Different', 'tidy'
        elif gap * sign > 0: read, lvl = 'Stretch', 'tidy'
        else: read, lvl = 'Cautious', 'good'
        n = r.get('near'); late = n and sign and None not in n[:2] and n[1] and (n[0] - n[1]) / abs(n[1]) * sign > .2 and (rows[1] or n[2] and (n[0] - n[2]) / abs(n[2]) * sign > tol)
        if late and lvl == 'good': read, lvl = 'Mixed', 'tidy'
        bits = []
        if gap is not None and lvl != 'good' and read != 'Mixed': bits.append(f"{abs(gap) * 100:.0f}% {'above' if gap > 0 else 'below'} the last {'year' if it.get('kind') == 'year' else '12 months'}")
        if late: bits.append(f"the next 3 months run {abs(n[0] / n[1] - 1) * 100:.0f}% {'above' if n[0] > n[1] else 'below'} the last 3")
        if pr: bits.append('better than peers' if beyond else 'behind peers' if short else 'within the peer range')
        r.update(read=read, level=lvl, beyond=bool(beyond), gap=gap, say=', '.join(bits)); r['say'] = r['say'][:1].upper() + r['say'][1:]
        out.append(r)
    out.sort(key=lambda r: ({'tidy': 0, 'none': 1, 'good': 2}[r['level']], not r['beyond'], -(abs(r['gap'] or 0))))
    return out, trouble

# ---------------------------------------------------------------- charts
def rgb(c):
    c = (c or {}).get('rgbColor') or c or {}; return tuple(c.get(k, 0) for k in ('red', 'green', 'blue'))
hx = lambda c: '#%02X%02X%02X' % tuple(round(255 * x) for x in c)
lin = lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
lum = lambda c: sum(w * lin(x) for w, x in zip((.2126, .7152, .0722), c))
def contrast(a, b): a, b = sorted((lum(a), lum(b)), reverse=True); return (a + .05) / (b + .05)
def lab(l):
    X = [sum(m * x for m, x in zip(r, l)) for r in ((.4124, .3576, .1805), (.2126, .7152, .0722), (.0193, .1192, .9505))]
    f = [(v / w) ** (1 / 3) if v / w > .008856 else 7.787 * v / w + 16 / 116 for v, w in zip(X, (.9505, 1, 1.089))]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])
DEUT = ((.367322, .860646, -.227968), (.280085, .672501, .047413), (-.01182, .04294, .968881))
def cb_gap(a, b):       # how far apart two colors look with the most common color blindness
    s = [lab([min(1, max(0, sum(m * lin(x) for m, x in zip(r, c)))) for r in DEUT]) for c in (a, b)]
    return sum((x - y) ** 2 for x, y in zip(*s)) ** .5

def charts(raw, M):
    """raw: [(tab, chart)] from the Sheets API. Returns one record a chart and the pairs that plot the same numbers."""
    tabname = {}; out = []
    for t, i, c in raw: tabname[i] = t
    for t, i, c in raw:
        s = c['spec']; b = s.get('basicChart') or {}; w = s.get('waterfallChart'); pie = 'pieChart' in s; prob = []
        P = lambda level, rule, what: prob.append([level, rule, what])
        ser = []
        for x in b.get('series', []):
            q = ((x.get('series') or {}).get('sourceRange') or {}).get('sources', [{}])[0]; tb = M.get(tabname.get(q.get('sheetId', 0), t), {}); v = []
            for r in range(q.get('startRowIndex', 0), q.get('endRowIndex', 0)):
                for k in range(q.get('startColumnIndex', 0), q.get('endColumnIndex', 0)):
                    try: v.append(float(tb[r + 1, k + 1][1]))
                    except (KeyError, ValueError): v.append(None)
            name = next((z for z in (tb.get((q.get('startRowIndex', 0) + 1, k), ('', ''))[1].strip() for k in range(1, 5)) if re.search('[A-Za-z]{2}', z)), '')
            col = rgb(x.get('colorStyle') or x.get('color')); over = {rgb(o.get('colorStyle') or o.get('color')) for o in x.get('styleOverrides', [])}
            ser.append(dict(name=name, kind=x.get('type') or b.get('chartType'), color=col, over=over, right=x.get('targetAxis') == 'RIGHT_AXIS', label=(x.get('dataLabel') or {}).get('type') == 'DATA', v=v, dash=(x.get('lineStyle') or {}).get('type')))
        title, sub = s.get('title', ''), s.get('subtitle', ''); bars = [x for x in ser if x['kind'] in ('COLUMN', 'BAR', 'AREA')]; ax = {a.get('position'): a for a in b.get('axis', [])}
        left = ax.get('LEFT_AXIS', {}); low = (left.get('viewWindowOptions') or {}).get('viewWindowMin')
        if pie: P('minor', 'pie', 'pie or donut: use sorted bars')
        if (s.get('pieChart') or b).get('threeDimensional'): P('major', '3d', '3D distorts the values')
        if bars and low and low > 0: P('major', 'zero', f'bars start at {low:g}, not zero')
        elif bars and low is None and not any(q is not None and q < 0 for x in bars for q in x['v']): P('minor', 'zero', 'bars have no fixed zero')
        elif not bars and low and ser: P('note', 'cut', f'axis starts at {low:g}: fine for a line, say so')
        if not title: P('minor', 'title', 'no title')
        if len(sub) > 150: P('minor', 'words', f'subtitle runs {len(sub.split())} words')
        if ser and not left.get('title'): P('minor', 'unit', 'left axis has no unit')
        if any(x['right'] for x in ser): P('minor', 'dual', 'two axes: the crossing points mean nothing' + ('' if (ax.get('RIGHT_AXIS') or {}).get('title') else ', and the right axis has no unit'))
        if len(ser) > 4: P('minor', 'many', f'{len(ser)} series in one chart')
        same = [k for k, g in itertools.groupby(sorted(ser, key=lambda x: hx(x['color'])), key=lambda x: hx(x['color'])) if len(list(g)) > 1]
        if same: P('minor', 'same', f"{sum(hx(x['color']) in same for x in ser)} series share a color, so nobody can tell them apart")
        legend = b.get('legendPosition', 'NO_LEGEND') != 'NO_LEGEND'; many = len(ser) > 1 and len({hx(x['color']) for x in ser}) > 1
        if legend and len(ser) == 1 and not ser[0]['over']: P('minor', 'legend', 'one series doesn\'t need a legend')
        elif many and not legend: P('minor', 'key', 'more than one series and no legend: add one at the bottom')
        elif not legend and re.search(r'\b(blue|grey|gray|navy|red|green|slate)\b', sub, re.I): P('minor', 'key', 'the subtitle names colors, so the key fails for anyone who can\'t see them: add a legend')
        for x, y in itertools.combinations(bars, 2):
            both = [(m, n) for m, n in zip(x['v'], y['v']) if m and n]; eq = sum(abs(m - n) < 1e-6 * abs(n) for m, n in both)
            if eq >= 3 and eq >= .4 * len(both): P('minor', 'echo', f'two series are identical in {eq} of {len(both)} periods')
        cols = {c for x in ser if not (x['label'] and x['kind'] != 'LINE') for c in {x['color']} | x['over']}      # a labeled bar can be pale
        pale = sorted({hx(c) for c in cols if contrast(c, (1, 1, 1)) < 3})
        if pale: P('minor', 'pale', 'too pale on white: ' + ', '.join(pale))
        twin = [(x['name'], y['name']) for x, y in itertools.combinations(ser, 2) if x['color'] != y['color'] and cb_gap(x['color'], y['color']) < 12]
        if twin: P('minor', 'blind', 'two series look alike with color blindness')
        if w and re.search(r'\bred\b', sub, re.I) and re.search(r'\bgreen\b', sub, re.I): P('minor', 'blind', 'red against green')
        if not s.get('altText'): P('minor', 'alt', 'no alt text')
        out.append(dict(tab=t, title=title or '(no title)', kind=(b.get('chartType') or ('WATERFALL' if w else 'PIE' if pie else 'OTHER')).lower(), problems=prob, series=ser))
    # the same numbers on more than one chart, or one chart that is another's running total
    pairs, group = [], []
    runs = lambda v: [round(x, 3) for x in v if x is not None]
    alike = lambda p, q: len(p) > 3 and len(q) > 3 and min(len(p), len(q)) >= .6 * max(len(p), len(q)) and len(set(p) - {0}) > 2 and len(set(p) & set(q) - {0}) >= .8 * min(len(set(p) - {0}), len(set(q) - {0}))
    for c in out:
        for x in c['series']:
            p = runs(x['v']); g = next((g for g in group if alike(g[0], p)), None)
            if g: g[2].append(c['title'])
            else: group.append([p, x['name'], [c['title']]])
    same = [[n, list(dict.fromkeys(w))] for _, n, w in group if len(set(w)) > 1]
    def total(x, y):
        p, q = runs(x['v']), runs(y['v']); t = list(itertools.accumulate(p))
        return len(p) == len(q) > 3 and sum(v != 0 for v in p) > 1 and all(abs(m - n) < .01 * max(1, abs(n)) for m, n in zip(t, q))
    for a, z in itertools.permutations(out, 2):
        n = sum(any(total(x, y) for y in z['series']) for x in a['series'])
        if n and n >= .4 * len(a['series']): pairs.append([z['title'], a['title']])
    for c in out: del c['series']
    return out, same, pairs
