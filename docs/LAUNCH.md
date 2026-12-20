# Launch plan: from the preview to ywamsantarosa.org

**Status (December 20, 2026):** the new site is complete on the preview, https://ywamsfbayarea.github.io/YWAM-Santa-Rosa/
(hidden from search engines). **Nothing live has changed**: ywamsantarosa.org is still the Wix site, its nameservers
are still Wix's, email is untouched. Every step marked **APPROVAL** waits for a yes from YWAM Santa Rosa leadership.
**Never paste a key, token or password into a chat or an email**: each goes only into the box named in the step.

## Decisions to make first

1. **Giving (blocks launch).** Wix takes the card payments today. Decide where online giving lives after the move
   (docs/CONTENT-QUESTIONS.md #1) and what happens to donors who give monthly or yearly through Wix.
2. **The Wix plan.** The domain's nameservers are Wix's, so the day the Wix plan ends the domain stops answering unless
   DNS has moved first (phase D). Do not cancel Wix until phase E is finished and giving is settled.
3. **Where the domain is registered.** The public record names Tucows Domains Inc. as registrar. Find the account that
   holds the domain (the Wix dashboard, or whichever company it was bought through) and make sure two people can sign in.

## Phase A: review (no live change)

1. **Review the preview** on a phone and a computer: every page, the menu, Get Involved and Donate. Compare with
   the old site (`audit/screenshots/` or the live site). Send corrections.
2. **Answer docs/CONTENT-QUESTIONS.md** and approve the new wording listed in `audit/import-report.md`.
3. **APPROVAL: repository.** It lives at `github.com/ywamsfbayarea/YWAM-Santa-Rosa`, **public** (needed for free GitHub
   Pages). It holds only public content and the public copy of the old site in `audit/`.
4. **Create `main`.** Merge the working branch `claude/ywam-santa-rosa-migration` into a new `main`, make it the
   default branch, then remove `'claude/**'` from the push branches in `.github/workflows/build.yml` and add the
   branch rules listed in SECURITY.md.

## Phase B: form and admin service (no change to the live site)

5. **APPROVAL: accounts.** Create (free) a Cloudflare account and a Resend account with a shared ministry address,
   two-step sign-in on, and a second administrator each.
6. Follow `service/README.md`: deploy the service and add its secrets. Its address looks like
   `https://ywamsantarosa-admin.<name>.workers.dev`.
7. **APPROVAL: DNS records for sending email.** Resend needs three or four new records. They do not touch the Google
   mail records. Add them where DNS is managed at that moment (Wix now, Cloudflare after phase D).
8. Put the service's address in `admin/index.html` (the comment there explains), the Turnstile site key in
   Admin → Settings, and the address from CONTENT-QUESTIONS #2 under Admin → Settings → Form emails.
9. **First sign-in** at `/admin/` on the preview with the setup key; invite the editors.

## Phase C: test the forms (no change to the live site)

10. On the preview, send each form with made-up details: contact, volunteer, newsletter, and one event sign-up. Check
    each arrives complete, at the right address, and that replying reaches the sender.
11. **APPROVAL: forms.** The office confirms the forms work and that receiving them by email is acceptable.

## Phase D: backups, then DNS (live, but nothing visible changes)

12. **Backups from the Wix dashboard, stored privately (never in this repository):** contacts and newsletter
    subscribers, event guest lists, donation records and the list of recurring donors, form submissions, and a list of
    every DNS record of the domain.
13. Move DNS to a provider you control (Cloudflare's free plan is what the sister sites use): add the domain, copy
    every record exactly (the Google mail records above all), then change the nameservers at the registrar. The site
    and email keep working because the records are the same. Test email both ways. Wait a day.

## Phase E: go live (APPROVAL: production change)

Pick a quiet weekday morning, with someone on hand who can check email and the forms.

14. GitHub → Settings → Pages → **Custom domain** `www.ywamsantarosa.org` (or the bare domain; pick one and forward
    the other).
15. Repository variables (Settings → Secrets and variables → Actions → Variables): `SITE_URL` =
    `https://www.ywamsantarosa.org`, `SITE_BASE` = `/`, `INDEXING` = `1`. Set `domain` in `content/settings.json`.
16. Change the website records (the `A` records of the bare domain and the `www` record) to GitHub Pages' addresses.
    Leave every mail record alone.
17. When the padlock shows, tick **Enforce HTTPS**. Check: home page, an old address such as `/about-1`, the Donate
    button, one form, and that email still arrives.
18. Point the service at the live address (`ADMIN_URL`, `SITE_URL`, `ALLOWED_ORIGINS` in `service/wrangler.toml`).
19. In Google Search Console, submit `sitemap.xml`.

## Going back
Until step 16 nothing public has changed. After it, putting the old website records back (from the list saved in
step 12) returns the domain to the Wix site within the hour, as long as the Wix plan is still running.

## After launch
Keep the Wix plan until giving, the subscriber list and the guest lists are settled, then decide whether to end it.
