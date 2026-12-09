# NEXORA AI — Work smarter. Grow faster.

Web bilingüe (ES/EN) de **NEXORA AI** y primer producto digital, el **NEXORA GROWTH KIT**.

- **Web:** 10 páginas × 2 idiomas + 404 bilingüe, sin frameworks ni dependencias (Node ≥ 20).
- **Producto:** libro Excel de 14 hojas con fórmulas, 20 prompts, manual en PDF y demos gratuitas, generados con Python + openpyxl.
- **Pagos:** preparados para una pasarela externa (Lemon Squeezy recomendada). **Mientras no se configure, la web no vende**: muestra «Avísame del lanzamiento» y una lista de espera con consentimiento.

## Contenido del repositorio

| Ruta | Qué es |
| --- | --- |
| `src/content/es.mjs`, `en.mjs` | Todos los textos de la web |
| `src/render.mjs`, `src/pages.mjs` | Plantillas HTML (layout, componentes, páginas) |
| `src/assets/` | CSS, JS, fuentes autoalojadas (OFL), logotipos SVG |
| `static/` | Favicon, imagen social, manifest y **demos descargables** |
| `scripts/build.mjs` | Genera `dist/` (páginas, sitemap, robots, cabeceras de seguridad) |
| `scripts/serve.mjs` | Servidor local de vista previa |
| `scripts/make-images.cjs` | Regenera `og-image.png` y `apple-touch-icon.png` |
| `product/` | Contenido y generador del Growth Kit |
| `tests/` | Tests de la web y del kit |
| `docs/` | Marca, marketing, costes, validación, arquitectura y hoja de ruta |

## Instalación y uso local

Requisitos: **Node.js 20+** y, para regenerar el producto, **Python 3.9+** con `openpyxl` (`pip install openpyxl`). Los PDF usan Playwright/Chromium (opcional).

```bash
cd nexora
cp .env.example .env        # opcional: rellena tus datos
npm run dev                 # genera dist/ y abre http://localhost:8080
npm test                    # 12 tests de la web
npm run test:kit            # 10 tests del producto
npm run kit                 # regenera el Growth Kit (product/dist/) y las demos (static/downloads/)
```

No hay `npm install`: la web no tiene dependencias.

## Variables de entorno

Ver `.env.example`. Ninguna es secreta (son datos públicos), y ninguna clave API es necesaria.

| Variable | Para qué |
| --- | --- |
| `SITE_URL` | Dominio final (canonical, hreflang, sitemap, OG) |
| `CHECKOUT_URL_GROWTH_KIT` | URL del checkout alojado. Vacía = modo lista de espera |
| `CONTACT_EMAIL` | Email público |
| `LEGAL_OWNER_NAME`, `LEGAL_TAX_ID`, `LEGAL_ADDRESS`, `LEGAL_COUNTRY` | Datos del titular para las páginas legales (si faltan, se muestran marcados en amarillo) |
| `ANALYTICS_DOMAIN`, `ANALYTICS_SCRIPT_URL` | Analítica opcional tipo Plausible (se añade a la CSP automáticamente) |

## Publicar en Netlify (gratis)

1. Sube el repositorio a GitHub (ya lo está).
2. En [app.netlify.com](https://app.netlify.com) → *Add new site* → *Import from Git* → elige el repositorio.
3. **Base directory:** `nexora` · Build command: `npm run build` · Publish directory: `nexora/dist` (lo toma de `netlify.toml`).
4. *Site configuration → Environment variables*: añade `SITE_URL`, `CONTACT_EMAIL` y los datos `LEGAL_*`.
5. *Forms*: activa la detección de formularios. Aparecerán `contact` y `waitlist`; configura notificaciones por email.
6. *Domain management*: conecta tu dominio. HTTPS se activa solo.
7. Cada `git push` vuelve a publicar la web.

**Cloudflare Pages** también funciona (lee `_headers`), pero los formularios necesitarían Formspree u otro servicio: cambia el atributo `action` en `src/render.mjs`.

## Activar los pagos (Lemon Squeezy)

1. Crea una cuenta en lemonsqueezy.com, verifica identidad y datos bancarios.
2. *Products → New product*: «NEXORA GROWTH KIT», 19 €, tipo *digital download*. Sube `product/dist/NEXORA-Growth-Kit-v1.0.zip` (generado con `npm run kit`). Pega la descripción de `docs/02-marketing.md §1.4`.
3. En *Confirmation modal / Receipt*, pon como enlace de retorno `https://TU-DOMINIO/es/thanks/`.
4. Copia el enlace de compra (*Share → Checkout link*) en `CHECKOUT_URL_GROWTH_KIT` en Netlify y vuelve a desplegar.
5. Haz una compra en **modo test** y después una real con devolución.

La web nunca ve datos de tarjeta: el botón lleva a la página de pago de la pasarela. Lemon Squeezy actúa como *merchant of record* (calcula y liquida el IVA de cada país). Con Stripe Payment Links la comisión es menor, pero el IVA/OSS lo gestionas tú.

## Lo que falta (necesita tus cuentas o autorizaciones)

- [ ] Dominio y cuenta de Netlify.
- [ ] Alta fiscal (autónomo o sociedad) y consulta con gestoría antes de vender.
- [ ] Datos legales del titular y revisión profesional de los textos legales.
- [ ] Cuenta de Lemon Squeezy (o alternativa) y URL de checkout.
- [ ] Email profesional y herramienta de newsletter para la lista de espera.
- [ ] Comprobar la disponibilidad de la marca «NEXORA» (OEPM / EUIPO) y del dominio.
- [ ] Ejecutar el plan de validación con 5 negocios (`docs/04-plan-de-validacion.md`).

Costes y servicios: `docs/03-costes-y-servicios.md` (≈ 72 € el primer año).

## Documentación

1. [Identidad de marca](docs/01-identidad-de-marca.md)
2. [Marketing: textos, calendario de 30 días, 15 vídeos, 10 posts, 5 demos, lanzamiento](docs/02-marketing.md)
3. [Costes y servicios](docs/03-costes-y-servicios.md)
4. [Plan de validación con 5 negocios](docs/04-plan-de-validacion.md)
5. [Arquitectura y hoja de ruta (etapas 1–4)](docs/05-arquitectura-y-roadmap.md)

## Principios del proyecto

Sin testimonios, clientes, estadísticas ni urgencias inventadas (hay un test que lo vigila); todos los ejemplos del producto están marcados como ficticios; los formularios piden el mínimo de datos y el consentimiento nunca viene premarcado.

## Entrega del producto tras el pago (Stripe Payment Links)

Stripe no entrega archivos. Por eso, si defines `DOWNLOAD_TOKEN` (y has ejecutado `npm run kit`), el build crea una página privada `/descarga-<TOKEN>/` con el ZIP del kit. Esa página no se enlaza, no aparece en el sitemap y lleva `noindex`.

1. Genera un token aleatorio (12+ letras minúsculas y números) y ponlo en `.env` o en las variables de Netlify. No lo subas a Git.
2. En Stripe → Payment Link → *Después del pago* → *No mostrar la página de confirmación*, pon `https://TU-WEB/descarga-<TOKEN>/`.
3. Pon el enlace `https://buy.stripe.com/...` en `CHECKOUT_URL_GROWTH_KIT`.

Es una protección sencilla (URL secreta): quien tenga el enlace puede descargar. Si cambias el token, el enlace antiguo deja de funcionar. Para más control en el futuro, usa la entrega de archivos de una plataforma como Lemon Squeezy o Gumroad, o una función serverless que verifique el pago.
