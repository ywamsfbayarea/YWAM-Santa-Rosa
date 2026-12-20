// Desktop (1440 wide) and phone (390 wide) screenshots of pages, for comparing the old and new sites.
//   node tools/audit/screenshots.mjs --inventory audit/inventory.json --out audit/screenshots           (old site)
//   node tools/audit/screenshots.mjs --base http://localhost:8000/YWAM-Santa-Rosa --paths / /dts/ --out _shots  (new site)
//   add --dom audit/source/rendered to also save each page as the browser drew it (HTML after scripts, and its visible text)
// Needs Playwright (npm i playwright && npx playwright install chromium). Full page, capped at 9000 px tall, JPEG.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2), opt = {};
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--paths') { opt.paths = []; while (args[i + 1] && !args[i + 1].startsWith('--')) opt.paths.push(args[++i]); }
  else if (args[i].startsWith('--')) opt[args[i].slice(2)] = args[++i];
}
const out = opt.out || 'audit/screenshots';
let urls;
if (opt.inventory) {
  const inv = JSON.parse(fs.readFileSync(opt.inventory, 'utf8')).pages;
  urls = [...new Set(Object.values(inv).filter((p) => p.status === 200 && p.saved_as && !p.duplicate_of).map((p) => p.final_url))].sort();
} else urls = (opt.paths || ['/']).map((p) => opt.base.replace(/\/$/, '') + p);
const name = (u) => { const p = new URL(u); return ((p.pathname.replace(/^\/|\/$/g, '') || 'home') + (p.search ? '_' + p.search.slice(1) : '')).replace(/[^A-Za-z0-9_-]+/g, '_').slice(0, 120); };
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
// --channel chrome uses an installed Google Chrome instead of Playwright's own Chromium; a proxy from the environment is honoured.
const launchOpt = {};
if (opt.channel) launchOpt.channel = opt.channel;
if (process.env.HTTPS_PROXY) launchOpt.proxy = { server: process.env.HTTPS_PROXY };
const browser = await chromium.launch(launchOpt);
for (const [kind, ctxOpt] of [['desktop', { viewport: { width: 1440, height: 900 } }],
                              ['mobile', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true,
                                userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1' }]]) {
  fs.mkdirSync(path.join(out, kind), { recursive: true });
  const ctx = await browser.newContext({ ...ctxOpt, deviceScaleFactor: 1, reducedMotion: 'reduce' });
  const page = await ctx.newPage();
  for (const u of urls) {
    try {
      // --wait load: for sites that never go quiet (Wix keeps connections open), wait for the page to load, then a fixed moment
      if (opt.wait === 'load') { await page.goto(u, { waitUntil: 'load', timeout: 60000 }); await pause(3500); }
      else await page.goto(u, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => page.goto(u, { waitUntil: 'load', timeout: 60000 }));
      await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 120)); } window.scrollTo(0, 0); });
      await pause(800);
      // a full-page picture is one very tall frame: make sure every photo is decoded first, or some are drawn blank
      await page.evaluate(() => Promise.all([...document.images].filter((i) => i.currentSrc || i.src).map((i) => { i.loading = 'eager'; i.decoding = 'sync'; return i.decode ? i.decode().catch(() => {}) : null; })));
      const h = Math.min(await page.evaluate(() => document.documentElement.scrollHeight), 9000);
      await page.screenshot({ path: path.join(out, kind, name(u) + '.jpg'), type: 'jpeg', quality: 55, fullPage: true, clip: { x: 0, y: 0, width: ctxOpt.viewport.width, height: h } });
      if (opt.dom && kind === 'desktop') {   // the page as the browser finally drew it (after scripts), and its visible words
        fs.mkdirSync(opt.dom, { recursive: true });
        fs.writeFileSync(path.join(opt.dom, name(u) + '.html'), await page.content());
        fs.writeFileSync(path.join(opt.dom, name(u) + '.txt'), await page.evaluate(() => document.body.innerText));
        let i = 0;   // embedded apps (galleries, event lists, forms) live in frames of their own
        for (const fr of page.frames().slice(1)) {
          try { const h = await fr.content(); if (h.length > 2000) fs.writeFileSync(path.join(opt.dom, name(u) + '.frame' + (++i) + '.html'), '<!-- ' + fr.url() + ' -->\n' + h); } catch (e) { /* frame went away */ }
        }
      }
      console.log(kind, u);
    } catch (e) { console.log('FAILED', kind, u, e.message.split('\n')[0]); }
    if (opt.inventory) await pause(opt.pause ? +opt.pause : 2500);   // be gentle with the old host's rate limiter
  }
  await ctx.close();
}
await browser.close();
console.log('screenshots:', urls.length, 'pages x 2');
