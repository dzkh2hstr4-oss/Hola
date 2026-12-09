// Page definitions. Each page returns { title, description, body, jsonLd? }.
import {
  url, esc, fill, icon, demoFile, logoSvg, sectionHead, buyBlock, waitlistForm, contactForm, moduleTabs,
} from './render.mjs';

const orgLd = (cfg) => ({
  '@context': 'https://schema.org',
  '@type': 'Organization',
  name: 'NEXORA AI',
  url: cfg.siteUrl,
  logo: `${cfg.siteUrl}/assets/img/logo-mark.svg`,
  slogan: 'Work smarter. Grow faster.',
  email: cfg.contactEmail,
});

export const pages = {
  home({ cfg, t, lang }) {
    const h = t.home;
    const body = `
    <section class="hero" aria-labelledby="hero-title">
      <div class="hero-bg" aria-hidden="true"><div class="orb orb-a"></div><div class="orb orb-b"></div><div class="grid-lines"></div></div>
      <div class="container hero-grid">
        <div class="hero-copy">
          <p class="eyebrow reveal">${esc(h.hero.eyebrow)}</p>
          <h1 id="hero-title" class="reveal"><span class="hero-brand">${esc(h.hero.brand)}</span><span class="hero-slogan gradient-text">${esc(h.hero.slogan)}</span></h1>
          <p class="hero-text reveal">${esc(h.hero.text)}</p>
          <div class="hero-ctas reveal">
            <a class="btn btn-primary btn-lg" href="${url(lang, 'products')}">${esc(h.hero.ctaPrimary)} ${icon.arrow}</a>
            <a class="btn btn-ghost btn-lg" href="${url(lang, 'growthKit')}">${esc(h.hero.ctaSecondary)}</a>
          </div>
          <ul class="hero-badges reveal">${h.hero.badges.map((b) => `<li>${icon.check}${esc(b)}</li>`).join('')}</ul>
        </div>
        <div class="hero-visual reveal" aria-hidden="true">
          <div class="hv-card hv-main">
            <div class="hv-top">${logoSvg('lg-hv')}<div><strong>Growth Dashboard</strong><small>${esc(t.common.fictional)}</small></div></div>
            <div class="hv-kpis">${t.moduleDemos[5].demo.kpis.slice(0, 3).map(([k, v]) => `<div><b>${esc(v)}</b><span>${esc(k)}</span></div>`).join('')}</div>
            <div class="hv-chart">${[38, 52, 46, 64, 58, 76, 70, 88].map((v) => `<i style="--h:${v}%"></i>`).join('')}</div>
          </div>
          <div class="hv-card hv-float hv-lead"><span class="pill s-proposal">${esc(t.moduleDemos[2].demo.statuses[2])}</span><p>${esc(t.moduleDemos[2].demo.rows[1][0])}</p><small>${esc(t.moduleDemos[2].demo.rows[1][3])}</small></div>
          <div class="hv-card hv-float hv-prompt"><code>/prompt</code><p>${esc(t.moduleDemos[0].features[2])}</p><div class="typing"><span></span><span></span><span></span></div></div>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="problem-title">
      <div class="container">
        <div class="section-head reveal"><p class="kicker">${esc(h.problem.kicker)}</p><h2 id="problem-title">${esc(h.problem.title)}</h2><p class="lead">${esc(h.problem.text)}</p></div>
        <div class="grid three">
          ${h.problem.points.map((p, i) => `<article class="card feature reveal" style="--d:${i}"><span class="feature-num">0${i + 1}</span><h3>${esc(p.title)}</h3><p class="muted">${esc(p.text)}</p></article>`).join('\n          ')}
        </div>
      </div>
    </section>

    <section class="section section-alt" id="modules" aria-labelledby="modules-title">
      <div class="container">
        <div class="section-head center reveal"><p class="kicker">${esc(h.modules.kicker)}</p><h2 id="modules-title">${esc(h.modules.title)}</h2><p class="lead">${esc(h.modules.text)}</p></div>
        ${moduleTabs(t)}
        <p class="center mt"><a class="btn btn-primary" href="${url(lang, 'growthKit')}">${esc(h.hero.ctaSecondary)} ${icon.arrow}</a></p>
      </div>
    </section>

    <section class="section" aria-labelledby="how-title">
      <div class="container">
        <div class="section-head reveal"><p class="kicker">${esc(h.how.kicker)}</p><h2 id="how-title">${esc(h.how.title)}</h2></div>
        <ol class="steps">
          ${h.how.steps.map((s, i) => `<li class="step reveal" style="--d:${i}"><span class="step-n">${i + 1}</span><h3>${esc(s.title)}</h3><p class="muted">${esc(s.text)}</p></li>`).join('\n          ')}
        </ol>
      </div>
    </section>

    <section class="section section-alt" aria-labelledby="principles-title">
      <div class="container">
        <div class="section-head reveal"><p class="kicker">${esc(h.principles.kicker)}</p><h2 id="principles-title">${esc(h.principles.title)}</h2></div>
        <div class="grid four">
          ${h.principles.items.map((p, i) => `<article class="card reveal" style="--d:${i}"><h3>${esc(p.title)}</h3><p class="muted">${esc(p.text)}</p></article>`).join('\n          ')}
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="demo-title">
      <div class="container">
        <div class="cta-band reveal">
          <div>
            <p class="kicker">${esc(h.demo.kicker)}</p>
            <h2 id="demo-title">${esc(h.demo.title)}</h2>
            <p>${esc(h.demo.text)}</p>
            <p class="small muted">${esc(h.demo.fileNote)}</p>
          </div>
          <a class="btn btn-light btn-lg" href="${demoFile(lang)}" download>${icon.download} ${esc(t.common.downloadDemo)}</a>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="roadmap-title">
      <div class="container">
        <div class="section-head reveal"><p class="kicker">${esc(h.roadmap.kicker)}</p><h2 id="roadmap-title">${esc(h.roadmap.title)}</h2><p class="lead">${esc(h.roadmap.text)}</p></div>
        <ol class="roadmap">
          ${h.roadmap.stages.map((s, i) => `<li class="reveal${i === 0 ? ' current' : ''}" style="--d:${i}"><span class="stage-label">${esc(s.label)}</span><h3>${esc(s.title)}</h3><p class="muted">${esc(s.text)}</p><span class="stage-status">${esc(s.status)}</span></li>`).join('\n          ')}
        </ol>
      </div>
    </section>

    ${waitlistForm({ t, lang })}`;
    return {
      title: h.title,
      description: h.description,
      body,
      jsonLd: [orgLd(cfg), { '@context': 'https://schema.org', '@type': 'WebSite', name: 'NEXORA AI', url: cfg.siteUrl, inLanguage: lang }],
    };
  },

  products({ cfg, t, lang }) {
    const p = t.products;
    const live = Boolean(cfg.checkout.growthKit);
    const [pmin, pmax] = cfg.prices.proPackRange;
    const body = `
    <section class="page-hero">
      <div class="container">${sectionHead({ kicker: p.kicker, title: p.heading, text: p.text, h: 'h1' })}</div>
    </section>
    <section class="section pt0">
      <div class="container grid two catalog">
        <article class="card product-card featured reveal">
          <div class="product-top"><span class="tag tag-accent">${esc(p.items.growthKit.tag)}</span><span class="tag">${esc(live ? t.common.available : t.common.preparing)}</span></div>
          <h2>${esc(p.items.growthKit.name)}</h2>
          <p class="muted">${esc(p.items.growthKit.text)}</p>
          <p class="price"><b>${cfg.prices.growthKit} €</b> <span class="small muted">${esc(t.common.priceNote)}</span></p>
          <div class="card-actions">
            <a class="btn btn-primary" href="${url(lang, 'growthKit')}">${esc(t.common.learnMore)} ${icon.arrow}</a>
          </div>
        </article>
        <article class="card product-card reveal">
          <div class="product-top"><span class="tag tag-cyan">${esc(p.items.demo.tag)}</span></div>
          <h2>${esc(p.items.demo.name)}</h2>
          <p class="muted">${esc(p.items.demo.text)}</p>
          <p class="price"><b>0 €</b></p>
          <div class="card-actions"><a class="btn btn-ghost" href="${demoFile(lang)}" download>${icon.download} ${esc(t.common.downloadDemo)}</a></div>
        </article>
        <article class="card product-card soon reveal">
          <div class="product-top"><span class="tag">${esc(p.items.proPack.tag)}</span></div>
          <h2>${esc(p.items.proPack.name)}</h2>
          <p class="muted">${esc(p.items.proPack.text)}</p>
          <p class="price small muted" data-range="${pmin}-${pmax}">${esc(p.items.proPack.price)}</p>
          <div class="card-actions"><a class="btn btn-ghost" href="#waitlist">${esc(t.common.notifyMe)}</a></div>
        </article>
        <article class="card product-card soon reveal">
          <div class="product-top"><span class="tag">${esc(p.items.membership.tag)}</span></div>
          <h2>${esc(p.items.membership.name)}</h2>
          <p class="muted">${esc(p.items.membership.text)}</p>
          <p class="price small muted">${esc(p.items.membership.price)}</p>
          <div class="card-actions"><a class="btn btn-ghost" href="#waitlist">${esc(t.common.notifyMe)}</a></div>
        </article>
      </div>
    </section>
    ${waitlistForm({ t, lang })}`;
    return { title: p.title, description: p.description, body };
  },

  growthKit({ cfg, t, lang }) {
    const p = t.product;
    const live = Boolean(cfg.checkout.growthKit);
    const body = `
    <section class="page-hero product-hero">
      <div class="container product-hero-grid">
        <div>
          <nav class="crumbs" aria-label="Breadcrumb"><a href="${url(lang, 'home')}">${esc(t.nav.home)}</a> / <a href="${url(lang, 'products')}">${esc(t.nav.products)}</a> / <span aria-current="page">Growth Kit</span></nav>
          <p class="kicker">${esc(p.kicker)}</p>
          <h1 class="gradient-text">${esc(p.heading)}</h1>
          <p class="lead">${esc(p.lead)}</p>
          <dl class="spec">
            <div><dt>${esc(p.format)}</dt><dd>${esc(p.formatValue)}</dd></div>
            <div><dt>${esc(p.languages)}</dt><dd>${esc(p.languagesValue)}</dd></div>
            <div><dt>${esc(p.compat)}</dt><dd>${esc(p.compatValue)}</dd></div>
            <div><dt>${esc(p.delivery)}</dt><dd>${esc(p.deliveryValue)}</dd></div>
          </dl>
        </div>
        <aside class="card price-card" aria-label="${esc(t.common.buy)}">
          <div class="kit-cover" aria-hidden="true">${logoSvg('lg-kit')}<span>GROWTH<br>KIT</span><small>v1.0 · ES / EN</small></div>
          <p class="price big"><b>${cfg.prices.growthKit} €</b></p>
          <p class="small muted">${esc(t.common.priceNote)}</p>
          ${buyBlock({ cfg, t, lang })}
          <a class="btn btn-ghost w100" href="${demoFile(lang)}" download>${icon.download} ${esc(t.common.downloadDemo)}</a>
          <p class="small guarantee">${icon.check} <span><b>${esc(p.guarantee)}.</b> ${esc(p.guaranteeText)}</span></p>
        </aside>
      </div>
    </section>

    <section class="section pt0">
      <div class="container narrow">
        <h2 class="reveal">${esc(p.whatsInside)}</h2>
        <ul class="ticks big reveal">${p.inside.map((x) => `<li>${icon.check}${esc(x)}</li>`).join('')}</ul>
      </div>
    </section>

    <section class="section section-alt" aria-labelledby="mods-title">
      <div class="container">
        <div class="section-head center reveal"><h2 id="mods-title">${esc(p.modulesTitle)}</h2></div>
        ${moduleTabs(t)}
      </div>
    </section>

    <section class="section">
      <div class="container narrow">
        <h2 class="reveal">${esc(p.promptsTitle)}</h2>
        <div class="prompt-box reveal"><div class="prompt-head"><span>PROMPT 01 · AI CONTENT STUDIO</span><button type="button" class="copy-btn" data-copy="#prompt-sample">Copy</button></div><p id="prompt-sample">${esc(p.promptSample)}</p></div>
      </div>
    </section>

    <section class="section pt0">
      <div class="container grid two">
        <div class="card reveal"><h2 class="h3">${esc(p.forWho)}</h2><ul class="ticks">${p.forWhoItems.map((x) => `<li>${icon.check}${esc(x)}</li>`).join('')}</ul></div>
        <div class="card reveal"><h2 class="h3">${esc(p.notFor)}</h2><ul class="ticks crosses">${p.notForItems.map((x) => `<li>${icon.x}${esc(x)}</li>`).join('')}</ul></div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container narrow">
        <h2 class="reveal">${esc(p.faqTitle)}</h2>
        ${faqList(t.faq.items.slice(0, 6))}
        <p class="mt"><a href="${url(lang, 'faq')}">${esc(t.nav.faq)} ${icon.arrow}</a></p>
      </div>
    </section>

    ${waitlistForm({ t, lang })}`;

    const productLd = {
      '@context': 'https://schema.org',
      '@type': 'Product',
      name: 'NEXORA GROWTH KIT',
      description: p.description,
      brand: { '@type': 'Brand', name: 'NEXORA AI' },
      image: `${cfg.siteUrl}/og-image.png`,
    };
    // Only advertise an Offer when a real checkout is connected.
    if (live) {
      productLd.offers = {
        '@type': 'Offer',
        price: String(cfg.prices.growthKit),
        priceCurrency: 'EUR',
        availability: 'https://schema.org/InStock',
        url: cfg.siteUrl + url(lang, 'growthKit'),
      };
    }
    return { title: p.title, description: p.description, body, jsonLd: [productLd] };
  },

  about({ t, lang }) {
    const a = t.about;
    const body = `
    <section class="page-hero">
      <div class="container narrow">
        <p class="kicker">${esc(a.kicker)}</p>
        <h1>${esc(a.heading)}</h1>
        <p class="lead">${esc(a.intro)}</p>
      </div>
    </section>
    <section class="section pt0">
      <div class="container grid two">
        <article class="card reveal"><h2 class="h3">${esc(a.missionTitle)}</h2><p class="muted">${esc(a.mission)}</p></article>
        <article class="card reveal"><h2 class="h3">${esc(a.visionTitle)}</h2><p class="muted">${esc(a.vision)}</p></article>
      </div>
    </section>
    <section class="section section-alt">
      <div class="container">
        <div class="section-head reveal"><h2>${esc(a.valuesTitle)}</h2></div>
        <div class="grid four">${a.values.map((v, i) => `<article class="card reveal" style="--d:${i}"><h3>${esc(v.title)}</h3><p class="muted">${esc(v.text)}</p></article>`).join('')}</div>
      </div>
    </section>
    <section class="section">
      <div class="container narrow center">
        <h2 class="reveal">${esc(a.stageTitle)}</h2>
        <p class="lead reveal">${esc(a.stage)}</p>
        <p class="mt"><a class="btn btn-primary" href="${url(lang, 'contact')}">${esc(a.ctaPilot)}</a></p>
      </div>
    </section>`;
    return { title: a.title, description: a.description, body };
  },

  contact({ cfg, t, lang }) {
    const c = t.contact;
    const body = `
    <section class="page-hero">
      <div class="container narrow">
        <p class="kicker">${esc(c.kicker)}</p>
        <h1>${esc(c.heading)}</h1>
        <p class="lead">${esc(c.text)}</p>
      </div>
    </section>
    <section class="section pt0">
      <div class="container narrow">
        <div class="card form-card">
          ${contactForm({ t, lang })}
        </div>
        <p class="center mt muted">${esc(c.emailLabel)} <a href="mailto:${esc(cfg.contactEmail)}">${esc(cfg.contactEmail)}</a></p>
      </div>
    </section>`;
    return { title: c.title, description: c.description, body };
  },

  faq({ t }) {
    const f = t.faq;
    const body = `
    <section class="page-hero">
      <div class="container narrow"><p class="kicker">${esc(f.kicker)}</p><h1>${esc(f.heading)}</h1></div>
    </section>
    <section class="section pt0"><div class="container narrow">${faqList(f.items)}</div></section>`;
    const ld = {
      '@context': 'https://schema.org',
      '@type': 'FAQPage',
      mainEntity: f.items.map((i) => ({ '@type': 'Question', name: i.q, acceptedAnswer: { '@type': 'Answer', text: i.a } })),
    };
    return { title: f.title, description: f.description, body, jsonLd: [ld] };
  },

  privacy: (ctx) => legalPage(ctx, 'privacy'),
  terms: (ctx) => legalPage(ctx, 'terms'),
  refunds: (ctx) => legalPage(ctx, 'refunds'),

  thanks({ t, lang }) {
    const x = t.thanks;
    const body = `
    <section class="page-hero center-page">
      <div class="container narrow center">
        <div class="success-icon" aria-hidden="true">${icon.check}</div>
        <h1>${esc(x.heading)}</h1>
        <p class="lead">${esc(x.text)}</p>
        <p class="mt"><a class="btn btn-primary" href="${url(lang, 'home')}">${esc(t.common.backHome)}</a></p>
      </div>
    </section>`;
    return { title: x.title, description: x.description, body, noindex: true };
  },
};

function faqList(items) {
  return `<div class="faq">${items.map((i) => `<details class="reveal"><summary>${esc(i.q)}</summary><p>${esc(i.a)}</p></details>`).join('\n')}</div>`;
}

function legalPage({ cfg, t, lang }, key) {
  const L = t[key];
  const pending = `<mark class="pending">${esc(t.common.legalPending)}</mark>`;
  const vars = {
    owner: cfg.legal.owner ? esc(cfg.legal.owner) : pending,
    taxId: cfg.legal.taxId ? esc(cfg.legal.taxId) : pending,
    address: cfg.legal.address ? esc(`${cfg.legal.address}, ${cfg.legal.country}`) : pending,
    email: `<a href="mailto:${esc(cfg.contactEmail)}">${esc(cfg.contactEmail)}</a>`,
  };
  const missing = !cfg.legal.owner || !cfg.legal.taxId || !cfg.legal.address;
  const body = `
    <section class="page-hero">
      <div class="container narrow">
        <h1>${esc(L.heading)}</h1>
        <p class="muted small">${esc(t.common.lastUpdated)}: ${cfg.lastUpdated}</p>
        ${missing ? `<p class="notice" role="note">${esc(L.draftNote)}</p>` : ''}
      </div>
    </section>
    <section class="section pt0">
      <div class="container narrow prose">
        ${L.sections.map((s) => `<h2>${esc(s.h)}</h2>\n${s.p.map((para) => `<p>${fill(esc(para), vars)}</p>`).join('\n')}`).join('\n        ')}
        ${key === 'terms' ? `<p><a href="${url(lang, 'refunds')}">${esc(t.footer.refunds)}</a> · <a href="${url(lang, 'privacy')}">${esc(t.footer.privacy)}</a></p>` : ''}
      </div>
    </section>`;
  return { title: L.title, description: L.description, body };
}

export function notFoundBody(all) {
  // Bilingual 404 (served for any unknown URL).
  return all.map(({ t, lang }) => `
    <section class="page-hero center-page" lang="${lang}">
      <div class="container narrow center">
        <p class="error-code gradient-text" aria-hidden="true">404</p>
        <h1>${esc(t.notFound.heading)}</h1>
        <p class="lead">${esc(t.notFound.text)}</p>
        <p class="mt"><a class="btn btn-primary" href="${url(lang, 'home')}">${esc(t.common.backHome)}</a> <a class="btn btn-ghost" href="${url(lang, 'products')}">${esc(t.nav.products)}</a></p>
      </div>
    </section>`).join('\n');
}

export function downloadBody(file) {
  // Private post-purchase download page (bilingual). Only built when DOWNLOAD_TOKEN is set; never linked or indexed.
  const blocks = [
    { lang: 'es', h: 'Gracias por tu compra', p: 'Tu pago se ha completado. Descarga aquí tu NEXORA GROWTH KIT. Recibirás también el recibo de Stripe por correo.', b: 'Descargar Growth Kit (ZIP)', n: 'Guarda el archivo en tu ordenador: este enlace es personal, no lo compartas. ¿Algún problema con la descarga? Escríbenos desde la página de contacto.', c: '/es/contact/', cl: 'Contacto' },
    { lang: 'en', h: 'Thank you for your purchase', p: 'Your payment is complete. Download your NEXORA GROWTH KIT here. You will also receive the Stripe receipt by email.', b: 'Download Growth Kit (ZIP)', n: 'Save the file on your computer: this link is personal, please do not share it. Any problem with the download? Write to us from the contact page.', c: '/en/contact/', cl: 'Contact' },
  ];
  return blocks.map((x) => `
    <section class="page-hero center-page" lang="${x.lang}">
      <div class="container narrow center">
        <h1>${esc(x.h)}</h1>
        <p class="lead">${esc(x.p)}</p>
        <p class="mt"><a class="btn btn-primary" href="${esc(file)}" download>${esc(x.b)}</a></p>
        <p class="mt small">${esc(x.n)} <a href="${x.c}">${esc(x.cl)}</a></p>
      </div>
    </section>`).join('\n');
}
