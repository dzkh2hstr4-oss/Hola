# Arquitectura y hoja de ruta

## Decisión de arquitectura (Etapa 1)

**Sitio estático generado con Node, sin dependencias**, desplegado en Netlify (o Cloudflare Pages), con pago en una pasarela externa alojada.

| Requisito | Cómo se cumple |
| --- | --- |
| Rápido | HTML estático pre-generado, CSS y JS propios (~30 KB + ~5 KB sin comprimir), fuentes autoalojadas con `preload`, sin frameworks ni librerías externas |
| Barato | Hosting, CDN, HTTPS y formularios gratuitos |
| Seguro | Sin servidor ni base de datos propios; CSP estricta con hashes; pagos y tarjetas fuera de nuestra infraestructura |
| Bilingüe y SEO | Rutas `/es/` y `/en/` reales (no traducción por JS), `hreflang`, `canonical`, sitemap, JSON-LD (Organization, WebSite, FAQPage, Product) |
| Accesible | HTML semántico, enlace «saltar al contenido», foco visible, pestañas ARIA con teclado, contraste AA, `prefers-reduced-motion`, funciona sin JavaScript |
| Mantenible | Todo el texto en `src/content/es.mjs` y `en.mjs`; un test comprueba que ambos idiomas tienen la misma estructura |

```
nexora/
├── site.config.mjs        ← configuración (lee variables de entorno)
├── src/
│   ├── content/es.mjs     ← textos en español
│   ├── content/en.mjs     ← textos en inglés
│   ├── render.mjs         ← layout, cabecera, pie, componentes
│   ├── pages.mjs          ← páginas
│   └── assets/            ← css, js, fuentes, logos
├── static/                ← favicon, og-image, demos descargables
├── scripts/build.mjs      ← genera dist/
├── scripts/serve.mjs      ← servidor local
├── product/               ← generador del Growth Kit (Python + openpyxl)
├── tests/                 ← tests de la web (node:test) y del kit (unittest)
└── docs/                  ← marca, marketing, costes, validación, roadmap
```

## Etapas

### Etapa 1 · Productos digitales (ahora)
- Web + Growth Kit + demo gratuita + lista de espera.
- Pago con *merchant of record*: entrega del archivo e IVA resueltos por la pasarela.
- **Añadir un producto:** crear su contenido en `product/`, añadir una tarjeta en `products` (es/en), una ruta en `ROUTES` y una página en `pages.mjs`, y una variable `CHECKOUT_URL_<PRODUCTO>`.

### Etapa 2 · Biblioteca y membresía
- Blog/biblioteca estática (`/es/library/…`) con artículos SEO y plantillas gratuitas.
- Membresía (9–15 €/mes) **solo si la validación lo justifica**: suscripción gestionada por la pasarela (Lemon Squeezy tiene suscripciones y portal de cliente); acceso a descargas mediante enlaces de la propia pasarela, sin construir login propio todavía.
- Newsletter mensual con las novedades.

### Etapa 3 · Plataforma SaaS de IA
- Convertir los módulos con más uso real (probablemente Lead Tracker y Dashboard) en una aplicación web.
- Stack sugerido: la web estática se mantiene; la app vive en `app.dominio` con un framework full-stack (p. ej. Next.js o SvelteKit), base de datos gestionada con autenticación (p. ej. Supabase/Postgres) y llamadas a la API de un modelo de IA desde el servidor (claves solo en variables de entorno del servidor).
- Importador desde la hoja de cálculo del kit para que los clientes actuales no pierdan sus datos.
- Requisitos previos: RGPD (contrato de encargado, registro de actividades), evaluación de costes de IA por usuario.

### Etapa 4 · Expansión internacional
- Nuevos idiomas: añadir `src/content/<lang>.mjs` y el código en `languages` de `site.config.mjs` (las rutas, hreflang y sitemap se generan solos).
- Adaptar ejemplos y plantillas por mercado (no solo traducir).
- Precios por región si la pasarela lo permite.

## Criterios para pasar de etapa

| De → a | Señal |
| --- | --- |
| 1 → 2 | Ventas recurrentes del kit y clientes pidiendo más plantillas |
| 2 → 3 | Miembros activos que usan las plantillas semanalmente y piden automatizaciones concretas |
| 3 → 4 | Tráfico y compras significativas desde mercados no hispanohablantes |
