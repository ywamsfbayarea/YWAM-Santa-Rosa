# Tests and their results

Run on December 20, 2026, on the branch `claude/ywam-santa-rosa-migration`. The **Test** workflow runs the same checks
on every push.

| Check | Command | Result |
|---|---|---|
| Every page has a title, canonical address, one main heading, photo descriptions, valid structured data, is in the sitemap, and has nothing left from the sister sites | `python3 tools/check_site.py` | 35 pages, 0 errors, 0 warnings |
| Every link and photo on the site leads somewhere | `python3 tools/check_links.py` | 0 missing |
| Every old address still works | `python3 tools/url_map.py` | 45 addresses, 0 problems |
| The old pages' words are on the new pages | `python3 tools/text_kept.py` | 34 pages compared, 94–100 % (the old events list 65 %, explained in `audit/text-kept.md`); 11 pages not carried over, each with its reason |
| Event dates, repeats, calendar files, what counts as past | `python3 tools/test_events.py` | 37 checks pass |
| No other ministry's name or address is in the repository | `python3 tools/check_names.py` | pass |
| Form and admin service (sign-in, levels, approvals, saving, form emails; a fake GitHub and mailbox) | `cd service && npm test` | 94 checks pass |
| The site in a browser, computer and phone sizes | `node tools/test_browser.mjs` | 31 checks pass in Google Chrome and 31 in WebKit (Safari's engine) |

The browser test covers: each main page loading without script errors; the name, tagline and three opening buttons;
the next-events row and its countdown; the events list, its filter, calendar and archive; an event's page with its
calendar file and structured data; the photo viewer; the Donate button's address and the absence of card fields;
the volunteer, contact and about pages' exact details; old addresses forwarding; search; the not-found page; the admin
page opening; and on a phone, that nothing runs off the side, the menu opens, and buttons are large enough to tap.

## Not yet tested
- **A real iPhone, and Firefox.** WebKit on a computer is Safari's engine but not an iPhone: please open the preview
  on one. Firefox was not run.
- **Forms actually sending.** That needs the form service (docs/LAUNCH.md, phase C).
- **A person using a screen reader.**
- **Speed on the real host.** Lighthouse on the home page, phone profile, from a plain local server with no
  compression: performance 91, accessibility 100, best practices 100; SEO 61 because the preview is hidden from search
  engines on purpose.
