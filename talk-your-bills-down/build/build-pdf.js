// Builds the playbook PDF in US Letter and A4, and checks every page for overflow.
// Usage: node build/build-pdf.js
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const ROOT = path.resolve(__dirname, '..');
const SRC = 'file://' + path.join(ROOT, 'src', 'playbook.html');
const OUT = path.join(ROOT, 'product');

const SIZES = [
  { name: 'US-Letter', format: 'Letter', w: '8.5in', h: '11in' },
  { name: 'A4', format: 'A4', w: '210mm', h: '297mm' },
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  let failures = 0;
  for (const s of SIZES) {
    const page = await browser.newPage();
    await page.goto(SRC, { waitUntil: 'networkidle' });
    await page.addStyleTag({ content: `:root{--page-w:${s.w};--page-h:${s.h};} html,body{background:#fff} .page{margin:0!important;box-shadow:none!important}` });
    await page.evaluate(() => document.fonts.ready);

    // Overflow test: content must stay above the footer and inside the page.
    const problems = await page.evaluate(() => {
      const out = [];
      document.querySelectorAll('.page').forEach((p, i) => {
        const pr = p.getBoundingClientRect();
        const footer = p.querySelector('.page-footer');
        const limit = footer ? footer.getBoundingClientRect().top - 2 : pr.bottom;
        let maxBottom = 0, worst = null;
        p.querySelectorAll('*').forEach(el => {
          if (el.closest('.page-footer') || el.classList.contains('page-footer')) return;
          const r = el.getBoundingClientRect();
          if (r.height === 0) return;
          if (r.bottom > maxBottom) { maxBottom = r.bottom; worst = el; }
          if (r.right > pr.right + 1) out.push({ page: i + 1, id: p.id, issue: 'horizontal overflow', el: el.tagName + '.' + el.className });
        });
        if (maxBottom > limit) out.push({ page: i + 1, id: p.id, issue: `content ${Math.round(maxBottom - limit)}px past footer`, el: worst && (worst.tagName + '.' + worst.className + ' ' + (worst.textContent || '').slice(0, 40)) });
      });
      // unresolved refs
      document.querySelectorAll('[data-target]').forEach(el => { if (el.textContent === '??') out.push({ issue: 'broken ref ' + el.dataset.target }); });
      return out;
    });
    const n = await page.evaluate(() => document.querySelectorAll('.page').length);
    if (problems.length) { failures += problems.length; console.log(`[${s.name}] PROBLEMS:`); problems.forEach(p => console.log('  ', JSON.stringify(p))); }
    else console.log(`[${s.name}] ${n} pages, no overflow, all cross-references resolved`);

    const file = path.join(OUT, `Talk-Your-Bills-Down-Playbook-${s.name}.pdf`);
    await page.pdf({ path: file, format: s.format, printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
    console.log('  wrote', path.relative(ROOT, file));
    await page.close();
  }
  await browser.close();
  process.exit(failures ? 1 : 0);
})();
