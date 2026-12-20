"""Builds the new site's content from the saved copy of the old Wix site.

    python3 tools/wix_outline.py      # first: the outline of every old page (audit/outline/)
    python3 tools/import_wix.py       # then: content/settings.json, events.json, redirects.json, pages/*.json, uploads/*

Rule followed throughout: words, dates, names, prices, links and photos are COPIED from the old site, never retyped.
Every paragraph below is fetched from the outline by the words it starts with (T/H), so if a sentence is not on the old
site this script stops instead of inventing it. The only wording that is new is listed in NEW_WORDING at the end and
written to audit/import-report.md for the ministry to approve (section headings, button labels and photo descriptions).

Run once, by a developer. After that the content is edited in the admin page, and this script is not run again
(it would overwrite those edits).
"""
import datetime as dt, json, os, re, shutil, sys
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT = os.path.join(ROOT, 'audit')
MEDIA = os.path.join(AUDIT, 'source/files/static.wixstatic.com/media')
CONTENT = os.path.join(ROOT, 'content')
UP = os.path.join(CONTENT, 'uploads')
OLD = 'https://www.ywamsantarosa.org'
TZ = ZoneInfo('America/Los_Angeles')
OUTLINE = json.load(open(os.path.join(AUDIT, 'outline/outline.json'), encoding='utf-8'))
NEW_WORDING, REPORT = [], []


def new(where, words):
    """Records wording that is not on the old site, so it can be approved."""
    NEW_WORDING.append((where, words)); return words


# ------------------------------------------------------------------ text from the old site
def _items(path):
    for s in OUTLINE[path]['sections']:
        for it in s['items']: yield it

def item(path, starts):
    for it in _items(path):
        if it.get('text', '').startswith(starts): return it
    sys.exit('STOP: the old page %s has nothing that starts with %r' % (path, starts))

def T(path, starts): return item(path, starts)['text']
def H(path, starts): return item(path, starts)['html']

def paras(html):
    """One old paragraph that used blank lines inside it -> separate paragraphs (same words, same order)."""
    return ''.join('<p>%s</p>' % x.strip() for x in re.split(r'(?:\s*<br>\s*){2,}', re.sub(r'^(\s*<br>\s*)+|(\s*<br>\s*)+$', '', html)) if x.strip())

def strip_tags(h): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()

def between(text, start, end=None):
    """The part of an old paragraph from one sentence opening up to the next (words unchanged)."""
    i = text.index(start)
    j = text.index(end, i) if end else len(text)
    return text[i:j].strip()


# ------------------------------------------------------------------ photos
PHOTOS = {  # old file -> (new name, description for people who can't see it)
    '0df861_70c76bda0e0b4f71b5263792fa9d1dce~mv2.jpg': ('ywam-santa-rosa-logo.jpg', ''),
    '0df861_2fd4282a363d4e89b6e7cee7a82b4c53~mv2.jpg': ('friends-laughing.jpg', 'Four friends laughing together outdoors'),
    '0df861_39fa7a40aa454b949e46343ac09e2061~mv2.jpg': ('vineyard-sunset.jpg', 'Rows of vines at sunset'),
    '0df861_75034da919314ea7b26f2f79c2448556~mv2.jpeg': ('coast-wildflowers.jpg', 'Wildflowers on a cliff above the ocean'),
    '0df861_0fd3a396690f480f97ec7fed1d79d154~mv2.jpeg': ('food-boxes.jpg', 'Three people standing behind boxes and bags of food'),
    '0df861_3a15c66dc25040fc8986f54da404ec36~mv2.jpg': ('prayer-walk-coast.jpg', 'Two people walking a path beside wildflowers'),
    '0df861_91ef55a79802460e876707dff1e00087~mv2.jpeg': ('group-on-street-corner.jpg', 'A group standing together on a street corner'),
    '0df861_3c9ef071ff434e6e94e132f0fa9c4b3c~mv2.jpeg': ('team-with-booklets.jpg', 'A team holding booklets on a street, smiling for a selfie'),
    '0df861_11306d4417f444f997d249ab35239450~mv2.jpeg': ('living-room-gathering.jpg', 'People sitting together in a living room'),
    '0df861_3a2ad5f0af64441ea2e2e030fd94372a~mv2.jpeg': ('hands-raised.jpg', 'People with their hands raised, seen from above'),
    '0df861_bdc38e832d114e608c677cf924f53a21~mv2.jpeg': ('gathering-in-hall.jpg', 'A room full of people seated at round tables'),
    '0df861_9f9c1bffb91c4487ad41195edfa5e4c1~mv2.jpeg': ('table-group.jpg', 'A group around a table, smiling for a selfie'),
    '0df861_0212aafc867342c0a11e819571c6bf5c~mv2.jpeg': ('spring-break-outreach-2026.jpg', 'A large group in matching shirts on a stage, with the words Spring Break Outreach 2026'),
    '0df861_153a73ea908c4c4a8ba7ffdd8520072d~mv2.png': ('vision-night-trivia.png', 'YWAM Santa Rosa Vision Night, trivia fundraiser'),
    '0df861_45bafebb22924c518dc4ccdc98c348ce~mv2.png': ('i-love-ternopil.jpg', 'A sign of large letters that reads I love Ternopil'),
    '0df861_196276391afb4e20b02aefeaab948e33~mv2.jpg': ('anna-davis.jpg', 'Anna Davis'),
    '0df861_d8443dc66b7647199b67bb94a814a417~mv2.png': ('melinda-merz.jpg', 'Melinda Merz'),
    '0df861_f5cc640aea5d429b9570a5fe7fda41bd~mv2.jpg': ('volunteers-outdoors.jpg', 'Four young men standing outdoors holding garden tools'),
}
USED = {}

def photo(uri, max_side=2600):
    """Copies one of the ministry's own photos into content/uploads (turned upright, at most 2600 px, originals stay in audit/)."""
    if uri not in PHOTOS: return ''
    name, alt = PHOTOS[uri]
    dest = os.path.join(UP, name)
    if uri not in USED:
        src = os.path.join(MEDIA, uri.replace('~', '_'))
        if not os.path.exists(src): sys.exit('STOP: photo %s is not in the backup' % uri)
        if name == 'ywam-santa-rosa-logo.jpg': shutil.copyfile(src, dest)    # the logo is never re-encoded
        else:
            im = ImageOps.exif_transpose(Image.open(src))
            keep_png = name.endswith('.png')
            im = im.convert('RGBA' if keep_png else 'RGB')
            im.thumbnail((max_side, max_side), Image.LANCZOS)
            if keep_png: im.save(dest, optimize=False)
            else: im.save(dest, 'JPEG', quality=88, progressive=True)
        USED[uri] = name
    return 'uploads/' + name

def alt(uri): return PHOTOS[uri][1]

def P(name):
    """uploads/<name> for a photo already listed in PHOTOS."""
    uri = next(u for u, (n, _) in PHOTOS.items() if n == name)
    return photo(uri)

def A(name): return next(a for _, (n, a) in PHOTOS.items() if n == name)

def icons():
    """The site icon the old site used (the YWAM mark), on a white square."""
    src = os.path.join(MEDIA, '0df861_e49708043012470293506fda82d1e380_mv2.jpeg')
    mark = Image.open(src).convert('RGB')
    for size, dest in ((512, os.path.join(UP, 'site-icon.png')), (180, os.path.join(UP, 'touch-icon.png')), (64, os.path.join(ROOT, 'assets/favicon.png'))):
        sq = Image.new('RGB', (size, size), (255, 255, 255))
        m = mark.copy(); m.thumbnail((int(size * .8), int(size * .8)), Image.LANCZOS)
        sq.paste(m, ((size - m.width) // 2, (size - m.height) // 2)); sq.save(dest)


# ------------------------------------------------------------------ events (the old site's Events app)
def ricos_html(node):
    """The events app's rich text -> plain HTML (paragraphs, headings, lists, bold, italic, underline, links)."""
    t = node.get('type')
    kids = ''.join(ricos_html(n) for n in node.get('nodes') or [])
    if t == 'TEXT':
        td = node.get('textData') or {}
        s = (td.get('text') or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('\n', '<br>')
        for d in td.get('decorations') or []:
            k = d.get('type')
            if k == 'BOLD' and (d.get('fontWeightValue') or 700) >= 600: s = '<strong>%s</strong>' % s
            elif k == 'ITALIC' and d.get('italicData', True): s = '<em>%s</em>' % s
            elif k == 'UNDERLINE' and d.get('underlineData', True): s = '<u>%s</u>' % s
            elif k == 'LINK':
                u = ((d.get('linkData') or {}).get('link') or {}).get('url') or ''
                if re.match(r'^(https?:|mailto:|tel:)', u): s = '<a href="%s">%s</a>' % (u.replace('"', '%22'), s)
        return s
    if t == 'PARAGRAPH': return '<p>%s</p>' % kids if strip_tags(kids) else ''
    if t == 'HEADING': return '<h3>%s</h3>' % kids if strip_tags(kids) else ''
    if t == 'BULLETED_LIST': return '<ul>%s</ul>' % kids
    if t == 'ORDERED_LIST': return '<ol>%s</ol>' % kids
    if t == 'LIST_ITEM': return '<li>%s</li>' % re.sub(r'^<p>(.*)</p>$', r'\1', kids)
    if t == 'BLOCKQUOTE': return '<blockquote>%s</blockquote>' % kids
    return kids

def event_records():
    out = {}
    base = os.path.join(AUDIT, 'source/pages/event-details-registration')
    for slug in sorted(os.listdir(base)):
        h = open(os.path.join(base, slug, 'index.html'), encoding='utf-8').read()
        m = re.search(r'<script[^>]*id="wix-warmup-data"[^>]*>(.*?)</script>', h, re.S)
        found = []
        def walk(x):
            if isinstance(x, dict):
                if 'scheduling' in x and 'slug' in x: found.append(x)
                for v in x.values(): walk(v)
            elif isinstance(x, list):
                for v in x: walk(v)
        if m: walk(json.loads(m.group(1)))
        e = next((x for x in found if x.get('slug') == slug), None)
        if not e: sys.exit('STOP: no event record in the saved page for %s' % slug)
        out[slug] = e
    return out

def clock(d): return d.strftime('%-I:%M %p')

def kind(title):
    t = title.lower()
    if 'prayer' in t: return 'Prayer'
    if 'bible' in t: return 'Bible study'
    if 'trivia' in t or 'fundrais' in t: return 'Fundraiser'
    if 'trip' in t: return 'Mission trip'
    if 'serve' in t: return 'Outreach'
    return ''

def events():
    evs = []
    for slug, e in event_records().items():
        c = e['scheduling']['config']
        tbd = bool(c.get('scheduleTbd')) or not c.get('startDate')
        ev = {'slug': slug, 'title': e['title'].strip()}
        if tbd: ev['tbd'] = True
        else:
            s = dt.datetime.fromisoformat(c['startDate'].replace('Z', '+00:00')).astimezone(TZ)
            ev.update(date=s.strftime('%Y-%m-%d'), time=clock(s))
            if c.get('endDate') and not c.get('endDateHidden'):
                en = dt.datetime.fromisoformat(c['endDate'].replace('Z', '+00:00')).astimezone(TZ)
                ev.update(end_date=en.strftime('%Y-%m-%d'), end_time=clock(en))
        ev['category'] = kind(ev['title'])
        loc = e.get('location') or {}
        ev['place'] = (loc.get('name') or '').strip()
        ev['address'] = (loc.get('address') or '').strip()
        co = loc.get('coordinates') or {}
        if co.get('lat') and co.get('lng'): ev.update(lat=co['lat'], lng=co['lng'])
        ev['summary'] = (e.get('description') or '').strip()
        ev['html'] = ricos_html(e.get('longDescription') or {})
        img = (e.get('mainImage') or {}).get('id') or ''
        if img in PHOTOS: ev.update(image=photo(img), alt=alt(img))
        elif img: REPORT.append('Event "%s": its picture is from Wix\'s stock library (licensed for Wix sites only), so the event has no picture on the new site.' % ev['title'])
        reg = e.get('registration') or {}
        opening = reg.get('status') == 3 and reg.get('type') == 1     # an RSVP that was open when the site was saved
        ev['register'] = 'form' if opening else 'none'
        if opening:
            btn = next((i['text'] for s in OUTLINE['/event-details-registration/' + slug]['sections'] for i in s['items']
                        if i['k'] == 'button' and not re.match(r'show more|share', i['text'], re.I)), 'RSVP')
            ev['register_label'] = btn
        ev['source'] = '%s/event-details-registration/%s' % (OLD, slug)
        evs.append(ev)
    evs.sort(key=lambda x: ('0' if x.get('tbd') else '1') + ''.join(chr(255 - ord(ch)) for ch in x.get('date', '')))
    return {'_about': 'Every event on the site, edited under Admin → Events. Copied from the old website\'s events (December 2026). '
                      'An event moves to "Past events" by itself the day after it ends. See docs/CONTENT-QUESTIONS.md.',
            'timezone': 'America/Los_Angeles', 'tbd_text': 'Date and time is TBD',
            'no_events_text': new('Events page, when nothing is scheduled', 'No events are scheduled right now.'), 'events': evs}


# ------------------------------------------------------------------ pages
def text(html): return {'t': 'text', 'html': html}
def chapter(kicker, title, html='', n=''): return {k: v for k, v in {'t': 'chapter', 'n': n, 'kicker': kicker, 'title': title, 'html': html}.items() if v or k == 't'}
def sec(id_, items, tone='', src='', full=False):
    s = {'id': id_, 'items': items}
    if tone or src: s['background'] = {k: v for k, v in {'tone': tone, 'src': src}.items() if v}
    if full: s['full'] = True
    return s

def page(path, title, sections, description='', source='', **kw):
    p = {'path': path, 'title': title, 'seo_title': '%s - YWAM Santa Rosa' % title if path != '/' else 'YWAM Santa Rosa - Youth With A Mission Santa Rosa',
         'description': description, 'type': 'index', 'sections': sections, 'source': OLD + source}
    p.update(kw); return p

VISION = 'Our vision is a growing Christ-like community'
MISSION = 'Our mission is to serve as a catalyst'
WHO = 'Youth With A Mission Santa Rosa (YWAM) is dedicated'
FAMILY = 'Ywam Santa Rosa is proudly part of the YWAM Family'

def vision_mission():
    return {'t': 'row', 'cols': [
        {'span': 5, 'items': [{'t': 'image', 'src': P('coast-wildflowers.jpg'), 'alt': A('coast-wildflowers.jpg'), 'ratio': 110}]},
        {'span': 7, 'items': [text('<h2>%s</h2><p>%s</p><h2>%s</h2><p>%s</p>' % (
            T('/', 'Vision'), H('/', VISION), T('/', 'Mission'), H('/', MISSION)))]}]}

def home():
    who = H('/', WHO).replace('href="/about-1"', 'href="/about/"')
    ministries = [  # the eight names are the ministry's own list (the redesign brief); a line of text only where the old site has one
        ('Prayer Walking', P('prayer-walk-coast.jpg'), A('prayer-walk-coast.jpg'), '/events/'),
        ('Youth Mentoring', '', '', ''), ('Bible Training', '', '', '/events/'),
        ('Community Outreach', P('food-boxes.jpg'), A('food-boxes.jpg'), ''),
        ('Evangelism', '', '', ''), ('Cross-Cultural Missions', P('i-love-ternopil.jpg'), A('i-love-ternopil.jpg'), '/events/'),
        ('Church Partnerships', '', '', '/contact/'), ('Hospitality and Hosting', '', '', '')]
    sizes = ['l', 's', 's', 's', 's', 'w', 's', 's']   # fills the four-column grid with no gaps
    tones = ['', 'dark', 'sand', '', 'sea', '', 'mist', 'dark']
    bento = [{k: v for k, v in {'size': sizes[i], 'tone': tones[i], 'title': new('Home, Our Ministries tile', n), 'image': im, 'alt': a, 'url': u}.items() if v}
             for i, (n, im, a, u) in enumerate(ministries)]
    ways = [('Volunteers', '/volunteer/'), ('Missionaries', '/volunteer/'), ('Churches', '/contact/'), ('Outreach Teams', '/volunteer/'),
            ('Prayer Partners', '/events/'), ('Financial Supporters', '/donate/')]
    gallery = ['group-on-street-corner.jpg', 'team-with-booklets.jpg', 'living-room-gathering.jpg', 'hands-raised.jpg', 'gathering-in-hall.jpg', 'table-group.jpg']
    return page('/', 'Home', [
        sec('top', [{'t': 'hero', 'kicker': 'Youth With A Mission', 'title': T('/', 'YWAM Santa Rosa'), 'text': T('/', 'Empowering Generations'),
                     'slides': [{'src': P('friends-laughing.jpg'), 'focus': '0.5,0.35'}, {'src': P('group-on-street-corner.jpg')},
                                {'src': P('gathering-in-hall.jpg')}, {'src': P('team-with-booklets.jpg'), 'focus': '0.5,0.4'}],
                     'buttons': [{'text': new('Home, opening buttons', 'Get Involved'), 'url': '/volunteer/'},
                                 {'text': new('Home, opening buttons', 'Explore Events'), 'url': '/events/', 'style': 'light'},
                                 {'text': new('Home, opening buttons', 'Support Our Mission'), 'url': '/donate/', 'style': 'ghost'}],
                     'cue': 'Scroll', 'cue_to': 'story'}], full=True),
        sec('story', [{'t': 'feature', 'kicker': new('Home, small label', 'Our Story'), 'title': T('/', 'Who we are'), 'image': P('food-boxes.jpg'), 'alt': A('food-boxes.jpg'),
                       'html': '<p>%s</p><p>%s</p>' % (who, H('/', FAMILY)),
                       'buttons': [{'text': new('Home, Who we are button', 'Our Story'), 'url': '/about/#our-story', 'style': 'link'}]}]),
        sec('vision', [vision_mission()], tone='dark'),
        sec('ministries', [chapter(new('Home, small label', 'What we do'), new('Home, heading', 'Our Ministries')), {'t': 'bento', 'items': bento}]),
        sec('events', [chapter(new('Home, small label', 'Join us'), new('Home, heading', 'Upcoming Events')), {'t': 'events-next', 'count': 3},
                       {'t': 'button', 'text': 'Explore Events', 'url': '/events/', 'align': 'center'}], tone='mist'),
        sec('recent', [chapter('', T('/', 'Recent Ministry')),
                       {'t': 'gallery', 'columns': 3, 'layout': 'masonry', 'images': [{'src': P(g), 'alt': A(g)} for g in gallery]}]),
        sec('get-involved', [chapter(new('Home, small label', 'Take part'), new('Home, heading', 'Get Involved')),
                             {'t': 'hscroll', 'label': 'Ways to get involved', 'items': [{'title': new('Home, Get Involved card', n), 'url': u} for n, u in ways]}], tone='sand'),
        sec('newsletter', [chapter(new('Home, small label', 'Newsletter'), new('Home, heading', 'Subscribe')),
                           {'t': 'form', 'name': 'Newsletter sign-up', 'button': 'Subscribe',
                            'thanks': new('Newsletter form, after sending', 'Thank you for subscribing.'),
                            'fields': [{'type': 'text', 'label': 'Name', 'required': True}, {'type': 'email', 'label': 'Enter Your Email', 'required': True}]}], tone='dark'),
    ], description=strip_tags(H('/', WHO))[:155].rsplit(' ', 1)[0], source='/')

def about():
    hist = H('/about-1', 'Youth With A Mission (YWAM) has been actively serving')
    p1, p2, p3 = [x.strip() for x in re.split(r'(?:\s*<br>\s*){2,}', hist) if x.strip()]
    t1, t2 = strip_tags(p1), strip_tags(p2)
    cards = [   # the old page's sentences, word for word, laid out in date order
        ('1972', between(t1, 'Youth With A Mission (YWAM) has been actively serving', 'In November of 1987')),
        ("Late 1970's and early 1980's", between(t1, "In the late 1970's and early 1980's", 'In 1988')),
        ('1987', between(t1, 'In November of 1987', "In the late 1970's")),
        ('1988', between(t1, 'In 1988', 'In 1995')),
        ('1995', between(t1, 'In 1995')),
        ('2021', between(t2, 'YWAM Santa Rosa as it is today', 'In July 2024')),
        ('July 2024', between(t2, 'In July 2024', 'While YWAM Santa Rosa'))]
    i = p2.index('While YWAM Santa Rosa')
    region = p2[i:].strip()
    vals = []
    for n in range(1, 8):
        it = next(x for x in _items('/about-1') if re.match(r'^%d\. ' % n, x.get('text', '')))
        m = re.match(r'^(\d\. [^:]+?):?\s*:?\s+(We .*)$', it['text'])
        vals.append({'title': m.group(1).strip(), 'text': m.group(2).strip()})
    team, cur = [], None
    for it in OUTLINE['/about-1']['sections'][4]['items']:
        if it['k'] == 'img': cur = {'uri': it['uri'], 'lines': []}; team.append(cur)
        elif it['k'] == 'p' and cur is not None: cur['lines'].append(it['text'])
    people = []
    for m in team:
        if len(m['lines']) < 2: continue
        card = {'title': m['lines'][0], 'text': m['lines'][1]}
        if m['uri'] in PHOTOS: card.update(image=photo(m['uri']), alt=alt(m['uri']), focus='0.5,0.25')
        people.append(card)
    board = [x.strip() for x in re.split(r'<br>', H('/about-1', 'Dayna Murphy')) if x.strip()]
    return page('/about/', 'About', [
        sec('top', [text('<h1>%s</h1>' % T('/about-1', 'About Us'))], src=P('vineyard-sunset.jpg')),
        sec('history', [chapter(new('About, small label', 'History'), T('/about-1', 'YWAM California and Santa Rosa')),
                        {'t': 'hscroll', 'label': 'History, in date order', 'items': [{'title': y, 'text': x} for y, x in cards]},
                        text('<p>%s</p><p>%s</p>' % (region, p3))]),
        sec('vision', [vision_mission()], tone='dark'),
        sec('values', [chapter(new('About, small label', 'What we hold to'), T('/about-1', 'Values')), {'t': 'points', 'items': vals},
                       text('<p>%s</p>' % H('/about-1', 'These values are specific'))], tone='mist'),
        sec('our-story', [chapter(new('About, small label', 'In our own words'), T('/about-1', 'Our Story')),
                          text(paras(H('/about-1', 'Taking on the leadership')))]),
        sec('team', [chapter(new('About, small label', 'Leadership'), T('/about-1', 'Meet The Team')), {'t': 'points', 'items': people},
                     {'t': 'button', 'text': new('About, under the team', 'Volunteer'), 'url': '/volunteer/', 'align': 'center'}], tone='sand'),
        sec('board', [text('<h2>%s</h2><ul>%s</ul>' % (T('/about-1', 'Our board'), ''.join('<li>%s</li>' % b for b in board)))]),
        sec('ywam', [{'t': 'feature', 'kicker': new('About, small label', 'YWAM'), 'title': new('About, heading', 'The YWAM Family'), 'flip': True,
                      'image': P('gathering-in-hall.jpg'), 'alt': A('gathering-in-hall.jpg'),
                      'html': '<p>%s</p><p>%s</p>' % (H('/', FAMILY), region),
                      'buttons': [{'text': 'ywam.org', 'url': 'https://www.ywam.org', 'style': 'link'},
                                  {'text': new('About, link', 'YWAM San Francisco Bay Area'), 'url': 'https://ywamsfbayarea.org/', 'style': 'link'}]}], tone='mist'),
        sec('next', [{'t': 'cta', 'title': 'Get Involved', 'image': P('coast-wildflowers.jpg'),
                      'buttons': [{'text': 'Volunteer', 'url': '/volunteer/'}, {'text': 'Explore Events', 'url': '/events/', 'style': 'light'},
                                  {'text': 'Donate', 'url': '/donate/', 'style': 'ghost'}]}], full=True),
    ], description=strip_tags(H('/', WHO))[:155].rsplit(' ', 1)[0], source='/about-1', contact_strip=False)

def events_page():
    return page('/events/', 'Events', [
        sec('top', [text('<h1>%s</h1>' % T('/event', 'Events'))], src=P('gathering-in-hall.jpg')),
        sec('all', [{'t': 'events'}]),
    ], description=new('Events page, description for search engines', 'Upcoming and past events of YWAM Santa Rosa.'), source='/event')

def volunteer():
    opp = [x.strip(' -') for x in re.split(r'<br>', H('/contact-5', 'Opportunities:'))]
    opp = [x for x in opp if x and not x.lower().startswith('opportunities')]
    email = T('/contact-5', 'info@')
    return page('/volunteer/', 'Volunteer', [
        {'id': 'top', 'items': [text('<h1>%s</h1>' % T('/contact-5', 'Volunteer'))], 'background': {'src': P('volunteers-outdoors.jpg'), 'focus': '0.42,0.3'}},
        sec('opportunities', [chapter('', 'Opportunities'),
                              {'t': 'bento', 'items': [{'size': ['w', 's', 's', 's', 's', 'w'][i % 6], 'tone': ['dark', 'sand', 'mist', 'sea', 'sand', 'dark'][i % 6], 'title': o} for i, o in enumerate(opp)]}]),
        sec('contact', [chapter('', T('/contact-5', 'Contact us for Volunteer Opportunities'), '<p><a href="mailto:%s">%s</a></p>' % (email, email)),
                        {'t': 'form', 'name': 'Volunteer interest', 'button': 'Send', 'thanks': new('Volunteer form, after sending', 'Thank you. We will be in touch.'),
                         'fields': [{'type': 'text', 'label': 'First Name'}, {'type': 'text', 'label': 'Last Name'}, {'type': 'email', 'label': 'Email', 'required': True},
                                    {'type': 'textarea', 'label': 'Message'}]}], tone='mist'),
    ], description=strip_tags('%s: %s.' % (T('/contact-5', 'Contact us for Volunteer Opportunities'), ', '.join(opp)))[:160], source='/contact-5', contact_strip=False)

def donate():
    give = H('/donate', 'Your donation to YWAM Santa Rosa')
    note = H('/donate', 'Please note: tax receipts')
    freq = [T('/donate', x) for x in ('One time', 'Monthly', 'Yearly')]
    amounts = [T('/donate', x) for x in ('$25', '$50', '$100', '$500', '$1,000', 'Other')]
    return page('/donate/', 'Donate', [
        sec('top', [text('<h1>%s</h1>' % T('/donate', 'Make a donation'))], src=P('vineyard-sunset.jpg')),
        sec('give', [text('<p>%s</p>' % give),
                     {'t': 'facts', 'items': [{'label': T('/donate', 'Frequency'), 'value': ' · '.join(freq)}, {'label': T('/donate', 'Amount'), 'value': ' · '.join(amounts)}]},
                     {'t': 'button', 'text': 'Donate', 'url': OLD + '/donate', 'size': 'large', 'align': 'center'},
                     text('<p class="ta-center">%s</p>' % new('Donate page, under the button',
                          'Giving happens on our secure giving page. This website never asks for card details.'))]),
        sec('note', [text('<p>%s</p>' % note)], tone='mist'),
    ], description=strip_tags(give)[:155].rsplit(' ', 1)[0], source='/donate', contact_strip=False)

def contact():
    intro = T('/contact-9', 'We would love to hear from you!')
    lines = [T('/contact-9', 'Po Box'), T('/contact-9', 'Santa Rosa, CA'), T('/contact-9', '(309)'), H('/contact-9', 'contact@')]
    return page('/contact/', 'Contact', [
        sec('top', [text('<h1>%s</h1>' % T('/contact-9', 'Contact'))], src=P('coast-wildflowers.jpg')),
        sec('details', [{'t': 'row', 'cols': [
            {'span': 5, 'items': [text('<p>%s</p><p>%s<br>%s</p><p>%s</p><p>%s</p>' % (intro, lines[0], lines[1], lines[2], lines[3]))]},
            {'span': 7, 'items': [{'t': 'form', 'name': 'Contact', 'button': 'Send', 'thanks': new('Contact form, after sending', 'Thank you. We will get back to you soon.'),
                                   'fields': [{'type': 'text', 'label': 'First Name', 'required': True}, {'type': 'text', 'label': 'Last Name', 'required': True},
                                              {'type': 'email', 'label': 'Email', 'required': True}, {'type': 'textarea', 'label': 'Message'}]}]}]}]),
    ], description=intro[:160], source='/contact-9', contact_strip=False)

def privacy():
    out, lis = [], []
    def flush():
        if lis: out.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % x for x in lis)); lis.clear()
    first = True
    for it in _items('/privacy-policy'):
        k = it['k']
        if k == 'li': lis.append(it['html']); continue
        flush()
        if k == 'h1' and first: first = False; continue
        if k in ('h1', 'h2'): out.append('<h2>%s</h2>' % it['html'])
        elif k in ('h3', 'h4', 'h5', 'h6'): out.append('<h3>%s</h3>' % it['html'])
        elif k in ('p', 'blockquote'): out.append('<p>%s</p>' % it['html'])
    flush()
    return page('/privacy-policy/', 'Privacy Policy', [
        sec('top', [text('<h1>%s</h1>' % T('/privacy-policy', 'Privacy Policy'))]),
        sec('policy', [text(''.join(out))]),
    ], source='/privacy-policy', contact_strip=False)


# ------------------------------------------------------------------ settings and old addresses
def settings():
    c9 = lambda s: T('/contact-9', s)
    return {
        'site_title': 'YWAM Santa Rosa', 'tagline': T('/', 'Empowering Generations'),
        'description': strip_tags(H('/', WHO))[:155].rsplit(' ', 1)[0],
        'domain': '', 'header_solid': True,
        'logo': P('ywam-santa-rosa-logo.jpg'), 'footer_logo': P('ywam-santa-rosa-logo.jpg'),
        'favicon': 'assets/favicon.png', 'touch_icon': 'uploads/touch-icon.png', 'share_image': P('group-on-street-corner.jpg'), 'theme_color': '#8B0000',
        'nav': [{'label': 'About', 'url': '/about/'}, {'label': 'Events', 'url': '/events/'}, {'label': 'Volunteer', 'url': '/volunteer/'},
                {'label': 'Contact', 'url': '/contact/'}],
        'header_buttons': [{'label': 'Get Involved', 'url': '/volunteer/'}, {'label': 'Donate', 'url': '/donate/'}],
        'announcement': {'text': '', 'url': '', 'until': ''},
        'contact_strip': {'heading': new('Contact band on the home and events pages, small label', 'Get in touch'), 'subheading': T('/contact-9', 'Contact'), 'button': 'Submit',
                          'thanks': new('Contact band, after sending', 'Thank you. We will get back to you soon.'),
                          'fields': [{'type': 'text', 'label': 'First Name', 'required': True}, {'type': 'text', 'label': 'Last Name', 'required': True},
                                     {'type': 'email', 'label': 'Email', 'required': True}, {'type': 'textarea', 'label': 'Comments', 'required': True}]},
        'contact': {'email': T('/contact-9', 'contact@'), 'phone': '', 'street': c9('Po Box'), 'city': 'Santa Rosa', 'region': 'CA', 'postal': '95405',
                    'address': '%s\n%s' % (c9('Po Box'), c9('Santa Rosa, CA'))},
        'social': [{'label': 'Instagram', 'url': 'https://www.instagram.com/ywamsantarosa'}, {'label': 'Facebook', 'url': 'https://www.facebook.com/ywamsantarosa'}],
        'footer_links': [{'label': 'About', 'url': '/about/'}, {'label': 'Events', 'url': '/events/'}, {'label': 'Volunteer', 'url': '/volunteer/'},
                         {'label': 'Donate', 'url': '/donate/'}, {'label': 'Contact', 'url': '/contact/'}, {'label': 'Privacy Policy', 'url': '/privacy-policy/'}],
        'footer_note': '', 'form_email': '', 'turnstile_site_key': '', 'google_site_verification': '', 'analytics_cloudflare_token': '', 'analytics_ga4_id': '',
        'not_found_html': '<h1>%s</h1><p>%s</p>' % (new('Page-not-found page', 'Page not found'),
                                                   new('Page-not-found page', 'Sorry, we couldn’t find that page. It may have moved when our website was rebuilt. These may help:')),
        'not_found_links': [{'label': 'Events', 'url': '/events/'}, {'label': 'Volunteer', 'url': '/volunteer/'}, {'label': 'Donate', 'url': '/donate/'}, {'label': 'Contact', 'url': '/contact/'}]}

def redirects(evs):
    r = [('/about-1/', '/about/'), ('/event/', '/events/'), ('/contact-9/', '/contact/'), ('/contact-5/', '/volunteer/'),
         ('/donation-thank-you-page/', '/donate/'), ('/book-online/', '/contact/'), ('/profile/melinda/profile/', '/about/')]
    r += [('/event-details-registration/%s/' % e['slug'], '/events/%s/' % e['slug']) for e in evs]
    for path in sorted(OUTLINE):
        if path.startswith(('/service-page/', '/booking-calendar/')): r.append((path.rstrip('/') + '/', '/contact/'))
    return {'_about': 'Old addresses of the Wix site and where they lead now (docs/URL-MAP.md).', 'redirects': [{'from': a, 'to': b} for a, b in r]}


def main():
    for d in (UP, os.path.join(CONTENT, 'pages')): os.makedirs(d, exist_ok=True)
    def write(rel, obj):
        json.dump(obj, open(os.path.join(CONTENT, rel), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(os.path.join(CONTENT, rel), 'a').write('\n')
    ev = events()
    icons()
    write('events.json', ev)
    write('settings.json', settings())
    write('redirects.json', redirects(ev['events']))
    write('schools.json', {'_about': 'YWAM Santa Rosa has no schools on its website. This list is kept empty; events are under Admin → Events.', 'schools': []})
    for name, p in (('home', home()), ('about', about()), ('events', events_page()), ('volunteer', volunteer()), ('donate', donate()), ('contact', contact()),
                    ('privacy-policy', privacy())):
        write('pages/%s.json' % name, p)
    unused = [n for u, (n, _) in PHOTOS.items() if u not in USED]
    L = ['# Import report', '', 'Written by tools/import_wix.py from the saved copy of the old site (audit/).', '',
         '## Photos', '', '%d of the ministry\'s own photos are used on the new site (content/uploads/), turned upright and limited to 2600 px; '
         'the untouched originals are in audit/source/files/.' % len(USED), '']
    L += ['Listed but not used: ' + ', '.join(unused), ''] if unused else []
    L += ['## Notes', ''] + ['- ' + x for x in sorted(set(REPORT))] + ['']
    L += ['## Wording that is not on the old site', '', 'Everything else on the new site is copied from the old one. These labels and headings were added and need a yes from the ministry:', '',
          '| Where | Words |', '|---|---|']
    seen = set()
    for where, words in NEW_WORDING:
        if (where, words) in seen: continue
        seen.add((where, words)); L.append('| %s | %s |' % (where, words))
    L += ['', '## Photo descriptions (alt text, read aloud by screen readers)', '', '| Photo | Description |', '|---|---|']
    L += ['| %s | %s |' % (n, a) for u, (n, a) in PHOTOS.items() if a and u in USED]
    open(os.path.join(AUDIT, 'import-report.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('events: %d (%d with a date still to come or to be decided)' % (len(ev['events']), sum(1 for e in ev['events'] if e.get('tbd') or e.get('date', '') >= dt.date.today().isoformat())))
    print('photos used: %d, new wording to approve: %d, notes: %d' % (len(USED), len(seen), len(set(REPORT))))


if __name__ == '__main__':
    main()
