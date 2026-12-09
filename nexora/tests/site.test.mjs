// Basic tests for the NEXORA AI website. Run: npm test  (builds first, then node --test)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync, readdirSync, statSync, mkdtempSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { once } from 'node:events';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const DIST = join(ROOT, 'dist');
const es = (await import('../src/content/es.mjs')).default;
const en = (await import('../src/content/en.mjs')).default;
const { ROUTES } = await import('../src/render.mjs');

function build(env = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'nexora-'));
  execFileSync(process.execPath, [join(ROOT, 'scripts/build.mjs')], {
    env: { ...process.env, CHECKOUT_URL_GROWTH_KIT: '', ...env, NEXORA_DIST: dir }, stdio: 'pipe',
  });
  return dir;
}
const dist = build();
process.on('exit', () => rmSync(dist, { recursive: true, force: true }));

const htmlFiles = (dir) => readdirSync(dir).flatMap((n) => {
  const f = join(dir, n);
  return statSync(f).isDirectory() ? htmlFiles(f) : f.endsWith('.html') ? [f] : [];
});

function shape(v) {
  if (Array.isArray(v)) return v.map(shape);
  if (v && typeof v === 'object') return Object.fromEntries(Object.keys(v).sort().map((k) => [k, shape(v[k])]));
  return typeof v;
}

test('ES and EN content have identical structure', () => {
  assert.deepEqual(shape(es), shape(en));
});

test('every route is generated in both languages', () => {
  for (const lang of ['es', 'en']) {
    for (const r of Object.values(ROUTES)) {
      const file = join(dist, lang, r, 'index.html');
      assert.ok(existsSync(file), `missing ${file}`);
      const html = readFileSync(file, 'utf8');
      assert.match(html, new RegExp(`<html lang="${lang}"`));
    }
  }
  for (const f of ['index.html', '404.html', 'robots.txt', 'sitemap.xml', '_headers', 'favicon.svg', 'og-image.png', 'site.webmanifest']) {
    assert.ok(existsSync(join(dist, f)), `missing ${f}`);
  }
});

test('all internal links and assets resolve', () => {
  const broken = [];
  for (const file of htmlFiles(dist)) {
    const html = readFileSync(file, 'utf8');
    for (const [, url] of html.matchAll(/(?:href|src)="([^"]+)"/g)) {
      if (/^(https?:|mailto:|#|data:)/.test(url)) continue;
      const clean = url.split('#')[0].split('?')[0];
      if (!clean) continue;
      let target = join(dist, clean);
      if (clean.endsWith('/')) target = join(target, 'index.html');
      if (!existsSync(target)) broken.push(`${file.replace(dist, '')} → ${url}`);
    }
  }
  assert.deepEqual(broken, []);
});

test('in-page anchors (#waitlist) exist on their target pages', () => {
  for (const lang of ['es', 'en']) {
    for (const r of Object.values(ROUTES)) {
      const html = readFileSync(join(dist, lang, r, 'index.html'), 'utf8');
      for (const [, path, id] of html.matchAll(/href="([^"#]*)#([\w-]+)"/g)) {
        const target = path ? readFileSync(join(dist, path, 'index.html'), 'utf8') : html;
        assert.ok(target.includes(`id="${id}"`), `${lang}/${r}: #${id} not found on ${path || 'same page'}`);
      }
    }
  }
});

test('SEO metadata on every page', () => {
  for (const lang of ['es', 'en']) {
    for (const [key, r] of Object.entries(ROUTES)) {
      const html = readFileSync(join(dist, lang, r, 'index.html'), 'utf8');
      assert.match(html, /<title>[^<]{10,}<\/title>/, `${lang}/${key} title`);
      assert.match(html, /<meta name="description" content="[^"]{40,}"/, `${lang}/${key} description`);
      assert.match(html, /<link rel="canonical" href="https?:\/\/[^"]+"/);
      assert.match(html, /hreflang="es"/);
      assert.match(html, /hreflang="en"/);
      assert.match(html, /hreflang="x-default"/);
      assert.match(html, /property="og:image"/);
      assert.equal((html.match(/<h1[\s>]/g) || []).length, 1, `${lang}/${key} must have exactly one h1`);
    }
  }
  const sitemap = readFileSync(join(dist, 'sitemap.xml'), 'utf8');
  assert.equal((sitemap.match(/<loc>/g) || []).length, (Object.keys(ROUTES).length - 1) * 2);
});

test('forms: Netlify-ready, honeypot, explicit consent required, thanks page action', () => {
  for (const lang of ['es', 'en']) {
    const pages = [join(dist, lang, 'index.html'), join(dist, lang, 'contact/index.html')];
    for (const p of pages) {
      const html = readFileSync(p, 'utf8');
      const forms = [...html.matchAll(/<form[\s\S]*?<\/form>/g)].map((m) => m[0]);
      assert.ok(forms.length >= 1, `no form in ${p}`);
      for (const f of forms) {
        assert.match(f, /data-netlify="true"/);
        assert.match(f, /netlify-honeypot="bot-field"/);
        assert.match(f, /name="form-name"/);
        assert.match(f, new RegExp(`action="/${lang}/thanks/"`));
        assert.match(f, /<input type="checkbox" name="consent" value="yes" required>/);
        assert.doesNotMatch(f, /name="consent"[^>]*checked/, 'consent must not be pre-ticked');
        assert.doesNotMatch(f, /card|tarjeta|password/i, 'forms must not ask for card data or passwords');
      }
    }
  }
});

test('waitlist mode: no checkout link and no Offer schema when payment is not connected', () => {
  const html = readFileSync(join(dist, 'es/products/growth-kit/index.html'), 'utf8');
  assert.doesNotMatch(html, /data-checkout="growth-kit"/);
  assert.match(html, /data-checkout-pending/);
  assert.doesNotMatch(html, /"@type":"Offer"/);
});

test('checkout mode: buy button and Offer schema when CHECKOUT_URL_GROWTH_KIT is set', () => {
  const dir = build({ CHECKOUT_URL_GROWTH_KIT: 'https://checkout.example.test/buy/abc' });
  try {
    const html = readFileSync(join(dir, 'en/products/growth-kit/index.html'), 'utf8');
    assert.match(html, /href="https:\/\/checkout\.example\.test\/buy\/abc"[^>]*data-checkout="growth-kit"/);
    assert.match(html, /"@type":"Offer","price":"19","priceCurrency":"EUR"/);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('private download page: noindex, ZIP included, not in sitemap or robots', { skip: !existsSync(join(ROOT, 'product/dist/NEXORA-Growth-Kit-v1.0.zip')) && 'kit ZIP not built' }, () => {
  const dir = build({ DOWNLOAD_TOKEN: 'testtoken1234abcd' });
  try {
    const page = readFileSync(join(dir, 'descarga-testtoken1234abcd/index.html'), 'utf8');
    assert.match(page, /<meta name="robots" content="noindex">/);
    assert.match(page, /href="\/descarga-testtoken1234abcd\/NEXORA-Growth-Kit-v1\.0\.zip" download/);
    assert.ok(existsSync(join(dir, 'descarga-testtoken1234abcd/NEXORA-Growth-Kit-v1.0.zip')));
    for (const f of ['sitemap.xml', 'robots.txt']) assert.ok(!readFileSync(join(dir, f), 'utf8').includes('descarga-'), f);
    assert.match(readFileSync(join(dir, '_headers'), 'utf8'), /\/descarga-testtoken1234abcd\/\*\n  X-Robots-Tag: noindex/);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('honest marketing: no countdowns, testimonials or income guarantees in the site copy', () => {
  const text = JSON.stringify([es, en]).toLowerCase();
  for (const bad of ['últimas unidades', 'only today', 'solo hoy', 'garantizamos ingresos', 'guaranteed income', '★★★★★']) {
    assert.ok(!text.includes(bad), `forbidden phrase: ${bad}`);
  }
});

test('CSP allows every inline script by hash', async () => {
  const { createHash } = await import('node:crypto');
  const headers = readFileSync(join(dist, '_headers'), 'utf8');
  for (const file of htmlFiles(dist)) {
    for (const [, body] of readFileSync(file, 'utf8').matchAll(/<script>([\s\S]*?)<\/script>/g)) {
      const h = createHash('sha256').update(body).digest('base64');
      assert.ok(headers.includes(`'sha256-${h}'`), `inline script in ${file} not in CSP`);
    }
  }
});

test('free demo downloads exist and are real xlsx files', () => {
  for (const lang of ['es', 'en']) {
    const f = join(dist, 'downloads', `nexora-growth-kit-demo-${lang}.xlsx`);
    assert.ok(existsSync(f), `missing ${f}`);
    assert.equal(readFileSync(f).subarray(0, 2).toString(), 'PK');
  }
});

test('local server: pages 200, unknown 404, form POST redirects', async () => {
  const { createApp } = await import('../scripts/serve.mjs');
  const server = createApp(dist).listen(0);
  await once(server, 'listening');
  const base = `http://127.0.0.1:${server.address().port}`;
  try {
    assert.equal((await fetch(`${base}/es/`)).status, 200);
    assert.equal((await fetch(`${base}/en/products/growth-kit/`)).status, 200);
    const nf = await fetch(`${base}/does-not-exist/`);
    assert.equal(nf.status, 404);
    assert.match(await nf.text(), /404/);
    const post = await fetch(`${base}/es/thanks/`, { method: 'POST', body: 'form-name=contact&email=a%40b.c', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, redirect: 'manual' });
    assert.equal(post.status, 303);
    assert.equal((await fetch(`${base}/../../etc/passwd`)).status, 404);
  } finally { server.close(); }
});
