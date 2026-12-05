// Open every country report in the real page and record what loads.
// node check_site.js http://localhost:8000/ OUTDIR [vendorDir]
// vendorDir (optional) serves d3 and topojson-client locally when the CDNs are unreachable.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const [, , base, outDir, vendor] = process.argv;
fs.mkdirSync(outDir, { recursive: true });
const slug = c => c.normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/'/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

(async () => {
  const browser = await chromium.launch();
  const results = [];
  for (const vp of [{ name: 'desktop', width: 1280, height: 900 }, { name: 'narrow', width: 390, height: 844 }]) {
    const ctx = await browser.newContext({ viewport: { width: vp.width, height: vp.height }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    if (vendor) {
      await page.route(/cdnjs\.cloudflare\.com\/ajax\/libs\/d3\/7\.9\.0\/d3\.min\.js/, r => r.fulfill({ path: path.join(vendor, 'd3-7.9.0/dist/d3.min.js'), contentType: 'text/javascript' }));
      await page.route(/topojson-client@3\.1\.0/, r => r.fulfill({ path: path.join(vendor, 'topojson-client-3.1.0/dist/topojson-client.min.js'), contentType: 'text/javascript' }));
      await page.route(/world-atlas@2\.0\.2\/countries-50m\.json/, r => r.fulfill({ path: path.join(vendor, 'world-atlas-2.0.2/countries-50m.json'), contentType: 'application/json' }));
    }
    const errors = [];
    page.on('pageerror', e => errors.push(String(e)));
    await page.goto(base, { waitUntil: 'load' });
    await page.waitForFunction(() => document.querySelector('#country-picker').options.length > 40, null, { timeout: 30000 });
    const assets = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'data', 'assets.json'))).assets;
    const countries = [...new Set(assets.map(a => a.country))].sort();
    const singapore = await page.evaluate(() => !!document.querySelector('.country-target[aria-label="Open Singapore country report"]'));
    for (const c of countries) {
      const r = { country: c, viewport: vp.name };
      await page.selectOption('#country-picker', c);
      await page.waitForSelector('#country-detail[open] .figure-frame', { timeout: 10000 });
      await page.waitForFunction(() => { const i = document.querySelector('#country-detail .figure-frame img'); return !i || (i.complete && i.naturalWidth > 0); }, null, { timeout: 20000 }).catch(() => {});
      Object.assign(r, await page.evaluate(name => {
        const img = document.querySelector('#country-detail .figure-frame img');
        const badge = document.querySelector('#country-detail .render-badge');
        const box = img ? img.getBoundingClientRect() : null;
        return {
          title: document.querySelector('#country-title').textContent,
          src: img ? img.getAttribute('src') : null, natural: img ? [img.naturalWidth, img.naturalHeight] : null,
          shownSize: box ? [Math.round(box.width), Math.round(box.height)] : null,
          badge: badge ? badge.textContent : null,
          reportItems: document.querySelectorAll('#country-detail-body details').length,
          reportHeading: (document.querySelector('#country-detail-body h3') || {}).textContent || '',
          caption: (document.querySelector('#country-detail figcaption') || {}).textContent || '',
        };
      }, c));
      r.expectedSrc = `art/dioramas/${slug(c)}.webp`;
      r.expectedItems = assets.filter(a => a.country === c).length;
      const fig = await page.$('#country-detail figure');
      await fig.screenshot({ path: path.join(outDir, `${slug(c)}-${vp.name}.png`) });
      // mapped terrain toggle
      const toggle = await page.$('#country-detail figcaption button');
      if (toggle) {
        await toggle.click();
        await page.waitForTimeout(400);
        r.mappedView = await page.evaluate(() => !!document.querySelector('#country-detail .figure-frame canvas'));
        if (vp.name === 'desktop') await fig.screenshot({ path: path.join(outDir, `${slug(c)}-mapped.png`) });
        await toggle.click();
        r.backToMiniature = await page.evaluate(() => !!document.querySelector('#country-detail .figure-frame img'));
      }
      await page.click('#country-detail header button');
      r.closed = await page.evaluate(() => !document.querySelector('#country-detail').open);
      results.push(r);
    }
    results.push({ viewport: vp.name, singaporeLabel: singapore, pageErrors: errors });
    await ctx.close();
  }
  await browser.close();
  fs.writeFileSync(path.join(outDir, 'results.json'), JSON.stringify(results, null, 1));
  const bad = results.filter(r => r.country && (r.src !== r.expectedSrc || !r.natural || !r.natural[0] || r.reportItems !== r.expectedItems || !r.mappedView || !r.backToMiniature || !r.closed));
  console.log(results.filter(r => r.country).length, 'checks,', bad.length, 'problems');
  for (const b of bad) console.log(JSON.stringify(b));
  console.log(JSON.stringify(results.filter(r => !r.country)));
})();
