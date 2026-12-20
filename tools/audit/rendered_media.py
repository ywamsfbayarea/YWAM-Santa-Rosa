"""Some of the old site's photos only appear once the browser has run the page (galleries drawn inside a frame).
This reads the pages as the browser drew them (audit/source/rendered, saved by screenshots.mjs --dom) and downloads
any of the site owner's photos that the plain crawl did not see, at original size.

    python3 tools/audit/rendered_media.py        # writes audit/rendered-media.json

Read-only towards the old site. Wix's own stock media is skipped (see crawl.py).
"""
import glob, json, os, re, sys, time
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIT = os.path.join(ROOT, 'audit')
MEDIA = os.path.join(AUDIT, 'source/files/static.wixstatic.com/media')
OWNER = '0df861_'
UA = 'Mozilla/5.0 (compatible; YWAM-SantaRosa-Migration-Audit/1.0)'

def main():
    os.makedirs(MEDIA, exist_ok=True)
    found = {}
    # the pages as drawn by the browser, and the saved pages themselves (site icon and sharing image are only named in <head>)
    for f in sorted(glob.glob(os.path.join(AUDIT, 'source/rendered/*.html')) + glob.glob(os.path.join(AUDIT, 'source/pages/**/index.html'), recursive=True)):
        h = open(f, encoding='utf-8', errors='replace').read()
        for uri in re.findall(r'media/(%s[0-9a-f]{32}(?:~|%%7E)mv2\.[A-Za-z0-9]+)' % OWNER, h):
            found.setdefault(uri.replace('%7E', '~'), []).append(os.path.relpath(f, AUDIT))
    out, new = {}, 0
    for uri, where in sorted(found.items()):
        fn = os.path.join(MEDIA, uri.replace('~', '_'))
        rec = {'found_in': sorted(set(where))[:10], 'saved_as': os.path.relpath(fn, AUDIT)}
        if not os.path.exists(fn):
            r = requests.get('https://static.wixstatic.com/media/' + uri, headers={'User-Agent': UA}, timeout=90)
            if not r.ok or len(r.content) < 500:
                rec['error'] = 'HTTP %s' % r.status_code; rec.pop('saved_as'); out[uri] = rec; continue
            open(fn, 'wb').write(r.content); rec['downloaded'] = True; new += 1
            time.sleep(1)
        rec['bytes'] = os.path.getsize(fn)
        out[uri] = rec
    json.dump(out, open(os.path.join(AUDIT, 'rendered-media.json'), 'w'), indent=1, sort_keys=True)
    print('owner photos seen in rendered pages: %d, newly downloaded: %d' % (len(out), new))

if __name__ == '__main__':
    main()
