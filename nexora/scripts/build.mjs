// Static site generator for NEXORA AI. No dependencies: `node scripts/build.mjs`.
// Output: dist/ (ready for Netlify, Cloudflare Pages, GitHub Pages or any static host).
import { readFileSync, existsSync, rmSync, mkdirSync, writeFileSync, cpSync, readdirSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');

// Minimal .env loader (does not override real environment variables).
const envFile = join(ROOT, '.env');
if (existsSync(envFile)) {
  for (const line of readFileSync(envFile, 'utf8').split(/\r?\n/)) {
    const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/);
    if (m && process.env[m[1]] === undefined) process.env[m[1]] = m[2].replace(/^['"]|['"]$/g, '');
  }
}

const { default: cfg } = await import('../site.config.mjs');
const { ROUTES, url, layout } = await import('../src/render.mjs');
const { pages, notFoundBody, downloadBody } = await import('../src/pages.mjs');
const content = {
  es: (await import('../src/content/es.mjs')).default,
  en: (await import('../src/content/en.mjs')).default,
};

export const DIST = process.env.NEXORA_DIST || join(ROOT, 'dist');

rmSync(DIST, { recursive: true, force: true });
mkdirSync(DIST, { recursive: true });

const write = (rel, html) => {
  const file = join(DIST, rel);
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, html);
};

let count = 0;
for (const lang of cfg.languages) {
  const t = content[lang];
  for (const routeKey of Object.keys(ROUTES)) {
    const page = pages[routeKey];
    if (!page) throw new Error(`Missing page renderer for route "${routeKey}"`);
    const out = page({ cfg, t, lang });
    const html = layout({ cfg, t, lang, routeKey, ...out });
    write(join(url(lang, routeKey), 'index.html'), html);
    count++;
  }
}

// 404 (bilingual)
write('404.html', layout({
  cfg, t: content.es, lang: 'es', routeKey: null,
  title: `404 — ${content.es.notFound.heading} / ${content.en.notFound.heading}`,
  description: content.es.notFound.description,
  body: notFoundBody([{ t: content.es, lang: 'es' }, { t: content.en, lang: 'en' }]),
  noindex: true,
}));

// Root: language chooser + redirect (server-side redirect also configured in netlify.toml).
write('index.html', `<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>NEXORA AI — Work smarter. Grow faster.</title>
  <meta name="description" content="${content.en.meta.defaultDescription}">
  <link rel="canonical" href="${cfg.siteUrl}/${cfg.defaultLanguage}/">
  ${cfg.languages.map((l) => `<link rel="alternate" hreflang="${l}" href="${cfg.siteUrl}/${l}/">`).join('\n  ')}
  <link rel="alternate" hreflang="x-default" href="${cfg.siteUrl}/${cfg.defaultLanguage}/">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <meta name="theme-color" content="#111827">
  <style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#111827;color:#F8FAFC;font:16px/1.5 system-ui,sans-serif}a{color:#22D3EE;margin:0 .75rem;font-size:1.1rem}</style>
  <script>
    (function () {
      var saved = null;
      try { saved = localStorage.getItem('nexora-lang'); } catch (e) {}
      var nav = (navigator.languages && navigator.languages[0]) || navigator.language || 'es';
      var lang = saved || (/^es\\b/i.test(nav) ? 'es' : 'en');
      location.replace('/' + (lang === 'en' ? 'en' : 'es') + '/');
    })();
  </script>
</head>
<body>
  <main><p>NEXORA AI · <a href="/es/">Español</a> <a href="/en/">English</a></p></main>
</body>
</html>
`);

// Static files (fonts, css, js, images, downloads, headers, robots...)
cpSync(join(ROOT, 'src/assets'), join(DIST, 'assets'), { recursive: true });
cpSync(join(ROOT, 'static'), DIST, { recursive: true });

// Private post-purchase download page: only when DOWNLOAD_TOKEN is set and the kit ZIP has been built.
const DOWNLOAD_TOKEN = (process.env.DOWNLOAD_TOKEN || '').trim();
const KIT_ZIP = join(ROOT, 'product/dist/NEXORA-Growth-Kit-v1.0.zip');
const downloadDir = DOWNLOAD_TOKEN && /^[a-z0-9]{12,}$/.test(DOWNLOAD_TOKEN) && existsSync(KIT_ZIP) ? `descarga-${DOWNLOAD_TOKEN}` : '';
if (DOWNLOAD_TOKEN && !downloadDir) console.warn('! DOWNLOAD_TOKEN set but invalid (min 12 lowercase letters/digits) or kit ZIP missing (run npm run kit): download page skipped');
if (downloadDir) {
  cpSync(KIT_ZIP, join(DIST, downloadDir, 'NEXORA-Growth-Kit-v1.0.zip'));
  write(`${downloadDir}/index.html`, layout({
    cfg, t: content.es, lang: 'es', routeKey: null,
    title: 'NEXORA GROWTH KIT — Descarga / Download',
    description: 'Descarga privada del NEXORA GROWTH KIT tras la compra. Private download of the NEXORA GROWTH KIT after purchase.',
    body: downloadBody(`/${downloadDir}/NEXORA-Growth-Kit-v1.0.zip`),
    noindex: true,
  }));
}

// robots.txt + sitemap.xml
write('robots.txt', `User-agent: *\nAllow: /\nDisallow: /es/thanks/\nDisallow: /en/thanks/\n\nSitemap: ${cfg.siteUrl}/sitemap.xml\n`);
const sitemapRoutes = Object.keys(ROUTES).filter((k) => k !== 'thanks');
write('sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
${cfg.languages.flatMap((lang) => sitemapRoutes.map((k) => `  <url>
    <loc>${cfg.siteUrl}${url(lang, k)}</loc>
    <lastmod>${cfg.lastUpdated}</lastmod>
${cfg.languages.map((l) => `    <xhtml:link rel="alternate" hreflang="${l}" href="${cfg.siteUrl}${url(l, k)}"/>`).join('\n')}
  </url>`)).join('\n')}
</urlset>
`);

// Security headers for Netlify / Cloudflare Pages (_headers). Inline scripts are allowed by hash only.
const hashes = new Set();
const walk = (dir) => {
  for (const name of readdirSync(dir)) {
    const f = join(dir, name);
    if (statSync(f).isDirectory()) walk(f);
    else if (f.endsWith('.html')) {
      for (const m of readFileSync(f, 'utf8').matchAll(/<script>([\s\S]*?)<\/script>/g)) {
        hashes.add(`'sha256-${createHash('sha256').update(m[1]).digest('base64')}'`);
      }
    }
  }
};
walk(DIST);
let analyticsOrigin = '';
try { analyticsOrigin = cfg.analytics.scriptUrl ? new URL(cfg.analytics.scriptUrl).origin : ''; } catch { /* ignore */ }
const csp = [
  "default-src 'self'",
  `script-src 'self' ${[...hashes].join(' ')} ${analyticsOrigin}`.trim(),
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data:",
  "font-src 'self'",
  `connect-src 'self' ${analyticsOrigin}`.trim(),
  "form-action 'self'",
  "frame-ancestors 'none'",
  "base-uri 'self'",
  "object-src 'none'",
].join('; ');
write('_headers', `/*
  Content-Security-Policy: ${csp}
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()
  X-Frame-Options: DENY
  Strict-Transport-Security: max-age=31536000; includeSubDomains

/assets/*
  Cache-Control: public, max-age=31536000, immutable

/downloads/*
  Cache-Control: public, max-age=3600
${downloadDir ? `
/${downloadDir}/*
  X-Robots-Tag: noindex, nofollow
  Referrer-Policy: no-referrer
  Cache-Control: private, no-store
` : ''}`);

console.log(`✔ Built ${count} pages + 404 + root into ${DIST}`);
console.log(`  Checkout: ${cfg.checkout.growthKit ? 'CONNECTED' : 'not connected (waitlist mode)'} · Site URL: ${cfg.siteUrl}`);
