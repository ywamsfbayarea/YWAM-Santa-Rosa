"""Reads the saved copy of the old Wix site (audit/source/pages) and writes a plain outline of every page:
its sections in order, with each heading, paragraph, list, button, link, photo, form and embedded app.

    python3 tools/wix_outline.py            # writes audit/outline/<page>.md and audit/outline/outline.json

The outline is the checklist the new pages were written from, and what tools/text_kept.py compares them with.
Nothing is fetched: it only reads files already in audit/.
"""
import json, os, re, sys, urllib.parse
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT = os.path.join(ROOT, 'audit')
HOSTS = ('www.ywamsantarosa.org', 'ywamsantarosa.org')
TEXT_TAGS = ('h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'li', 'blockquote')


def clean(s):
    return re.sub(r'\s+', ' ', (s or '').replace('\u200b', '').replace('\xa0', ' ')).strip()


def wix_uri(src):
    """static.wixstatic.com/media/<file>/v1/fill/... -> <file> (the original upload)."""
    m = re.search(r'static\.wixstatic\.com/media/([^/?#]+)', src or '')
    return m.group(1) if m else None


def local(href):
    """Old-site links as site paths; outside links unchanged."""
    if not href: return ''
    p = urllib.parse.urlparse(href)
    if p.netloc.lower() in HOSTS: return (p.path or '/') + (('#' + p.fragment) if p.fragment else '')
    return href


def inline_html(el):
    """Text of a rich-text element keeping bold, italic, underline and links (Wix wraps everything in styled spans)."""
    out = []
    def walk(n):
        if isinstance(n, NavigableString):
            out.append(str(n).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')); return
        if not isinstance(n, Tag): return
        name = n.name
        style = (n.get('style') or '').replace(' ', '').lower()
        tag = None
        if name in ('strong', 'b') or 'font-weight:bold' in style or 'font-weight:700' in style: tag = 'strong'
        elif name in ('em', 'i') or 'font-style:italic' in style: tag = 'em'
        elif name == 'u' or 'text-decoration:underline' in style: tag = 'u'
        if name == 'br': out.append('<br>'); return
        if name == 'a' and n.get('href'):
            out.append('<a href="%s">' % local(n['href']).replace('"', '%22'))
            for c in n.children: walk(c)
            out.append('</a>'); return
        if tag: out.append('<%s>' % tag)
        for c in n.children: walk(c)
        if tag: out.append('</%s>' % tag)
    for c in el.children: walk(c)
    h = ''.join(out)
    h = re.sub(r'\s+', ' ', h.replace('\u200b', '').replace('\xa0', ' ')).strip()
    for t in ('strong', 'em', 'u'):
        h = re.sub(r'</%s>(\s*)<%s>' % (t, t), r'\1', h)
        h = re.sub(r'<%s>\s*</%s>' % (t, t), '', h)
    return h


def items_of(root):
    """Everything meaningful under root, in page order."""
    items, seen_img = [], set()
    def emit_text(el):
        txt = clean(el.get_text(' '))
        if txt: items.append({'k': el.name, 'text': txt, 'html': inline_html(el)})
    def walk(n):
        if not isinstance(n, Tag): return
        name = n.name
        if name in ('script', 'style', 'noscript', 'svg', 'template'): return
        if name in TEXT_TAGS:
            if name == 'li' and n.find(['ul', 'ol']):
                for c in n.children: walk(c)
                return
            emit_text(n); return
        if name == 'img' or name == 'wow-image':
            uri = None
            if n.get('data-image-info'):
                try: uri = (json.loads(n['data-image-info']).get('imageData') or {}).get('uri')
                except Exception: uri = None
            img = n if name == 'img' else n.find('img')
            uri = uri or wix_uri((img or {}).get('src') if img else '')
            if uri and uri not in seen_img:
                seen_img.add(uri)
                bg = bool(n.find_parent(attrs={'data-testid': re.compile('bgMedia|colorUnderlay|bgLayers', re.I)})) or \
                     bool(n.find_parent(class_=re.compile(r'bgMedia|bgLayers', re.I)))
                items.append({'k': 'img', 'uri': uri, 'alt': clean(img.get('alt')) if img else '', 'bg': bg,
                              'w': (img.get('width') if img else None), 'h': (img.get('height') if img else None)})
            return
        if name == 'a':
            txt = clean(n.get_text(' '))
            href = local(n.get('href'))
            if n.find(['img', 'wow-image']):
                for c in n.children: walk(c)
                if items and items[-1]['k'] == 'img' and href: items[-1]['link'] = href
                return
            if txt and href:
                cls = ' '.join(n.get('class') or [])
                items.append({'k': 'btn' if ('button' in cls.lower() or n.get('role') == 'button' or n.find(class_=re.compile('button__label'))) else 'link',
                              'text': txt, 'href': href})
            return
        if name == 'button':
            txt = clean(n.get_text(' ')) or clean(n.get('aria-label'))
            if txt: items.append({'k': 'button', 'text': txt})
            return
        if name == 'form':
            fields = []
            for f in n.find_all(['input', 'textarea', 'select']):
                if f.get('type') in ('hidden', 'submit'): continue
                lab = f.get('aria-label') or f.get('placeholder') or f.get('name') or ''
                if f.get('id'):
                    l = n.find('label', attrs={'for': f['id']})
                    if l: lab = clean(l.get_text(' ')) or lab
                fields.append({'type': f.get('type') or f.name, 'label': clean(lab), 'required': f.has_attr('required') or f.get('aria-required') == 'true'})
            btns = [clean(b.get_text(' ')) for b in n.find_all('button') if clean(b.get_text(' '))]
            items.append({'k': 'form', 'fields': fields, 'buttons': btns})
            return
        if name == 'iframe':
            items.append({'k': 'iframe', 'src': n.get('src') or n.get('data-src') or '', 'title': n.get('title') or ''}); return
        if name in ('wix-video', 'video'):
            items.append({'k': 'video', 'info': (n.get('data-video-info') or n.get('src') or '')[:300]}); return
        for c in n.children: walk(c)
    walk(root)
    return items


def page_outline(html):
    soup = BeautifulSoup(html, 'lxml')
    head = {'title': clean(soup.title.string) if soup.title and soup.title.string else '',
            'description': (soup.find('meta', attrs={'name': 'description'}) or {}).get('content', ''),
            'og_image': (soup.find('meta', attrs={'property': 'og:image'}) or {}).get('content', '')}
    main = soup.find('main') or soup.body
    secs = []
    tops = main.find_all('section') if main else []
    tops = [s for s in tops if not s.find_parent('section')] or ([main] if main else [])
    for s in tops:
        its = items_of(s)
        if its: secs.append({'id': s.get('id') or '', 'items': its})
    out = {'head': head, 'sections': secs}
    for part in ('header', 'footer'):
        el = soup.find(part)
        out[part] = items_of(el) if el else []
    return out


def to_md(url, o):
    L = ['# %s' % url, '', 'Title: %s' % o['head']['title'], 'Description: %s' % o['head']['description'], '']
    def line(it):
        k = it['k']
        if k in TEXT_TAGS: return '- %s: %s' % (k, it['html'])
        if k == 'img': return '- IMG%s %s alt="%s" %sx%s%s' % (' (background)' if it.get('bg') else '', it['uri'], it.get('alt') or '', it.get('w') or '?', it.get('h') or '?',
                                                             ' -> ' + it['link'] if it.get('link') else '')
        if k in ('btn', 'link'): return '- %s: [%s](%s)' % (k.upper(), it['text'], it['href'])
        if k == 'button': return '- BUTTON: %s' % it['text']
        if k == 'form': return '- FORM: %s | buttons: %s' % ('; '.join('%s%s (%s)' % (f['label'], '*' if f['required'] else '', f['type']) for f in it['fields']), ', '.join(it['buttons']))
        if k == 'iframe': return '- IFRAME: %s %s' % (it['title'], it['src'][:200])
        return '- %s: %s' % (k.upper(), json.dumps(it)[:200])
    for i, s in enumerate(o['sections'], 1):
        L += ['## Section %d %s' % (i, s['id']), ''] + [line(it) for it in s['items']] + ['']
    return '\n'.join(L)


def main():
    inv = json.load(open(os.path.join(AUDIT, 'inventory.json')))['pages']
    outdir = os.path.join(AUDIT, 'outline'); os.makedirs(outdir, exist_ok=True)
    allp = {}
    for url, p in sorted(inv.items()):
        if p.get('status') != 200 or not p.get('saved_as') or p.get('duplicate_of'): continue
        o = page_outline(open(os.path.join(AUDIT, p['saved_as']), encoding='utf-8').read())
        path = urllib.parse.urlparse(p.get('final_url') or url).path or '/'
        allp[path] = o
        name = (path.strip('/') or 'home').replace('/', '__')
        open(os.path.join(outdir, name + '.md'), 'w').write(to_md(url, o) + '\n')
    json.dump(allp, open(os.path.join(outdir, 'outline.json'), 'w'), indent=1, ensure_ascii=False)
    # the header and footer are the same on every page: written once
    home = allp.get('/') or next(iter(allp.values()))
    L = ['# Header (every page)', ''] + ['- %s' % json.dumps(i, ensure_ascii=False)[:260] for i in home['header']] + ['', '# Footer (every page)', ''] + \
        ['- %s' % json.dumps(i, ensure_ascii=False)[:400] for i in home['footer']]
    open(os.path.join(outdir, '_header-footer.md'), 'w').write('\n'.join(L) + '\n')
    print('outlined %d pages -> audit/outline/' % len(allp))


if __name__ == '__main__':
    main()
