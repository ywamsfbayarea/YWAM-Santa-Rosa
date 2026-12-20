"""How much of each old page's wording is on the new page that replaced it.

    python3 tools/wix_outline.py && python3 build.py && python3 tools/text_kept.py     # writes audit/text-kept.md

For every old page: the share of its words (headings, paragraphs, lists) that appear on the new page. Exits with an
error if a page falls under its floor. The floors below 90 % are explained beside them: they are old pages whose words
were mostly the Wix apps' own controls, not the ministry's text.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, os.environ.get('OUT', '_site'))
OUTLINE = json.load(open(os.path.join(ROOT, 'audit/outline/outline.json'), encoding='utf-8'))
MAP = {'/': '/', '/about-1': '/about/', '/event': '/events/', '/contact-5': '/volunteer/', '/contact-9': '/contact/', '/donate': '/donate/',
       '/privacy-policy': '/privacy-policy/'}
NOT_CARRIED = {
    '/book-online': 'Wix Bookings list (paid "consultations" and a finished course): needs the ministry\'s answer, CONTENT-QUESTIONS #6',
    '/service-page/': 'Wix Bookings service page: as above', '/booking-calendar/': 'Wix Bookings calendar: as above',
    '/donation-thank-you-page': 'the Wix donation form\'s own thank-you screen (placeholder text: "Thank you, Donor Name")',
    '/profile/': 'a Wix members-area profile page, not site content'}
FLOOR = {'/event': (40, 'the old list repeated each event\'s date, address and "More Info" several times; every event is on the new page once'),
         '/donate': (85, 'the old page\'s giving form printed its own labels ("0/100", "Comment (optional)", a computed total)'),
         '/contact-5': (80, 'a short page; the old heading held the six opportunities as one line')}
EVENT_FLOOR = (80, 'the events app\'s own labels ("Time & Location", "About the event", "Show More", "Share this event") are replaced by the new page\'s')

def words(s): return re.findall(r"[a-z0-9$#@][a-z0-9$#@.'’-]*", s.lower().replace('’', "'"))

def new_text(path):
    f = os.path.join(OUT, path.strip('/'), 'index.html')
    if not os.path.isfile(f): return None
    h = open(f, encoding='utf-8').read()
    h = re.sub(r'<(script|style)\b.*?</\1>', ' ', h, flags=re.S)
    return ' '.join(words(html.unescape(re.sub(r'<[^>]+>', ' ', h))))

rows, bad = [], []
for old in sorted(OUTLINE):
    reason = next((r for k, r in NOT_CARRIED.items() if old == k or (k.endswith('/') and old.startswith(k))), None)
    if reason: rows.append((old, '—', '', 'not carried over: ' + reason)); continue
    new = MAP.get(old) or ('/events/%s/' % old.rsplit('/', 1)[-1] if old.startswith('/event-details-registration/') else None)
    txt = new_text(new) if new else None
    if txt is None: rows.append((old, new or '?', '', 'MISSING')); bad.append(old); continue
    ow = [w for s in OUTLINE[old]['sections'] for it in s['items'] if it.get('text') for w in words(it['text'])]
    have = set(txt.split())
    kept = round(100 * sum(1 for w in ow if w.strip(".'") in have or w in have) / max(1, len(ow)))
    floor, why = FLOOR.get(old) or (EVENT_FLOOR if old.startswith('/event-details-registration/') else (90, ''))
    note = why if kept < 90 else ''
    if kept < floor: bad.append(old); note = 'BELOW %d %%' % floor
    rows.append((old, new, '%d %%' % kept, note))
L = ['# Words kept, page by page', '', 'Made by `tools/text_kept.py`. "Kept" is the share of the old page\'s words found on the new page.', '',
     '| Old page | New page | Kept | Note |', '|---|---|---|---|'] + ['| `%s` | `%s` | %s | %s |' % r for r in rows]
open(os.path.join(ROOT, 'audit/text-kept.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
pct = [int(r[2].split()[0]) for r in rows if r[2]]
print('text kept: %d pages compared, lowest %d %%, %d not carried over, %d problems' % (len(pct), min(pct), sum(1 for r in rows if r[1] == '—'), len(bad)))
if bad: print('problems:', ', '.join(bad), file=sys.stderr); sys.exit(1)
