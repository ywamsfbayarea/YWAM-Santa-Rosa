# The redesign: what was built, what was not, and why

Preview: https://ywamsfbayarea.github.io/YWAM-Santa-Rosa/ (hidden from search engines). The live site, its domain,
its DNS, its email and its giving form were not touched.

## What stayed the same (the brief's first rule)

| Kept | How |
|---|---|
| Logo with the rose | The old site's own logo file, unchanged, in the header and footer. The site icon is the old site's icon. |
| Colours | Deep red `#8B0000`, charcoal `#121212`, slate `#565B69`, dark gray `#3F424B`, white. Backgrounds, lines and hover states are tints and shades of those five; no other hue is used. |
| Fonts | EB Garamond (headings) and DM Sans (text), now served from the site itself, with larger sizes and clearer hierarchy. |
| Words | Mission, vision, values, history, story, team, board, giving and privacy text are copied word for word (97–100 % per page, `audit/text-kept.md`). |
| Photos | Only the photos already on the old site: 18 are used. No stock photos were added and none were generated. |

## The brief, point by point

| Asked for | Status |
|---|---|
| Home: opening with the name, the tagline and three buttons | **Built.** Four photos cross-fade (with a pause button); Get Involved, Explore Events, Support Our Mission. |
| Home: Our Story, Mission and Vision | **Built** from the old home page's own text and photos. |
| Home: Our Ministries (eight) | **Built as eight tiles with their names only.** The old site has no description of each ministry, and none was invented. Three tiles carry a photo that the old site ties to that ministry. See CONTENT-QUESTIONS #3. |
| Home: next three events with countdowns, dates, places, sign-up | **Built.** Updates by itself; an event that has ended drops off. |
| Home: Recent Ministry gallery | **Built.** The old gallery's six photos in a masonry layout; each opens full screen with next/previous buttons, arrow keys and swipe. The old photos have no captions, so none are shown. |
| Home: Get Involved (six pathways), newsletter, contact, footer | **Built.** The six cards link to the Volunteer, Contact, Events and Donate pages. |
| About: history timeline, mission, vision, seven values, story, team, board, YWAM connections | **Built.** The timeline uses the old page's sentences, placed in date order. Team and board are exactly who the old page lists. |
| Events: list and calendar views, filters, a page per event, sign-up, Google and Apple calendar, map, sharing, countdowns, automatic archive, repeats | **Built.** All 27 events of the old site were brought over (3 current, 24 in "Past events"). Repeating events are supported but not switched on: see CONTENT-QUESTIONS #5. |
| Volunteer: opportunities, interest form | **Built** with the six opportunities and the form. **Descriptions, FAQs and application steps were not written**: the old site has none (CONTENT-QUESTIONS #4). |
| Donate: one-time, monthly, yearly, custom amounts, cheque, fees, disclosures; keep the payment provider | **The page is built; payment stays where it is.** It shows the old page's text, options, fee note, cheque address and tax statement, and its Donate button opens the existing giving form. This site never takes card details and never shows a "success" of its own. What happens to giving at launch is the main open decision: LAUNCH.md, decision 1. |
| Search, back-to-top, custom 404, SEO, sharing previews, Organisation and Event data | **Built.** |
| Staff can update events, photos, pages, contact details | **Built**: the admin page has an Events editor. It works once the admin service is connected (LAUNCH.md, phase B). |
| GitHub Pages, Cloudflare-ready, reusable parts, responsive photos, reduced-motion support, mobile first | **Built.** Photos are served as WebP in three sizes. |
| React, TypeScript, Tailwind CSS, Framer Motion | **Not used.** The brief also says to follow the YWAM SF Bay Area and Santa Cruz approach, and that approach (plain pages built by `build.py`, hand-written CSS, a little JavaScript, no libraries) is what lets staff edit the site in the admin page and keeps it fast. Motion is CSS. If React is wanted instead, it is a rebuild of the front end and the admin page would not carry over. |
| AVIF photos | **Not built.** WebP only. |
| English and Spanish | **English only.** There are no approved Spanish texts; machine translation would be unverified ministry wording. Each page is one file, so a Spanish copy of each can be added later. |
| Newsletter integration | **A Subscribe form that emails the office.** No newsletter service is connected; the old site's subscriber list lives in Wix (CONTENT-QUESTIONS #8). |
| Sign-up integration for events | **A sign-up form on each open event that emails the office**, with the old form's fields. Wix's RSVP lists were not moved (CONTENT-QUESTIONS #7). |
| Parallax | **Not added.** Photos fade and scale gently instead; all motion stops for visitors who ask their device for reduced motion. |
| Testimonials, statistics, extra staff profiles | **None.** The old site has none, and none were invented. |
| Lighthouse 95+ | **Measured on the home page, phone profile, from a plain local server:** performance 91, accessibility 100, best practices 100. SEO reads 61 only because the preview is deliberately hidden from search engines; it also notes the old sentence "click here". Performance will be re-measured on the real host (TESTING.md). |
| WCAG 2.2 AA | **Checked by test and by Lighthouse (100)**, not by a person using a screen reader. Photo descriptions were written for this site and need the ministry's eye (`audit/import-report.md`). |

## New wording that needs approval

Everything on the site is the old site's wording except the short labels and headings listed in
`audit/import-report.md` (45 items: section headings such as "Our Ministries" and "Upcoming Events", button labels,
the eight ministry names and six pathways from the brief, form thank-you lines, and the photo descriptions).

## How to undo
The old Wix site is untouched and stays live until launch. Every change here is a commit on the branch
`claude/ywam-santa-rosa-migration`; any of them can be reverted on its own.
