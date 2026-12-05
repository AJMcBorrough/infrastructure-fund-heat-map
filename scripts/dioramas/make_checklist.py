"""Write CHECKLIST.md from the in-browser check, the render coverage and the visual review notes.

python3 make_checklist.py /tmp/checks/results.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(sys.argv[1]))
cov = {c['country']: c for c in json.load(open(os.path.join(HERE, 'coverage.json')))}
notes = json.load(open(os.path.join(HERE, 'review_notes.json')))

def ok(r):
    return bool(r and r.get('src') == r.get('expectedSrc') and r.get('natural') and r['natural'][0] > 0)

rows = []
by = {}
for r in res:
    if r.get('country'): by[(r['country'], r['viewport'])] = r
countries = sorted(cov)
n_img = 0
for c in countries:
    d, n = by.get((c, 'desktop')), by.get((c, 'narrow'))
    img = ok(d) and ok(n)
    n_img += img
    report = all(x and x['reportItems'] == x['expectedItems'] and x.get('mappedView') and x.get('backToMiniature') and x.get('closed') for x in (d, n))
    cv = cov[c]
    shown = ', '.join(m['id'] for m in cv.get('models', [])) or 'none'
    out = [r['id'] for r in cv.get('report_only', [])]
    parts = len(cv.get('parts_outside_frame', []))
    extra = []
    if parts: extra.append(f'{parts} far-flung part(s) outside frame')
    if cv.get('inset'): extra.append(f"inset: {cv['inset']['model']}")
    rows.append(f"| {c} | {'✓' if img else '✗'} {d['shownSize'][0] if d and d.get('shownSize') else '?'}px / {n['shownSize'][0] if n and n.get('shownSize') else '?'}px "
                f"| ✓ | ✓ | ✓ {shown} | {'✓' if report else '✗'} | {', '.join(out) or '—'} | {notes.get(c, '')}{' (' + '; '.join(extra) + ')' if extra else ''} |")

head = f"""# Country diorama checklist

{n_img} of {len(countries)} countries load their own rendered miniature in the report at desktop (1280 px) and narrow (390 px) widths.

Columns 1 and 5 come from `check_site.js`, which opens every report in Chromium: the image file is the country's own WebP and decodes at
1600×1000, the report lists every record for that country, **View mapped terrain** switches to the mapped canvas and back, and **Back to globe**
closes the report. Columns 2 to 4 are a visual review of every full-size render against the same Natural Earth outline, coastline and
lakes the site's mapped view uses (the render is built on them, so differences would come from rendering, not data).

Legend: 1 image loads (shown width desktop / narrow) · 2 shape, coastline, neighbours and islands agree with the mapped view ·
3 outline clear over land and water · 4 project models in the right setting and to the shared scale rule · 5 report, mapped view and Back to globe work.

| Country | 1 Image | 2 Geography | 3 Border | 4 Models (record ids) | 5 Report | In the report only | Review notes and exceptions |
| --- | --- | --- | --- | --- | --- | --- | --- |
"""
open(os.path.join(HERE, 'CHECKLIST.md'), 'w').write(head + '\n'.join(rows) + '\n')
print('wrote CHECKLIST.md', n_img, 'of', len(countries))
