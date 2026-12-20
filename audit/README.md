# Backup of the old ywamsantarosa.org (Wix), December 20, 2026

Everything here was read from the public website with a developer's own browser and tools. Nothing was sent to the
old site, no form was submitted, and nothing behind a sign-in was read.

| Here | What it is |
|---|---|
| `inventory.md`, `inventory.json` | Every address found (45), with its title, word count, photos, forms and links |
| `source/pages/` | Each page exactly as the old site sent it |
| `source/rendered/` | Each page's visible words as a browser showed them (`.txt`), and the embedded apps' frames (the photo gallery) |
| `source/files/` | The ministry's own photos and logo at original size (20 files) |
| `screenshots/desktop`, `screenshots/mobile` | A picture of every page at computer and phone width |
| `outline/` | Each page as a plain list of headings, paragraphs, buttons, photos and forms (what the new pages were written from) |
| `dns/public-records.txt` | The domain's public records and registrar (nameservers at Wix, mail at Google) |
| `external-links.json`, `headers.json`, `platform.json` | Outside links and whether they answer; the old site's response headers; the platform detected |
| `import-report.md` | What `tools/import_wix.py` did: photos used, notes, and every piece of wording that is not from the old site |
| `text-kept.md` | How much of each old page's wording is on the new page that replaced it |
| `rendered-media.json` | Photos that only appear once a browser has run the page, and where they were seen |

Left out on purpose:
- Pictures from Wix's own stock library (licensed for Wix sites only). They are listed in `inventory.json`, not copied.
- One Google Maps key that Wix's events app puts in every event page: replaced with `AIza-REMOVED-FROM-THIS-BACKUP`.
- Anything from the Wix dashboard (contacts, subscribers, guest lists, donations). Those are private and must be
  exported by the ministry and kept privately (docs/LAUNCH.md, step 12), never in this public repository.
