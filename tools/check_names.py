"""Fails if another ministry's name, address or web address is left anywhere in this repository.

    python3 tools/check_names.py

The site builder, admin page and form service were adapted from the YWAM Santa Cruz website. This check makes sure
none of that site's names, places or addresses come along. NOTICE.md (which credits where the code came from), this
file and the page check are the only exceptions; the README and two documents may name the sister site, nothing more.
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOWED = {'NOTICE.md', 'tools/check_names.py', 'tools/check_site.py'}
# These may name the sister site (they credit it or compare with it); they still may not carry its addresses or places.
MAY_NAME = {'README.md', 'docs/REDESIGN.md', 'docs/LAUNCH.md'}
HARD = re.compile(r'ywamsantacruz|boulder creek|two bar rd|ywamsc\b|ywamsc-', re.I)
BAD = re.compile(r'santa[ -]?cruz|ywamsantacruz|boulder creek|two bar rd|ywamsc\b|ywamsc-', re.I)
TEXT = ('.py', '.js', '.mjs', '.css', '.html', '.json', '.md', '.yml', '.yaml', '.toml', '.sql', '.sh', '.txt', '.csv',
        '.example', '.gitignore', 'LICENSE')

def files():
    try:
        out = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        return [f for f in out.splitlines() if f]
    except Exception:
        return [os.path.relpath(os.path.join(d, f), ROOT) for d, _, fs in os.walk(ROOT) if '.git' not in d for f in fs]

def main():
    bad = []
    for f in files():
        if f in ALLOWED or f.startswith('audit/') or not f.endswith(TEXT): continue
        p = os.path.join(ROOT, f)
        if not os.path.isfile(p): continue
        with open(p, encoding='utf-8', errors='replace') as fh:
            for n, line in enumerate(fh, 1):
                if (HARD if f in MAY_NAME else BAD).search(line): bad.append('%s:%d: %s' % (f, n, line.strip()[:140]))
    if bad:
        print('\n'.join(bad)); print('\nFAIL: %d line(s) name another ministry' % len(bad)); sys.exit(1)
    print('OK: no other ministry is named in the repository')

if __name__ == '__main__':
    main()
