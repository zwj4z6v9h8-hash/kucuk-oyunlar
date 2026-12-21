// Renders the Etsy listing images (3000x2250 px, 4:3). Usage: node build/build-etsy-images.js
const { chromium } = require('playwright');
const path = require('path'); const fs = require('fs');
const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'etsy', 'images'); fs.mkdirSync(OUT, { recursive: true });
const names = { s1: '01-hero', s2: '02-whats-inside', s3: '03-word-for-word', s4: '04-comebacks', s5: '05-savings-tracker', s6: '06-how-it-works', s7: '07-formats' };
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1500, height: 1125 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.join(ROOT, 'src', 'etsy-images.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  for (const [id, name] of Object.entries(names)) {
    await p.locator('#' + id).screenshot({ path: path.join(OUT, name + '.png') });
    console.log('wrote etsy/images/' + name + '.png');
  }
  await b.close();
})();
