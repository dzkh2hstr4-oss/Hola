// Generates static/og-image.png (1200x630) and static/apple-touch-icon.png (180x180) with Playwright.
// Run once after brand changes: node scripts/make-images.cjs
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');
const root = path.join(__dirname, '..');
const font = (f) => 'data:font/woff2;base64,' + fs.readFileSync(path.join(root, 'src/assets/fonts', f)).toString('base64');
const mark = fs.readFileSync(path.join(root, 'src/assets/img/logo-mark.svg'), 'utf8');

const css = `@font-face{font-family:SG;src:url(${font('space-grotesk.woff2')})}@font-face{font-family:IN;src:url(${font('inter.woff2')})}
*{margin:0;box-sizing:border-box}body{background:#111827}`;

const og = `<style>${css}
.c{width:1200px;height:630px;position:relative;overflow:hidden;background:#0b1120;color:#F8FAFC;font-family:IN;padding:80px}
.o1{position:absolute;width:620px;height:620px;border-radius:50%;background:#6366F1;filter:blur(110px);opacity:.55;top:-260px;right:-160px}
.o2{position:absolute;width:480px;height:480px;border-radius:50%;background:#22D3EE;filter:blur(110px);opacity:.28;bottom:-300px;left:-120px}
.g{position:absolute;inset:0;background-image:linear-gradient(rgba(165,180,252,.12) 1px,transparent 1px),linear-gradient(90deg,rgba(165,180,252,.12) 1px,transparent 1px);background-size:60px 60px}
.r{position:relative;display:flex;flex-direction:column;height:100%}
.m{width:96px;height:96px}
h1{font-family:SG;font-size:112px;letter-spacing:4px;line-height:1;margin-top:48px}
h1 b{background:linear-gradient(120deg,#6366F1,#22D3EE);-webkit-background-clip:text;color:transparent}
p{font-family:SG;font-size:46px;margin-top:22px;background:linear-gradient(120deg,#A5B4FC,#22D3EE);-webkit-background-clip:text;color:transparent;font-weight:600}
small{margin-top:auto;font-size:26px;color:#A5B4FC;letter-spacing:.5px}
</style><div class="c"><div class="o1"></div><div class="o2"></div><div class="g"></div>
<div class="r"><div class="m">${mark}</div><h1>NEXORA <b>AI</b></h1><p>Work smarter. Grow faster.</p><small>Digital systems for modern businesses · NEXORA GROWTH KIT</small></div></div>`;

const icon = `<style>${css}body{width:180px;height:180px}svg{width:180px;height:180px}</style>${mark.replace('rx="16"', 'rx="0"')}`;

(async () => {
  const b = await chromium.launch();
  let p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.setContent(og); await p.waitForTimeout(300);
  await p.screenshot({ path: path.join(root, 'static/og-image.png') });
  p = await b.newPage({ viewport: { width: 180, height: 180 } });
  await p.setContent(icon);
  await p.screenshot({ path: path.join(root, 'static/apple-touch-icon.png') });
  await b.close();
  console.log('✔ og-image.png and apple-touch-icon.png');
})();
