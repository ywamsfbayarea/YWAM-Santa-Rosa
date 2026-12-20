# Page migration report

From Wix (with its Events, Bookings, Donations, Forms and Members apps) at www.ywamsantarosa.org to the static site in
this repository. Saved on December 20, 2026 from a developer's browser: 45 addresses (the whole sitemap plus every
internal link), each as the plain page, as the browser drew it, and as a desktop and a phone screenshot
(`audit/`). The content was then built by `tools/import_wix.py`, which copies each paragraph from the saved pages by
its opening words and stops if one is missing; its report is `audit/import-report.md`.

**Rule followed throughout:** words, dates, prices, names, links and photos were copied exactly. Nothing was
rewritten, corrected or brought up to date. Things that look odd are listed in docs/CONTENT-QUESTIONS.md.

## Pages

| Old page | New page | Words kept | Notes |
|---|---|---|---|
| Home `/` | `/` | 100 % | Opening, Who we are, Vision, Mission, Recent Ministry (6 photos), contact form. Added: ministries, next events, pathways, newsletter. |
| About `/about-1` | `/about/` | 100 % | History (as a timeline, same sentences in date order), vision, mission, 7 values, Our Story, team, board. |
| Events `/event` | `/events/` | 65 %* | *The old list printed each event's date and address several times. Every event is listed once, with a calendar view and filters. |
| 27 event pages `/event-details-registration/…` | `/events/…/` | 94–99 % | Title, date, time, place, address, map position, summary and full description from the events app's own data. |
| Volunteer `/contact-5` | `/volunteer/` | 100 % | Six opportunities, email address, interest form (same fields). |
| Contact `/contact-9` | `/contact/` | 100 % | PO box, both phone numbers, email, form (same fields). The second, donation form was left out (question 14). |
| Donate `/donate` | `/donate/` | 97 % | Both paragraphs, the frequencies and amounts. The form itself stays on Wix; the Donate button opens it. |
| Privacy Policy `/privacy-policy` | `/privacy-policy/` | 100 % | Unchanged (question 18). |
| Book Online, 5 service pages, 3 booking calendars | Contact page | not carried over | Wix Bookings with payment (question 6). |
| Donation thank-you page | Donate page | not carried over | The Wix form's own screen, with placeholder text. |
| A member profile page | About page | not carried over | Part of Wix's members area, not site content. |

All 45 old addresses still work: 3 are unchanged and 42 forward to the new page (docs/URL-MAP.md).

## Events
27 events, each with its own page: Third Tuesday Prayer (Jan 19, 2027), Spring Break Missions Trip (Mar 14–19, 2027)
and Bible Equip Study (date to be decided) are current; 24 are in "Past events". Times were converted from the
events app's records to California time and match what the old pages show. Sign-up was open on the three current
events, so each has a sign-up form with the old button's words ("Coming? Let us know").

## Photos
18 of the ministry's own photos are on the new site, turned upright and limited to 2,600 pixels; the untouched
originals are in `audit/source/files/`. Not copied: pictures from Wix's stock library (the Events page banner, two
event pictures, the cartoon faces on the team) because they are licensed for Wix sites only, and one picture that
looks computer-made (question 12).

## Giving (unchanged)
| Where | Goes to | Check |
|---|---|---|
| Donate page button | `https://www.ywamsantarosa.org/donate` (the existing giving form) | checked by the browser test |
| Header "Donate", "Support Our Mission", "Financial Supporters" | the new Donate page | checked by the browser test |

No amount, recipient or tax wording was changed. The site has no card fields; the test checks for that too. No payment
was made during testing.

## Forms
Contact, volunteer, newsletter and event sign-up forms keep the old fields and required marks. They send nothing until
the form service is set up (docs/LAUNCH.md, phase B); until then, pressing the button shows a note asking the visitor to
email instead.

## Domain and email (not changed)
Nameservers are at Wix (`ns12.wixdns.net`, `ns13.wixdns.net`); the registrar of record is Tucows Domains Inc.; email
is Google Workspace (`aspmx.l.google.com`, SPF for Google). Details: `audit/dns/public-records.txt`.
