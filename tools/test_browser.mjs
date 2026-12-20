// Browser test of the built site (a build with BASE=/): the things a visitor does, on a computer and on a phone.
//   OUT=_site_root BASE=/ INDEXING=0 python3 build.py
//   OUT=_site_root node tools/test_browser.mjs                 (Chromium; BROWSER=webkit for Safari's engine)
//   PW_CHANNEL=chrome OUT=_site_root node tools/test_browser.mjs   (an installed Google Chrome)
// Needs Playwright. Starts its own small web server; nothing is sent anywhere and no form is submitted.
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const pw = createRequire(import.meta.url)('playwright');

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const OUT = path.join(ROOT, process.env.OUT || '_site_root');
const GIVE = 'https://www.ywamsantarosa.org/donate';   // the giving page of the old site: must never change without the ministry's say
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp',
  '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2', '.ics': 'text/calendar', '.xml': 'application/xml', '.txt': 'text/plain' };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  let f = path.join(OUT, p);
  if (!f.startsWith(OUT)) { res.writeHead(403).end(); return; }
  if (fs.existsSync(f) && fs.statSync(f).isDirectory()) {
    if (!p.endsWith('/')) { res.writeHead(301, { Location: p + '/' }).end(); return; }   // as GitHub Pages does
    f = path.join(f, 'index.html');
  }
  if (!fs.existsSync(f)) { res.writeHead(404, { 'Content-Type': 'text/html' }).end(fs.existsSync(path.join(OUT, '404.html')) ? fs.readFileSync(path.join(OUT, '404.html')) : 'not found'); return; }
  let body = fs.readFileSync(f);
  // The pages tell browsers to fetch everything over https. Safari's engine applies that to this test server too
  // (Chrome exempts 127.0.0.1), so that one instruction is left out here; the rest of the security policy stays on.
  if (f.endsWith('.html')) body = Buffer.from(body.toString('utf8').replace(/;?\s*upgrade-insecure-requests/, ''));
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }).end(body);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const base = 'http://127.0.0.1:' + server.address().port;

const events = JSON.parse(fs.readFileSync(path.join(ROOT, 'content/events.json'), 'utf8')).events.filter((e) => !e.hidden);
const today = new Date().toISOString().slice(0, 10);
const upcoming = events.filter((e) => !e.tbd && (e.end_date || e.date) >= today);
const tbd = events.filter((e) => e.tbd);
const past = events.filter((e) => !e.tbd && (e.end_date || e.date) < today);

const engine = process.env.BROWSER === 'webkit' ? pw.webkit : pw.chromium;
const browser = await engine.launch(process.env.PW_CHANNEL && engine === pw.chromium ? { channel: process.env.PW_CHANNEL } : {});
let passed = 0; const failed = [];
async function check(name, fn) { try { await fn(); passed++; console.log('  ✓', name); } catch (e) { failed.push(name); console.log('  ✗', name, '\n     ', String(e.message).split('\n')[0]); } }
async function open(ctx, p) {
  const page = await ctx.newPage(); const errs = [];
  page.on('pageerror', (e) => errs.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error' && !/maps\.google|google\.com|ERR_|Failed to load resource/.test(m.text())) errs.push(m.text()); });
  await page.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());   // the test never leaves this computer
  await page.goto(base + p, { waitUntil: 'load' });
  return { page, errs };
}
const MAIN = ['/', '/about/', '/events/', '/volunteer/', '/donate/', '/contact/', '/privacy-policy/'];

// ---------------------------------------------------------------- computer
const desk = await browser.newContext({ viewport: { width: 1366, height: 850 } });
console.log('Computer (1366 wide)');
for (const p of MAIN) {
  await check(p + ' loads: one main heading, a title, a language, alt text on every photo, no script errors', async () => {
    const { page, errs } = await open(desk, p);
    assert.equal(await page.locator('h1').count(), 1, 'exactly one h1');
    assert.match(await page.title(), /YWAM Santa Rosa/);
    assert.match(await page.locator('html').getAttribute('lang'), /^en/);
    assert.equal(await page.locator('img:not([alt])').count(), 0, 'every img has an alt attribute');
    assert.match((await page.locator('meta[name=robots]').getAttribute('content')) || '', /noindex/, 'staging build is hidden from search engines');
    await page.waitForTimeout(300);
    assert.deepEqual(errs, []);
    await page.close();
  });
}
await check('home: the name, the tagline and the three opening buttons', async () => {
  const { page } = await open(desk, '/');
  assert.equal((await page.locator('h1').innerText()).replace(/\s+/g, ' ').trim(), 'YWAM Santa Rosa');
  assert.match(await page.locator('.hero-lead').innerText(), /Empowering Generations Through Connection and Belonging in Sonoma County/);
  const btn = async (t) => page.locator('.hero-btns a', { hasText: t }).getAttribute('href');
  assert.equal(await btn('Get Involved'), '/volunteer/'); assert.equal(await btn('Explore Events'), '/events/'); assert.equal(await btn('Support Our Mission'), '/donate/');
  assert.equal(await page.locator('.bento .bt').count(), 8, 'eight ministries');
  assert.equal(await page.locator('.gal-masonry figure').count(), 6, 'six gallery photos');
  await page.close();
});
await check('home: the logo is the ministry\'s own, and the header\'s Donate button goes to the Donate page', async () => {
  const { page } = await open(desk, '/');
  assert.match(await page.locator('.brand img').getAttribute('src'), /ywam-santa-rosa-logo/);
  assert.equal(await page.locator('.ctas a', { hasText: 'Donate' }).getAttribute('href'), '/donate/');
  await page.close();
});
await check('home: next events show ' + Math.min(3, upcoming.length + tbd.length) + ' cards, soonest first', async () => {
  const { page } = await open(desk, '/');
  const cards = page.locator('.ev-next .ev-card:not([hidden])');
  assert.equal(await cards.count(), Math.min(3, new Set(upcoming.map((e) => e.slug)).size + tbd.length));
  if (upcoming.length) {
    const first = upcoming.slice().sort((a, b) => a.date.localeCompare(b.date))[0];
    assert.match(await cards.first().innerText(), new RegExp(first.title.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
    assert.equal(await cards.first().locator('.ev-cd').isVisible(), true, 'countdown shows');
  }
  await page.close();
});
await check('gallery: a photo opens full screen, with next and previous buttons, arrow keys and its description', async () => {
  const { page } = await open(desk, '/');
  await page.locator('.gal-masonry a.gal-a').first().click();
  const lb = page.locator('dialog.lightbox'); await lb.waitFor({ state: 'visible' });
  const first = await lb.locator('img').getAttribute('src');
  assert.ok((await lb.locator('img').getAttribute('alt')).length > 5, 'the open photo is described');
  await lb.locator('.lb-next').click();
  const second = await lb.locator('img').getAttribute('src'); assert.notEqual(second, first, 'next button');
  await page.keyboard.press('ArrowLeft');
  assert.equal(await lb.locator('img').getAttribute('src'), first, 'arrow key goes back');
  await lb.locator('.lb-prev').click();
  assert.notEqual(await lb.locator('img').getAttribute('src'), first, 'previous wraps round to the last photo');
  await page.close();
});
await check('donate: the Donate button goes to the same giving page as before; this site has no card fields', async () => {
  const { page } = await open(desk, '/donate/');
  assert.equal(await page.locator('.b-button a', { hasText: 'Donate' }).getAttribute('href'), GIVE);
  assert.equal(await page.locator('input[autocomplete^="cc-"], input[name*="card" i], input[type=password]').count(), 0);
  const t = await page.locator('main').innerText();
  for (const w of ['TAX ID is #86-2953021', '3% processing fees', 'Po Box 2731, Santa Rosa, CA 95405', 'One time', 'Monthly', 'Yearly', '$1,000']) assert.ok(t.includes(w), 'has: ' + w);
  await page.close();
});
await check('events: list, filter, calendar and past events', async () => {
  const { page } = await open(desk, '/events/');
  const cards = page.locator('.ev-list .ev-card:not([hidden])');
  const n = new Set(upcoming.map((e) => e.slug)).size + tbd.length;
  assert.equal(await cards.count(), n);
  assert.equal(await page.locator('.ev-past li').count(), past.length, 'every past event is in the archive');
  const cat = (upcoming.concat(tbd).find((e) => e.category) || {}).category;
  if (cat) {
    await page.locator('.ev-tools .chipbtn', { hasText: cat }).click();
    const want = new Set(upcoming.concat(tbd).filter((e) => e.category === cat).map((e) => e.slug)).size;
    assert.equal(await cards.count(), want, 'filter ' + cat);
    await page.locator('.ev-tools .chipbtn', { hasText: 'All' }).click();
  }
  await page.locator('.ev-view .chipbtn', { hasText: 'Calendar' }).click();
  assert.ok(await page.locator('.cal-grid .cal-day').count() >= 28, 'a month of days');
  assert.equal(await page.locator('.ev-list').isVisible(), false);
  const title = await page.locator('.cal-head h3').innerText();
  await page.locator('.cal-nav button').nth(1).click();
  assert.notEqual(await page.locator('.cal-head h3').innerText(), title, 'next month');
  await page.locator('.ev-view .chipbtn', { hasText: 'List' }).click();
  assert.equal(await page.locator('.ev-list').isVisible(), true);
  await page.close();
});
const sample = upcoming[0] || past[0];
await check('an event\'s page (' + sample.slug + '): when, where, calendar file, structured data' + (upcoming[0] ? ', sign-up form' : ''), async () => {
  const { page } = await open(desk, '/events/' + sample.slug + '/');
  assert.equal((await page.locator('h1').innerText()).replace(/\s+/g, ' ').trim(), sample.title);
  const facts = await page.locator('.ev-detail .facts').innerText();
  assert.match(facts, /When/i); if (sample.place) assert.ok(facts.includes(sample.place));
  const ld = JSON.parse(await page.locator('script[type="application/ld+json"]').first().innerText());
  assert.ok(ld['@graph'].some((x) => x['@type'] === 'Event' && x.name === sample.title), 'Event structured data');
  if (upcoming[0]) {
    const ics = await page.locator('a[href$="event.ics"]').getAttribute('href');
    const r = await page.request.get(base + ics); assert.equal(r.status(), 200);
    const body = await r.text(); assert.ok(body.startsWith('BEGIN:VCALENDAR') && body.includes('SUMMARY:'), 'a calendar file');
    assert.match(await page.locator('a', { hasText: 'Add to Google Calendar' }).getAttribute('href'), /^https:\/\/calendar\.google\.com\/calendar\/render\?action=TEMPLATE/);
    if (sample.register === 'form') assert.equal(await page.locator('#register form input:not([type=hidden]):not([name=website]):visible').count(), 3, 'first name, last name, email');
  } else {
    assert.equal(await page.locator('.ev-ended').isVisible(), true, 'says it has ended');
    assert.equal(await page.locator('#register').count(), 0, 'no sign-up for a past event');
  }
  await page.close();
});
await check('volunteer: the six opportunities, the email address and the interest form', async () => {
  const { page } = await open(desk, '/volunteer/');
  const tiles = (await page.locator('.bento .bt-t').allInnerTexts()).map((x) => x.replace(/\s+/g, ' ').trim());
  assert.deepEqual(tiles, ['Social Media', 'School Staff', 'Short Term outreaches', 'Full-Time Missionary', 'Support Staff', 'Admin assistance']);
  assert.equal(await page.locator('a[href="mailto:info@ywamsantarosa.org"]').count() >= 1, true);
  assert.equal(await page.locator('form[data-form] textarea').count(), 1);
  await page.close();
});
await check('contact: address, both phone numbers, email, and a form whose required fields are marked', async () => {
  const { page } = await open(desk, '/contact/');
  const t = await page.locator('main').innerText();
  for (const w of ['Po Box 2731', 'Santa Rosa, CA 95405', '(309)621-2470 Melinda', '(307)221-0121 Anna', 'contact@ywamsantarosa.org']) assert.ok(t.includes(w), 'has: ' + w);
  assert.equal(await page.locator('form[data-form] [required]').count(), 3);
  await page.close();
});
await check('about: seven values, the two co-directors, six board members, links to YWAM and the Bay Area', async () => {
  const { page } = await open(desk, '/about/');
  const t = await page.locator('main').innerText();
  for (let i = 1; i <= 7; i++) assert.ok(new RegExp('\\b' + i + '\\. ').test(t), 'value ' + i);
  for (const w of ['Anna Davis', 'Melinda Merz', 'Co-Director', 'Dayna Murphy', 'Jenna Salamy', 'Tim Svoboda', 'Cindi Wagner', 'Lawrence Lehr', 'Craig Anderson', 'founded in 2021', 'In July 2024']) assert.ok(t.includes(w), 'has: ' + w);
  assert.ok(await page.locator('a[href="https://ywamsfbayarea.org/"]').count() >= 1); assert.ok(await page.locator('a[href^="https://www.ywamsanfrancisco.org"]').count() >= 1);
  await page.close();
});
await check('old addresses forward to the new pages (/about-1, /event, /contact-5, an old event address)', async () => {
  for (const [from, to] of [['/about-1', '/about/'], ['/event', '/events/'], ['/contact-5', '/volunteer/'], ['/contact-9', '/contact/'],
    ['/event-details-registration/' + sample.slug, '/events/' + sample.slug + '/']]) {
    const { page } = await open(desk, from);
    await page.waitForURL('**' + to, { timeout: 8000 });
    await page.close();
  }
});
await check('a wrong address shows the friendly not-found page', async () => {
  const { page } = await open(desk, '/no-such-page/');
  assert.match(await page.locator('h1').innerText(), /Page not found/i);
  await page.close();
});
await check('search finds a page by a word on it', async () => {
  const { page } = await open(desk, '/');
  await page.locator('.search-btn').first().click();
  await page.locator('input[type=search]').fill('Sonoma');
  await page.waitForSelector('.search-r a', { timeout: 8000 });
  assert.ok(await page.locator('.search-r a').count() >= 1);
  await page.close();
});
await check('admin page opens to its sign-in screen without script errors', async () => {
  const { page, errs } = await open(desk, '/admin/');
  await page.waitForTimeout(800);
  assert.ok((await page.locator('body').innerText()).length > 20);
  assert.deepEqual(errs, []);
  await page.close();
});
await desk.close();

// ---------------------------------------------------------------- phone
console.log('Phone (390 wide)');
const phone = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: engine !== pw.firefox, hasTouch: true });
for (const p of MAIN.concat(['/events/' + sample.slug + '/'])) {
  await check(p + ' fits the screen (nothing runs off the side)', async () => {
    const { page } = await open(phone, p);
    if (engine === pw.chromium) {   // (Playwright's phone-sized WebKit settles its screen width a moment after loading, so only Chrome is asked this early)
      await page.waitForTimeout(150);
      const early = await page.evaluate(() => document.scrollingElement.scrollWidth - window.innerWidth);
      assert.ok(early <= 1, 'while photos are still arriving the page is ' + early + 'px wider than the screen');
    }
    await page.waitForTimeout(1300);   // and again once the opening motion has finished
    const over = await page.evaluate(() => document.scrollingElement.scrollWidth - window.innerWidth);
    assert.ok(over <= 1, 'page is ' + over + 'px wider than the screen');
    await page.close();
  });
}
await check('phone menu opens and lists About, Events, Volunteer, Contact and Donate', async () => {
  const { page } = await open(phone, '/');
  await page.locator('.menu-btn').click();
  const m = page.locator('.mobile-menu'); await m.waitFor({ state: 'visible' });
  const t = await m.innerText();
  for (const w of ['About', 'Events', 'Volunteer', 'Contact', 'Donate']) assert.ok(new RegExp(w, 'i').test(t), 'menu has ' + w);
  await page.close();
});
await check('buttons are big enough to tap (44 px) on the home page', async () => {
  const { page } = await open(phone, '/');
  await page.waitForTimeout(1600);   // buttons rise into place as the page opens: measure them at rest
  const small = await page.evaluate(() => [...document.querySelectorAll('.hero-btns a, .menu-btn, .search-btn, .ev-btns a')].filter((e) => { const r = e.getBoundingClientRect(); return r.width && (r.height < 40 || r.width < 40); }).map((e) => (e.textContent.trim().slice(0, 20) || e.className) + ' ' + Math.round(e.getBoundingClientRect().width) + 'x' + Math.round(e.getBoundingClientRect().height)));
  assert.equal(small.join(' | '), '');
  await page.close();
});
await phone.close();
await browser.close(); server.close();
console.log('\n' + passed + ' passed, ' + failed.length + ' failed' + (failed.length ? ':\n - ' + failed.join('\n - ') : ''));
process.exit(failed.length ? 1 : 0);
