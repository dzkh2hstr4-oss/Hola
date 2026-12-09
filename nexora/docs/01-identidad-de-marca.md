# NEXORA AI — Identidad visual y verbal

## Esencia

| | |
| --- | --- |
| **Marca** | NEXORA AI |
| **Producto principal** | NEXORA GROWTH KIT |
| **Eslogan** | Work smarter. Grow faster. |
| **Descriptor** | Digital systems for modern businesses |
| **Promesa** | Sistemas prácticos, no atajos: herramientas que ordenan el marketing y las oportunidades comerciales de pequeñas empresas. |
| **Personalidad** | Tecnológica, clara, honesta, cercana sin ser informal. |
| **Mercado** | Internacional (ES/EN), autónomos, emprendedores y pequeñas empresas. |

## Logotipo

- **Símbolo:** una **N geométrica** trazada con un solo gesto (subida – diagonal – subida) con degradado *Electric violet → Cyber blue* sobre una baldosa *Midnight navy* de esquinas redondeadas. El punto cian en el extremo superior derecho representa un **nodo** (la IA que conecta) y el sentido ascendente del trazo final, el **crecimiento**.
- **Archivos:** `src/assets/img/logo-mark.svg` (símbolo), `src/assets/img/logo-wordmark.svg` (símbolo + logotipo), `static/favicon.svg`, `static/apple-touch-icon.png`, `static/og-image.png`.
- **Logotipo tipográfico:** «NEXORA» en Space Grotesk Bold con tracking amplio (+0,12 em) y «AI» en degradado.
- **Área de respeto:** el ancho del punto cian alrededor de todo el símbolo.
- **Tamaño mínimo:** 20 px (símbolo), 110 px (símbolo + texto).
- **No hacer:** deformar, cambiar el degradado de dirección, poner el símbolo sin baldosa sobre fondos claros de bajo contraste, añadir sombras o efectos 3D.

## Color

| Nombre | HEX | Uso |
| --- | --- | --- |
| Midnight navy | `#111827` | Fondo principal, baldosa del logo, cabeceras de tablas |
| Electric violet | `#6366F1` | Acción principal, degradados, acentos |
| Cyber blue | `#22D3EE` | Acento secundario, estados activos, foco accesible |
| Soft lavender | `#A5B4FC` | Etiquetas, bordes, textos de apoyo |
| Cloud white | `#F8FAFC` | Texto sobre oscuro, fondos claros de documentos |

**Degradado de marca:** `linear-gradient(120deg, #6366F1 0%, #22D3EE 100%)`.

**Contraste (WCAG):** el texto principal es Cloud white sobre Midnight navy (≈ 17:1). El texto secundario usa `#A3B0C6` sobre `#0B1120` (≈ 8:1). Los botones primarios llevan texto blanco en negrita sobre el degradado; no uses texto lavanda pequeño sobre violeta.

## Tipografía

- **Space Grotesk** (títulos, cifras, logotipo) — pesos 500–700, tracking ligeramente negativo en titulares grandes.
- **Inter** (textos e interfaz) — 400 para lectura, 600 para botones y etiquetas.
- Ambas son **SIL Open Font License** y están **autoalojadas** (`src/assets/fonts/`), sin llamadas a Google Fonts (mejor privacidad y velocidad).

## Elementos gráficos

- Retícula fina de líneas lavanda al 12 % con máscara radial.
- «Orbes» de luz desenfocados violeta y cian en los fondos de cabecera.
- Tarjetas con borde fino lavanda y, en elementos destacados, borde con el degradado.
- Mini interfaces («ventanas» con tres puntos) para mostrar el producto, siempre con la etiqueta **«Datos ficticios de ejemplo»**.
- Iconos de trazo 2 px con puntas redondeadas.

## Movimiento

Animaciones sutiles: aparición al hacer scroll (fade + 18 px), flotación lenta de tarjetas del hero, barras que crecen. Todas se desactivan con `prefers-reduced-motion`.

## Voz y tono

| Sí | No |
| --- | --- |
| «Te ayuda a organizarte y medir.» | «Multiplica tus ventas x10.» |
| «Precio experimental de lanzamiento.» | «¡Solo quedan 3 plazas!» (si no es verdad) |
| «Ejemplo ficticio.» | Testimonios o logos de clientes inventados |
| Frases cortas, verbos de acción | Jerga técnica innecesaria |
| Tutear en español, *you* cercano en inglés | Tono agresivo o paternalista |

**Palabras de marca:** sistema, orden, claridad, medir, ahorrar tiempo, oportunidades, crecer con método.

## Aplicaciones

- **Web:** tema oscuro premium (este repositorio).
- **Documentos del producto (PDF/Excel):** fondo blanco, cabeceras Midnight navy, acentos violeta, ejemplos en lila `#EEF0FF`.
- **Redes sociales:** plantilla 1080×1350 con fondo navy, retícula, título en Space Grotesk y degradado en la palabra clave; reutiliza `static/og-image.png` como referencia.
