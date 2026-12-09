// Render HTML files to PDF with Playwright/Chromium: node render_pdf.cjs in.html out.pdf [in2.html out2.pdf ...]
const path = require('path');
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { console.error('Playwright not installed: npm i -D playwright && npx playwright install chromium'); process.exit(1); }
(async () => {
  const args = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  for (let i = 0; i < args.length; i += 2) {
    await page.goto('file://' + path.resolve(args[i]), { waitUntil: 'load' });
    await page.pdf({ path: args[i + 1], format: 'A4', printBackground: true, margin: { top: '16mm', bottom: '16mm', left: '14mm', right: '14mm' } });
    console.log('  PDF →', path.basename(args[i + 1]));
  }
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
