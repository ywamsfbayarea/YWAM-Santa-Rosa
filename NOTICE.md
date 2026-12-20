# Attribution

- **Site generator, admin page and form service**: adapted from the YWAM Santa Cruz website, itself adapted from the
  YWAM SF Bay Area website (github.com/ywamsfbayarea), same organisation, same architecture. Those repositories were
  not changed. The events system (pages, calendar files, repeats, month view) was added here.
- **Fonts**: EB Garamond (Georg Duffner, Octavio Pardo) and DM Sans (Colophon Foundry, Jonny Pinhorn, Indian Type
  Foundry), SIL Open Font License 1.1, the same two fonts the previous site used. Details in `assets/fonts/LICENSE.md`.
- **Content**: text, photos, logo and event details copied from the previous ywamsantarosa.org (Wix), which
  YWAM Santa Rosa owns. Two of those photos (`friends-laughing.jpg`, `vineyard-sunset.jpg`) came to the old site from
  Pexels (free licence). Pictures from Wix's own stock library were **not** copied: they are licensed for Wix sites only.
- **Build and test tools** (not shipped to visitors): Python and Pillow (HPND licence); Cloudflare Wrangler and
  Miniflare (MIT / Apache-2.0); Playwright (Apache-2.0); Beautiful Soup and lxml (MIT / BSD) for reading the backup.
- **Services used at run time**: GitHub Pages; Google Maps (the map on an event's page). After launch, if approved:
  Cloudflare (Workers, D1, Turnstile) and Resend (email) for forms and the admin page.
