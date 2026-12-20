# YWAM Santa Rosa website

The website of YWAM Santa Rosa (https://www.ywamsantarosa.org), rebuilt from Wix as a fast, secure static site and
redesigned in the ministry's own colours, fonts and logo. It is built from the files in `content/`, published with
GitHub Pages, and edited by staff in a simple admin page. Same code and approach as the YWAM SF Bay Area and
YWAM Santa Cruz sites.

**Status (December 20, 2026):** complete on the preview site, https://ywamsfbayarea.github.io/YWAM-Santa-Rosa/
(hidden from search engines). **The live domain still shows the old Wix site.** Nothing changes there until the
steps in docs/LAUNCH.md are approved.

## For staff
Edit the site at `/admin/` once the admin service is connected (docs/LAUNCH.md, phase B). Events are under
**Events**; every page is under **Pages**. See docs/MAINTENANCE.md.

## Documents

| Read this | For |
|---|---|
| [docs/REDESIGN.md](docs/REDESIGN.md) | **The redesign**: what was built against the brief, what was not and why |
| [docs/CONTENT-QUESTIONS.md](docs/CONTENT-QUESTIONS.md) | **Questions for the ministry** before launch (giving, sign-ups, wording, photos) |
| [docs/LAUNCH.md](docs/LAUNCH.md) | **Production plan**: every step from preview to the live domain, with the approvals needed |
| [docs/MIGRATION-REPORT.md](docs/MIGRATION-REPORT.md) | Page by page: what was copied from the old site and where it is now |
| [docs/URL-MAP.md](docs/URL-MAP.md) | Every old address and where it goes now (45 of 45 work) |
| [docs/TESTING.md](docs/TESTING.md) | The automated checks and their results |
| [docs/MAINTENANCE.md](docs/MAINTENANCE.md) | Looking after the site (staff and developer) |
| [SECURITY.md](SECURITY.md) · [service/README.md](service/README.md) | How the site is protected; setting up the form and admin service |
| [audit/](audit/) | Backup of the old site: every page, the ministry's photos, screenshots, public DNS, the import report |

## How it works
```
content/*.json, content/uploads/ ──build.py──> _site/ ──GitHub Pages──> visitors
/admin/ ──> service/ (Cloudflare Worker): sign-in, approvals, saves to this repository; form emails via Resend
```
- No site builder, PHP or database on the public site. No JavaScript libraries. Python 3.12 and Pillow at build time.
- Forms are emailed to the office and not stored. The Donate button goes to the ministry's existing giving page.
- Events live in `content/events.json`; each gets its own page and calendar file, and moves to "Past events" by
  itself (the site is rebuilt every night).
- Every push runs the tests; the branch is published by the **Build site** workflow.

## Quick start (developers)
```
pip install -r requirements.txt
python3 build.py                     # → _site/   (BASE=/ INDEXING=1 for a production-like build)
python3 -m http.server -d _site 8000
python3 tools/check_site.py && python3 tools/check_links.py && python3 tools/url_map.py
python3 tools/test_events.py && python3 tools/check_names.py && python3 tools/text_kept.py
OUT=_site_root BASE=/ INDEXING=0 python3 build.py && OUT=_site_root node tools/test_browser.mjs   # needs Playwright
cd service && npm ci && npm test
```
Secrets never go in this repository: see `service/.dev.vars.example` for the names, SECURITY.md for where they live.

## Licence
Code: MIT. Content (words, photos, logo, documents): all rights reserved by YWAM Santa Rosa. See LICENSE and NOTICE.md.
