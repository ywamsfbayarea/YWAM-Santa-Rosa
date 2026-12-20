# Old address → new address

Every address found on the old Wix site (crawl and sitemap, `audit/inventory.json`) and where it leads now.
Made by `tools/url_map.py` (run after `python3 build.py`; the Test workflow runs it, so a missing page fails the build).
Moved addresses are listed in `content/redirects.json` (a developer edits it; see docs/MAINTENANCE.md). On GitHub Pages each one is
a small page that forwards instantly and tells Google the new address (canonical link). If Cloudflare is put in front
of the site at launch, the same list can become real 301 redirects (docs/LAUNCH.md, phase D).

| Old address | New address | What happens | Check |
|---|---|---|---|
| `/` | `/` | same address | ok |
| `/about-1/` | `/about/` | moved (permanent redirect) | ok |
| `/book-online/` | `/contact/` | moved (permanent redirect) | ok |
| `/booking-calendar/cultural-exchange/` | `/contact/` | moved (permanent redirect) | ok |
| `/booking-calendar/donation-consultation/` | `/contact/` | moved (permanent redirect) | ok |
| `/booking-calendar/donor-consultation/` | `/contact/` | moved (permanent redirect) | ok |
| `/contact-5/` | `/volunteer/` | moved (permanent redirect) | ok |
| `/contact-9/` | `/contact/` | moved (permanent redirect) | ok |
| `/donate/` | `/donate/` | same address | ok |
| `/donation-thank-you-page/` | `/donate/` | moved (permanent redirect) | ok |
| `/event/` | `/events/` | moved (permanent redirect) | ok |
| `/event-details-registration/bible-equip-study-of-1-peter-2026-07-19-13-00/` | `/events/bible-equip-study-of-1-peter-2026-07-19-13-00/` | moved (permanent redirect) | ok |
| `/event-details-registration/bible-equip-study-of-1-peter-2026-07-26-13-00/` | `/events/bible-equip-study-of-1-peter-2026-07-26-13-00/` | moved (permanent redirect) | ok |
| `/event-details-registration/bible-equip-study-of-1-peter-2026-08-02-13-00/` | `/events/bible-equip-study-of-1-peter-2026-08-02-13-00/` | moved (permanent redirect) | ok |
| `/event-details-registration/bible-equip-study-of-1-peter-2026-08-09-13-00/` | `/events/bible-equip-study-of-1-peter-2026-08-09-13-00/` | moved (permanent redirect) | ok |
| `/event-details-registration/bible-equip-study-of-1-peter-2026-08-16-13-00/` | `/events/bible-equip-study-of-1-peter-2026-08-16-13-00/` | moved (permanent redirect) | ok |
| `/event-details-registration/bible-equip-study-of-1-peter-2026-08-23-13-00/` | `/events/bible-equip-study-of-1-peter-2026-08-23-13-00/` | moved (permanent redirect) | ok |
| `/event-details-registration/bible-equip-study-of-1-peter-2026-08-30-13-00/` | `/events/bible-equip-study-of-1-peter-2026-08-30-13-00/` | moved (permanent redirect) | ok |
| `/event-details-registration/bible-equip-study-of-1-peter-2026-09-06-13-00/` | `/events/bible-equip-study-of-1-peter-2026-09-06-13-00/` | moved (permanent redirect) | ok |
| `/event-details-registration/bible-equip-study-sign-up/` | `/events/bible-equip-study-sign-up/` | moved (permanent redirect) | ok |
| `/event-details-registration/lets-go-prayer-walk/` | `/events/lets-go-prayer-walk/` | moved (permanent redirect) | ok |
| `/event-details-registration/mission-trip-to-ukraine/` | `/events/mission-trip-to-ukraine/` | moved (permanent redirect) | ok |
| `/event-details-registration/serve-in-the-tenderloin-sf/` | `/events/serve-in-the-tenderloin-sf/` | moved (permanent redirect) | ok |
| `/event-details-registration/spring-break-missions-trip/` | `/events/spring-break-missions-trip/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-2025-10-21-18-00/` | `/events/third-tuesday-prayer-2025-10-21-18-00/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-2026-01-20-18-00/` | `/events/third-tuesday-prayer-2026-01-20-18-00/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-april/` | `/events/third-tuesday-prayer-april/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-august/` | `/events/third-tuesday-prayer-august/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-dec/` | `/events/third-tuesday-prayer-dec/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-feb/` | `/events/third-tuesday-prayer-feb/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-jan/` | `/events/third-tuesday-prayer-jan/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-july/` | `/events/third-tuesday-prayer-july/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-june/` | `/events/third-tuesday-prayer-june/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-may/` | `/events/third-tuesday-prayer-may/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-nov/` | `/events/third-tuesday-prayer-nov/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-oct/` | `/events/third-tuesday-prayer-oct/` | moved (permanent redirect) | ok |
| `/event-details-registration/third-tuesday-prayer-sept/` | `/events/third-tuesday-prayer-sept/` | moved (permanent redirect) | ok |
| `/event-details-registration/ywam-santa-rosa-vision-trivia-night/` | `/events/ywam-santa-rosa-vision-trivia-night/` | moved (permanent redirect) | ok |
| `/privacy-policy/` | `/privacy-policy/` | same address | ok |
| `/profile/melinda/profile/` | `/about/` | moved (permanent redirect) | ok |
| `/service-page/cultural-exchange/` | `/contact/` | moved (permanent redirect) | ok |
| `/service-page/donation-consultation/` | `/contact/` | moved (permanent redirect) | ok |
| `/service-page/donor-consultation/` | `/contact/` | moved (permanent redirect) | ok |
| `/service-page/mission-training/` | `/contact/` | moved (permanent redirect) | ok |
| `/service-page/mission-training-1/` | `/contact/` | moved (permanent redirect) | ok |

## System addresses of the old site

The old site's member sign-in, booking and checkout screens (Wix apps) no longer exist: any such link shows the
friendly 404 page (which links to the main pages). There is nothing to log in to on the public site, so nothing to
attack. Old photo addresses on Wix's media servers are not ours to redirect: search engines re-find the photos on
the new pages.

45 old addresses checked, 0 problems.
