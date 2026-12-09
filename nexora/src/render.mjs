// Shared rendering helpers: layout, header, footer, components.
// Pure functions that return HTML strings (no dependencies).

export const ROUTES = {
  home: '',
  products: 'products/',
  growthKit: 'products/growth-kit/',
  about: 'about/',
  contact: 'contact/',
  faq: 'faq/',
  privacy: 'privacy/',
  terms: 'terms/',
  refunds: 'refunds/',
  thanks: 'thanks/',
};

export const url = (lang, key) => {
  if (!(key in ROUTES)) throw new Error(`Unknown route: ${key}`);
  return `/${lang}/${ROUTES[key]}`;
};

export const demoFile = (lang) => `/downloads/nexora-growth-kit-demo-${lang}.xlsx`;

const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ESC[c]);

export const fill = (str, vars) => String(str).replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m));

const ASSET_VERSION = Date.now().toString(36);

export const logoSvg = (id = 'lg') => `<svg class="logo-mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false"><defs><linearGradient id="${id}" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#6366F1"/><stop offset="1" stop-color="#22D3EE"/></linearGradient></defs><rect width="64" height="64" rx="16" fill="#111827"/><rect x="1" y="1" width="62" height="62" rx="15" fill="none" stroke="#A5B4FC" stroke-opacity=".18" stroke-width="2"/><path d="M19 46V18l26 28V18" fill="none" stroke="url(#${id})" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><circle cx="45" cy="18" r="5.5" fill="#22D3EE"/><circle cx="45" cy="18" r="2.2" fill="#F8FAFC"/></svg>`;

const icon = {
  check: '<svg viewBox="0 0 24 24" aria-hidden="true" class="ic"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  x: '<svg viewBox="0 0 24 24" aria-hidden="true" class="ic"><path d="M7 7l10 10M17 7L7 17" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
  arrow: '<svg viewBox="0 0 24 24" aria-hidden="true" class="ic"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  download: '<svg viewBox="0 0 24 24" aria-hidden="true" class="ic"><path d="M12 4v11M7 10l5 5 5-5M5 20h14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  lock: '<svg viewBox="0 0 24 24" aria-hidden="true" class="ic"><rect x="5" y="11" width="14" height="9" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8 11V8a4 4 0 018 0v3" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
  globe: '<svg viewBox="0 0 24 24" aria-hidden="true" class="ic"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3 12h18M12 3c2.8 3 2.8 15 0 18M12 3c-2.8 3-2.8 15 0 18" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
  menu: '<svg viewBox="0 0 24 24" aria-hidden="true" class="ic"><path d="M4 7h16M4 12h16M4 17h16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
};
export { icon };

// ---------- Layout ----------
export function layout({ cfg, t, lang, routeKey, title, description, body, jsonLd = [], noindex = false, altLang = true }) {
  const other = lang === 'es' ? 'en' : 'es';
  const path = routeKey ? url(lang, routeKey) : '/404.html';
  const canonical = cfg.siteUrl + path;
  const alternates = routeKey && altLang
    ? cfg.languages.map((l) => `<link rel="alternate" hreflang="${l}" href="${cfg.siteUrl}${url(l, routeKey)}">`).join('\n  ') +
      `\n  <link rel="alternate" hreflang="x-default" href="${cfg.siteUrl}${url(cfg.defaultLanguage, routeKey)}">`
    : '';
  const analytics = cfg.analytics.domain && cfg.analytics.scriptUrl
    ? `<script defer data-domain="${esc(cfg.analytics.domain)}" src="${esc(cfg.analytics.scriptUrl)}"></script>`
    : '';
  const ld = jsonLd.map((o) => `<script type="application/ld+json">${JSON.stringify(o).replace(/</g, '\\u003c')}</script>`).join('\n  ');

  return `<!DOCTYPE html>
<html lang="${lang}" class="no-js">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${esc(title)}</title>
  <meta name="description" content="${esc(description)}">
  ${noindex ? '<meta name="robots" content="noindex">' : ''}
  <link rel="canonical" href="${canonical}">
  ${alternates}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="NEXORA AI">
  <meta property="og:title" content="${esc(title)}">
  <meta property="og:description" content="${esc(description)}">
  <meta property="og:url" content="${canonical}">
  <meta property="og:image" content="${cfg.siteUrl}/og-image.png">
  <meta property="og:locale" content="${t.meta.locale}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#111827">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <link rel="preload" href="/assets/fonts/space-grotesk.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/css/main.css?v=${ASSET_VERSION}">
  <script>document.documentElement.classList.replace('no-js','js');</script>
  <script defer src="/assets/js/main.js?v=${ASSET_VERSION}"></script>
  ${analytics}
  ${ld}
</head>
<body>
  <a class="skip" href="#main">${esc(t.nav.skip)}</a>
  ${header({ t, lang, other, routeKey })}
  <main id="main" tabindex="-1">
${body}
  </main>
  ${footer({ cfg, t, lang })}
</body>
</html>
`;
}

function header({ t, lang, other, routeKey }) {
  const items = [
    ['products', t.nav.products],
    ['growthKit', t.nav.growthKit],
    ['about', t.nav.about],
    ['faq', t.nav.faq],
    ['contact', t.nav.contact],
  ];
  const isActive = (k) => routeKey === k || (k === 'products' && routeKey === 'products');
  const switchHref = routeKey ? url(other, routeKey) : `/${other}/`;
  return `<header class="site-header" data-header>
    <div class="container header-inner">
      <a class="brand" href="${url(lang, 'home')}" aria-label="NEXORA AI — ${esc(t.nav.home)}">${logoSvg('lg-h')}<span class="brand-name">NEXORA <b>AI</b></span></a>
      <nav class="nav" id="site-nav" aria-label="${esc(t.nav.mainNav)}" data-nav>
        <ul class="nav-list">
          ${items.map(([k, label]) => `<li><a href="${url(lang, k)}"${isActive(k) ? ' aria-current="page"' : ''}>${esc(label)}</a></li>`).join('\n          ')}
        </ul>
        <a class="btn btn-primary btn-sm nav-cta" href="${url(lang, 'growthKit')}">${esc(t.nav.cta)}</a>
      </nav>
      <div class="header-actions">
        <a class="lang-switch" href="${switchHref}" hreflang="${other}" lang="${other}" data-lang-switch="${other}" aria-label="${esc(t.nav.switchLang)}">${icon.globe}<span>${other.toUpperCase()}</span></a>
        <button class="menu-toggle" type="button" aria-controls="site-nav" aria-expanded="false" data-menu-toggle data-label-open="${esc(t.nav.menu)}" data-label-close="${esc(t.nav.close)}">${icon.menu}<span class="sr-only">${esc(t.nav.menu)}</span></button>
      </div>
    </div>
  </header>`;
}

function footer({ cfg, t, lang }) {
  const year = cfg.lastUpdated.slice(0, 4);
  return `<footer class="site-footer">
    <div class="container footer-grid">
      <div class="footer-brand">
        <a class="brand" href="${url(lang, 'home')}">${logoSvg('lg-f')}<span class="brand-name">NEXORA <b>AI</b></span></a>
        <p class="footer-slogan">Work smarter. Grow faster.</p>
        <p class="muted">${esc(t.footer.tagline)}</p>
      </div>
      <div>
        <h2 class="footer-title">${esc(t.footer.colProducts)}</h2>
        <ul>
          <li><a href="${url(lang, 'growthKit')}">NEXORA Growth Kit</a></li>
          <li><a href="${url(lang, 'products')}">${esc(t.nav.products)}</a></li>
          <li><a href="${demoFile(lang)}" download>${esc(t.footer.freeDemo)}</a></li>
        </ul>
      </div>
      <div>
        <h2 class="footer-title">${esc(t.footer.colCompany)}</h2>
        <ul>
          <li><a href="${url(lang, 'about')}">${esc(t.nav.about)}</a></li>
          <li><a href="${url(lang, 'faq')}">${esc(t.nav.faq)}</a></li>
          <li><a href="${url(lang, 'contact')}">${esc(t.nav.contact)}</a></li>
        </ul>
      </div>
      <div>
        <h2 class="footer-title">${esc(t.footer.colLegal)}</h2>
        <ul>
          <li><a href="${url(lang, 'privacy')}">${esc(t.footer.privacy)}</a></li>
          <li><a href="${url(lang, 'terms')}">${esc(t.footer.terms)}</a></li>
          <li><a href="${url(lang, 'refunds')}">${esc(t.footer.refunds)}</a></li>
        </ul>
      </div>
    </div>
    <div class="container footer-bottom">
      <p>© ${year} NEXORA AI. ${esc(t.footer.rights)} ${esc(t.footer.madeWith)}</p>
      <p class="muted small">${esc(t.footer.aiNote)}</p>
    </div>
  </footer>`;
}

// ---------- Components ----------
export const sectionHead = ({ kicker, title, text, center = false, h = 'h2' }) => `
      <div class="section-head${center ? ' center' : ''} reveal">
        ${kicker ? `<p class="kicker">${esc(kicker)}</p>` : ''}
        <${h}>${esc(title)}</${h}>
        ${text ? `<p class="lead">${esc(text)}</p>` : ''}
      </div>`;

export function buyBlock({ cfg, t, lang, compact = false }) {
  const price = cfg.prices.growthKit;
  if (cfg.checkout.growthKit) {
    return `<div class="buy-block">
        <a class="btn btn-primary btn-lg" href="${esc(cfg.checkout.growthKit)}" rel="noopener" data-checkout="growth-kit">${esc(t.common.buy)} · ${price} €</a>
        ${compact ? '' : `<p class="small muted buy-note">${icon.lock} ${esc(t.common.secureCheckout)}</p>`}
      </div>`;
  }
  return `<div class="buy-block">
        <a class="btn btn-primary btn-lg" href="${url(lang, 'growthKit')}#waitlist" data-checkout-pending>${esc(t.common.notifyMe)}</a>
        ${compact ? '' : `<p class="small muted buy-note">${esc(t.common.checkoutNotReady)}</p>`}
      </div>`;
}

export function waitlistForm({ t, lang, id = 'waitlist' }) {
  const f = t.forms;
  const consent = fill(f.consentWaitlist, { privacy: url(lang, 'privacy') });
  return `<section class="section" id="${id}" aria-labelledby="${id}-title">
      <div class="container narrow">
        <div class="card form-card reveal">
          <h2 id="${id}-title">${esc(f.waitlistTitle)}</h2>
          <p class="muted">${esc(f.waitlistText)}</p>
          <form name="waitlist" method="POST" action="${url(lang, 'thanks')}" data-netlify="true" netlify-honeypot="bot-field" class="form" data-validate novalidate>
            <input type="hidden" name="form-name" value="waitlist">
            <input type="hidden" name="language" value="${lang}">
            <p class="hp" aria-hidden="true"><label>Leave empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
            <div class="form-row two">
              <div class="field">
                <label for="${id}-email">${esc(f.email)} <span class="req">(${esc(f.required)})</span></label>
                <input id="${id}-email" name="email" type="email" autocomplete="email" required maxlength="160">
              </div>
              <div class="field">
                <label for="${id}-business">${esc(f.business)}</label>
                <input id="${id}-business" name="business" type="text" maxlength="120" placeholder="${esc(f.businessPlaceholder)}">
              </div>
            </div>
            <fieldset class="field checks">
              <legend>${esc(f.interest)}</legend>
              ${f.interests.map((it, i) => `<label class="check"><input type="checkbox" name="interest" value="${esc(it)}"${i === 0 ? ' checked' : ''}> <span>${esc(it)}</span></label>`).join('\n              ')}
            </fieldset>
            <label class="check consent"><input type="checkbox" name="consent" value="yes" required> <span>${consent}</span></label>
            <p class="form-error" role="alert" hidden>${esc(f.errorRequired)}</p>
            <button class="btn btn-primary" type="submit">${esc(f.sendWaitlist)}</button>
            <p class="small muted">${esc(f.privacyShort)}</p>
          </form>
        </div>
      </div>
    </section>`;
}

export function contactForm({ t, lang }) {
  const f = t.forms;
  const consent = fill(f.consentContact, { privacy: url(lang, 'privacy') });
  return `<form name="contact" method="POST" action="${url(lang, 'thanks')}" data-netlify="true" netlify-honeypot="bot-field" class="form" data-validate novalidate>
            <input type="hidden" name="form-name" value="contact">
            <input type="hidden" name="language" value="${lang}">
            <p class="hp" aria-hidden="true"><label>Leave empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
            <div class="form-row two">
              <div class="field">
                <label for="c-name">${esc(f.name)} <span class="req">(${esc(f.required)})</span></label>
                <input id="c-name" name="name" type="text" autocomplete="name" required maxlength="120">
              </div>
              <div class="field">
                <label for="c-email">${esc(f.email)} <span class="req">(${esc(f.required)})</span></label>
                <input id="c-email" name="email" type="email" autocomplete="email" required maxlength="160">
              </div>
            </div>
            <div class="field">
              <label for="c-topic">${esc(f.topic)}</label>
              <select id="c-topic" name="topic">
                ${f.topics.map((x) => `<option>${esc(x)}</option>`).join('')}
              </select>
            </div>
            <div class="field">
              <label for="c-message">${esc(f.message)} <span class="req">(${esc(f.required)})</span></label>
              <textarea id="c-message" name="message" rows="6" required maxlength="4000"></textarea>
            </div>
            <label class="check consent"><input type="checkbox" name="consent" value="yes" required> <span>${consent}</span></label>
            <p class="form-error" role="alert" hidden>${esc(f.errorRequired)}</p>
            <button class="btn btn-primary" type="submit">${esc(f.sendContact)}</button>
          </form>`;
}

// ---------- Module demos ----------
const statusClass = (i) => ['s-new', 's-contacted', 's-proposal', 's-won', 's-draft'][i] ?? 's-new';

function table(cols, rows, extra = () => '') {
  return `<div class="table-wrap"><table class="demo-table">
          <thead><tr>${cols.map((c) => `<th scope="col">${esc(c)}</th>`).join('')}</tr></thead>
          <tbody>${rows.map((r) => `<tr${extra(r)}>${r.map((c) => `<td>${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody>
        </table></div>`;
}

function fields(list) {
  return `<dl class="demo-fields">${list.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>`;
}

export function moduleDemo(m, t) {
  const d = m.demo;
  let inner = '';
  switch (m.id) {
    case 'content': {
      inner = table(d.columns, d.rows).replace(/<td>(Publicado|Published|Programado|Scheduled|Borrador|Draft)<\/td>/g, (_, s) => {
        const cls = /Publi/.test(s) ? 's-won' : /Progr|Sched/.test(s) ? 's-proposal' : 's-draft';
        return `<td><span class="pill ${cls}">${s}</span></td>`;
      });
      break;
    }
    case 'campaign':
    case 'offer':
      inner = fields(d.fields);
      break;
    case 'leads': {
      const filters = `<div class="filters" role="group" aria-label="${esc(d.filterLabel)}">
          <button type="button" class="chip" aria-pressed="true" data-filter="*">${esc(d.all)}</button>
          ${d.statuses.map((s) => `<button type="button" class="chip" aria-pressed="false" data-filter="${esc(s)}">${esc(s)}</button>`).join('')}
        </div>`;
      const rows = d.rows.map((r) => {
        const i = d.statuses.indexOf(r[2]);
        return `<tr data-status="${esc(r[2])}">${r.map((c, ci) => `<td>${ci === 2 ? `<span class="pill ${statusClass(i)}">${esc(c)}</span>` : esc(c)}</td>`).join('')}</tr>`;
      }).join('');
      inner = `${filters}<div class="table-wrap"><table class="demo-table" data-lead-table>
          <thead><tr>${d.columns.map((c) => `<th scope="col">${esc(c)}</th>`).join('')}</tr></thead>
          <tbody>${rows}</tbody></table></div>`;
      break;
    }
    case 'comms':
      inner = `<div class="mail"><p class="mail-subject">${esc(d.subject)}</p><pre class="mail-body">${esc(d.body)}</pre></div>`;
      break;
    case 'dashboard': {
      const max = Math.max(...d.values);
      inner = `<div class="kpis">${d.kpis.map(([k, v]) => `<div class="kpi"><span class="kpi-v">${esc(v)}</span><span class="kpi-k">${esc(k)}</span></div>`).join('')}</div>
        <figure class="bars" aria-label="${esc(d.chartLabel)}: ${d.weeks.map((w, i) => `${w} ${d.values[i]}`).join(', ')}">
          <figcaption class="small muted">${esc(d.chartLabel)}</figcaption>
          <div class="bars-row" aria-hidden="true">${d.values.map((v, i) => `<div class="bar"><span style="--h:${Math.round((v / max) * 100)}%"><em>${v}</em></span><small>${esc(d.weeks[i])}</small></div>`).join('')}</div>
        </figure>`;
      break;
    }
    default:
      throw new Error(`No demo renderer for module ${m.id}`);
  }
  return `<div class="demo-window">
        <div class="demo-bar"><span></span><span></span><span></span><p>${esc(d.title)}</p><em class="fict">${esc(t.common.fictional)}</em></div>
        <div class="demo-body">${inner}</div>
      </div>`;
}

export function moduleTabs(t) {
  const mods = t.moduleDemos;
  return `<div class="tabs" data-tabs>
        <div class="tablist" role="tablist" aria-label="${esc(t.home.modules.tablistLabel)}">
          ${mods.map((m, i) => `<button type="button" role="tab" id="tab-${m.id}" aria-controls="panel-${m.id}" aria-selected="${i === 0}" tabindex="${i === 0 ? 0 : -1}"><span class="tab-num">${m.num}</span><span>${esc(m.name)}</span></button>`).join('\n          ')}
        </div>
        ${mods.map((m) => `<div class="tabpanel" role="tabpanel" id="panel-${m.id}" aria-labelledby="tab-${m.id}" tabindex="0">
          <div class="tabpanel-grid">
            <div class="tabpanel-copy">
              <p class="kicker">${esc(t.common.module)} ${m.num}</p>
              <h3>${esc(m.name)}</h3>
              <p class="muted">${esc(m.short)}</p>
              <ul class="ticks">${m.features.map((f) => `<li>${icon.check}${esc(f)}</li>`).join('')}</ul>
            </div>
            ${moduleDemo(m, t)}
          </div>
        </div>`).join('\n        ')}
      </div>`;
}
