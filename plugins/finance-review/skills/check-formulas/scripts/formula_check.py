#!/usr/bin/env python3
"""Check formulas against the formula rules. Exit 1 when any FAIL is found.

  formula_check.py NEW [--before OLD] [--all]

NEW and OLD: any of
  a .json list   [{"tab": "...", "cell": "D12", "formula": "=..."}]
  a .json        saved get_spreadsheet answer that includes userEnteredValue
  a folder       model backup (.tsv: cell, entered, shown)
--before  check only cells that changed since OLD
--all     list every finding (default: first 40)
"""
import collections, glob, json, os, re, sys

MAX_LEN, MAX_IF = 250, 2
ARRAY = 'ARRAYFORMULA FILTER QUERY UNIQUE SORT SORTN SPLIT FLATTEN SEQUENCE MAKEARRAY MAP BYROW BYCOL SCAN REDUCE'.split()
OTHER = 'LET LAMBDA REGEXMATCH REGEXEXTRACT REGEXREPLACE GOOGLEFINANCE SPARKLINE JOIN TO_TEXT TO_DATE'.split()
SHARED_DATA = ()
CONSTANTS = {0, 1, 2, 3, 4, 7, 10, 12, 28, 30, 52, 100, 360, 365, 365.25, 1000, 2000, 1000000}   # counts, calendar and units, never assumptions

def num(s):
    n = 0
    for ch in s: n = n * 26 + ord(ch) - 64
    return n
def split(a):
    m = re.fullmatch(r'\$?([A-Z]+)\$?(\d+)', a); return num(m[1]), int(m[2])
def letters(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s

def load(path):
    out = {}
    if os.path.isdir(path):
        files = [f for f in glob.glob(os.path.join(path, '**', '*.tsv'), recursive=True)]
        if not files: sys.exit(f'No .tsv files in {path}')
        for f in files:
            tab = os.path.basename(f)[:-4]
            for i, line in enumerate(open(f, encoding='utf8')):
                p = line.rstrip('\n').split('\t')
                if i == 0 and p[0].startswith('# '): tab = p[0][2:]; continue
                if len(p) > 1 and p[1]: out[tab, p[0]] = p[1]
        return out
    raw = open(path, encoding='utf8').read()
    if raw.startswith('[OUTPUT TRUNCATED'): sys.exit(f'TRUNCATED, ask for a smaller range: {path}')
    d = json.loads(raw)
    if isinstance(d, list) and d and 'cell' in d[0]:
        return {(x['tab'], x['cell'].replace('$', '')): str(x['formula']) for x in d}
    d = d.get('content', d) if isinstance(d, dict) else {}
    for s in d.get('sheets', []):
        for g in s.get('data', []):
            for i, row in enumerate(g.get('rowData', [])):
                for j, v in enumerate(row.get('values', [])):
                    u = v.get('userEnteredValue')
                    if u:
                        k, x = next(iter(u.items()))
                        a = letters(g.get('startColumn', 0) + 1 + j) + str(g.get('startRow', 0) + 1 + i)
                        out[s['properties']['title'], a] = str(x) if k != 'stringValue' else "'" + str(x)
    if not out: sys.exit(f'No cells found in {path}. Ask for sheets.properties.title and userEnteredValue.')
    return out

def bare(f):                      # drop text and tab names so only the logic is left
    return re.sub(r"'[^']*'!", 'T!', re.sub(r'"[^"]*"', '""', re.sub(r'_xlfn\.|_xlws\.', '', f)))

def depth(f):                     # deepest IF inside IF
    stack, best = [], 0
    for m in re.finditer(r'([A-Z][A-Z0-9_.]*)?\(|\)', f):
        if m[0] == ')':
            if stack: stack.pop()
        else:
            stack.append(m[1] == 'IF'); best = max(best, sum(stack))
    return best

def shape(f, cell):               # same shape = same formula copied across
    c, r = split(cell)
    def sub(m):
        if m[0].endswith('('): return m[0]
        a = m[1] + m[2] if m[1] else 'C%+d' % (num(m[2]) - c)
        b = m[3] + m[4] if m[3] else 'R%+d' % (int(m[4]) - r)
        return a + b
    return re.sub(r'(?<![A-Za-z0-9_])(\$?)([A-Z]{1,3})(\$?)(\d+)(?![\d(A-Za-z])', sub, f)

def check(tab, cell, f):
    if not f.startswith('='):
        if tab.startswith('Summary') and 'Covenant' not in tab and re.fullmatch(r'-?[\d.]+(e[+-]?\d+)?', f):
            yield 'REVIEW', 'typed number on a Summary tab', f
        return
    b = bare(f); fns = set(re.findall(r'([A-Z][A-Z0-9_.]*)\(', b))
    for x in sorted(fns & set(ARRAY)): yield 'FAIL', f'array function {x}', f
    for m in re.findall(r'\{[^}]*\}', b):
        if re.search(r'[A-Z!]', m): yield 'FAIL', 'array built in braces', f; break
    else:
        if '{' in b: yield 'REVIEW', 'fixed list typed in braces', f
    for x in sorted(fns & set(OTHER)): yield 'FAIL', f'{x} not allowed in a new formula', f
    if 'IMPORTRANGE' in fns: yield 'REVIEW', 'link to another file', f
    if '#REF!' in f: yield 'FAIL', 'broken reference', f
    if reads_itself(b, cell): yield 'FAIL', 'includes its own cell, circular in Excel', f
    for t in SHARED_DATA:
        if re.search(re.escape(f"'{t}'!") + r'\$?(?:[A-Z]+:\$?[A-Z]+|\d+:\$?\d+)(?![\d$A-Z])', f):
            yield 'FAIL', f'whole column or row of {t}', f
    n = re.sub(r"\$?[A-Z]{1,3}\$?\d+|\$?\d+:\$?\d+|T!", 'X', b)
    n = re.sub(r'\b(EDATE|EOMONTH)\(([^(),]*(?:\([^()]*\))?[^(),]*),\s*-?\d+\)', r'\1(\2)', n)      # a month offset is calendar math
    lit = [x for x in re.findall(r'(?<![\w.$])(\d+\.?\d*|\.\d+)(%?)(?![\w.(])', n)]
    odd = [a + p for a, p in lit if p or float(a) not in CONSTANTS]
    near = [a for a, p in lit if not p and float(a) not in (0, 1) and float(a) in CONSTANTS]
    # a whole number only matters when it is part of the math, not a lookup position
    odd = [x for x in odd if '.' in x or '%' in x or re.search(r'[*/+\-]\s*' + re.escape(x) + r'(?![\w.])|(?<![\w.])' + re.escape(x) + r'\s*[*/+\-]', n)]
    if odd: yield 'REVIEW', 'number typed in a formula', f"{', '.join(dict.fromkeys(odd))} in {f}"
    if len(f) > MAX_LEN: yield 'REVIEW', f'longer than {MAX_LEN} characters', f'{len(f)}: {f}'
    if depth(b) > MAX_IF: yield 'REVIEW', f'more than {MAX_IF} IFs deep', f

def reads_itself(b, cell):         # a direct circular reference
    if re.search(r'\b(ROWS?|COLUMNS?|OFFSET|CELL)\(', b): return False
    c, r = split(cell)
    for m in re.finditer(r'(?<![A-Za-z0-9_!$:.])\$?([A-Z]{1,3})\$?(\d+)(?::\$?([A-Z]{1,3})\$?(\d+))?(?![\w(:])', b):
        a, x = num(m[1]), int(m[2]); d, y = (num(m[3]), int(m[4])) if m[3] else (a, x)
        if min(a, d) <= c <= max(a, d) and min(x, y) <= r <= max(x, y): return True
    return False

AREAS = [('Works in Excel', ('array', 'fixed list', 'not allowed')), ('Links are sound', ('broken', 'includes its own', 'whole column', 'link to')),
         ('No typed numbers', ('number typed',)), ('Easy to read', ('longer', 'more than')), ('Same across the row', ('differs',)), ('Summaries only read', ('typed number on',))]

def scorecard(found):
    print('\n| Rule | | Fix | Review |\n|---|---|---|---|')
    for name, keys in AREAS:
        hit = [x[2] for x in found if any(k in x[3] for k in keys)]; f = hit.count('FAIL')
        print(f"| {name} | {'🔴' if f else '🟡' if hit else '✅'} | {f or '–'} | {len(hit) - f or '–'} |")
    print()

def odd_cells(cells, scope):      # one cell that differs from two matching neighbors
    rows = collections.defaultdict(dict)
    for (t, a), f in cells.items():
        c, r = split(a); rows[t, r][c] = (a, f)
    for (t, r), row in rows.items():
        for c, (a, f) in row.items():
            if (t, a) not in scope or c - 1 not in row or c + 1 not in row: continue
            l, m, n = (shape(row[k][1], row[k][0]) for k in (c - 1, c, c + 1))
            if l == n != m and l.startswith('=') and len(row) > 6:
                yield t, a, 'REVIEW', 'differs from both neighbors in its row', f

def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    every = '--all' in a; a = [x for x in a if x != '--all']
    old = {}
    if '--before' in a: i = a.index('--before'); old = load(a[i + 1]); del a[i:i + 2]
    new = load(a[0])
    scope = {k for k, v in new.items() if old.get(k) != v}
    found = [(t, c, *x) for t, c in scope for x in check(t, c, new[t, c])] + list(odd_cells(new, scope))
    group = collections.defaultdict(list)
    for t, c, lvl, why, f in found: group[lvl, t, split(c)[1], why].append((split(c)[0], c, f))
    keys = sorted(group); fails = [k for k in keys if k[0] == 'FAIL']
    nf = sum(len(group[k]) for k in fails); nr = sum(len(v) for v in group.values()) - nf
    print(f'{"🔴 FAIL" if nf else "🟡 PASS, with items to review" if nr else "✅ CLEAN"}: {len(scope):,} cells checked, {nf:,} fail, {nr:,} to review')
    scorecard(found)
    for k in keys if every else keys[:40]:
        g = sorted(group[k]); span = g[0][1] + (f' to {g[-1][1]}, {len(g)} cells' if len(g) > 1 else '')
        print(f'{k[0]:6} {k[1]} {span}: {k[3]}\n         {g[0][2][:140]}')
    if not every and len(keys) > 40: print(f'... {len(keys) - 40} more rows, use --all')
    sys.exit(1 if nf else 0)
if __name__ == "__main__": main()
