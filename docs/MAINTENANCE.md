# Looking after the site

## Part 1: staff (no technical knowledge needed)

Sign in at `/admin/` (set up in docs/LAUNCH.md, phase B). Changes you publish appear on the site about two minutes later.

- **Events → Add an event.** Give it a name, an address ending (lowercase words joined by dashes), a date and a
  time. Leave the time empty for an all-day event; tick "still to be decided" when there is no date yet. Choose
  "Repeats" for something weekly or monthly (for example every third Tuesday) instead of adding it again each time.
  An event moves to "Past events" by itself the day after it ends. Nothing needs deleting.
- **Pages.** Each page is a list of sections and blocks. Click a block to change its words, photo or buttons.
  The **Visual editor** lets you click on the page itself and type.
- **Photos.** Upload a photo from your computer or phone; the site makes the smaller copies it needs. Always fill in
  the description: it is read aloud to people who cannot see the photo.
- **Menu & footer, Announcement & contact, Settings**: the menu, the two header buttons, contact details, social
  links, and where form emails go.
- Editors publish page and event changes straight away; menu and settings changes need an administrator.
- Every change is kept: **History** on a page shows earlier versions and can bring one back.

## Part 2: developer

- Content: `content/settings.json`, `content/events.json`, `content/pages/*.json`, `content/uploads/`.
  A page's address comes from its file name (`about.json` = `/about/`). Event pages are made from `events.json`.
- Build: `python3 build.py` → `_site/`. Environment: `BASE` (sub-folder), `SITE_URL`, `INDEXING` (0 hides the site
  from search engines), `BUILD_DATE` (pretend today is another day, for testing what counts as past).
- Design: `assets/site.css` (the palette is the block of variables at the top), `assets/site.js`.
- Old addresses: `content/redirects.json`; `python3 tools/url_map.py` rewrites docs/URL-MAP.md and fails if one breaks.
- Tests: docs/TESTING.md. The **Test** workflow runs them on every push; **Build site** publishes, and also runs
  every night so finished events move to the archive.
- `tools/import_wix.py` made the first content from the backup in `audit/`. **Do not run it again** once staff are
  editing: it overwrites `content/`.
- The backup: `tools/audit/crawl.py` (pages and files), `tools/audit/screenshots.mjs --dom` (screenshots and the pages
  as a browser draws them), `tools/audit/rendered_media.py` (photos only a browser sees), `tools/wix_outline.py`.
- Dependencies: Dependabot opens update pull requests weekly (`.github/dependabot.yml`).
