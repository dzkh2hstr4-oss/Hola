# IDENTIDAD VISUAL

Objetivo: parecer un **estudio documental premium** (referencia de sensación: documentales de televisión pública de calidad), no un canal automático de IA.

## 1. Concepto visual: "Candlelight & Ink" (Luz de vela y tinta)

Todo el canal vive entre dos mundos:
- **El mundo recreado** — escenas históricas con luz cálida de vela/atardecer, sombras profundas, grano de película.
- **El mundo del archivo** — pergamino, tinta ferrogálica, sellos de cera, mapas antiguos. Es donde aparecen cifras y gráficos.

El paso de uno a otro es la gramática del canal: **la historia se vive en la escena y se explica en el pergamino**.

## 2. Paleta de colores

| Nombre | HEX | Uso |
|---|---|---|
| Ink Black (Negro tinta) | `#0E0D0B` | Fondos, viñetas, banner |
| Vellum (Pergamino) | `#E8DCC0` | Fondos de gráficos, texto sobre oscuro |
| Ledger Gold (Oro libro mayor) | `#C9A24A` | Logo, cifras de ingreso, acentos |
| Debt Red (Rojo deuda) | `#8E2A1F` | Gastos, pérdidas, alertas en miniaturas |
| Candle Amber (Ámbar vela) | `#E39B3B` | Luces de escena, highlights |
| Iron Grey (Gris hierro) | `#4A4D50` | Texto secundario, líneas de mapa |
| Sea Slate (Pizarra mar) | `#2F4A57` | Agua en mapas, contrapunto frío |

Regla 60-30-10: 60 % oscuros (tinta/sombras), 30 % pergamino/ámbar, 10 % oro o rojo como acento con significado (oro = ingreso, rojo = gasto/pérdida). **Nunca** usar rojo y oro decorativamente: siempre significan dinero que entra o sale.

## 3. Tipografía (todas gratuitas, licencia SIL Open Font License → uso comercial permitido)

| Rol | Fuente | Fuente oficial |
|---|---|---|
| Logo y títulos de capítulo | **Cinzel** (Bold/Black) | fonts.google.com/specimen/Cinzel |
| Narrativa en pantalla, citas de documentos | **Cormorant Garamond** (Italic/SemiBold) | fonts.google.com/specimen/Cormorant+Garamond |
| Cifras, gráficos, subtítulos | **Inter** (SemiBold, cifras tabulares) | fonts.google.com/specimen/Inter |
| Manuscrito (anotaciones del libro de cuentas) | **IM Fell English** (con moderación) | fonts.google.com/specimen/IM+Fell+English |

Reglas: máximo dos fuentes por pantalla. Cifras siempre en Inter (legibilidad en móvil). Cinzel solo en mayúsculas.

## 4. Logotipo

Archivo: `assets/logo.svg` (vectorial, editable en Inkscape).

**Concepto:** una moneda medieval vista de canto que se convierte en un ojo entreabierto — *la economía oculta, vista*. Monograma **"HE"** grabado dentro de la moneda, con anillo de perlado típico de los peniques de plata.

- Versión principal: moneda dorada + "THE HIDDEN ECONOMY" en Cinzel debajo.
- Versión compacta (avatar, marca de agua del vídeo): solo la moneda.
- Monocromo: pergamino sobre negro, para marcas de agua al 30 % de opacidad.

## 5. Foto de perfil (avatar)

Archivo: `assets/avatar.svg` → exportar a PNG 800×800 con Inkscape.
Moneda dorada centrada sobre negro tinta, con un halo ámbar muy sutil. Debe leerse a 48 px: por eso **sin texto**.

## 6. Banner de YouTube

Archivo: `assets/banner.svg` → exportar a 2560×1440 PNG.
- Zona segura central (1546×423 px): logo + promesa "Every era had a price. We find the receipt." + "New documentary every week".
- Fondo: textura de pergamino oscurecido con un fragmento de mapa antiguo (usar un mapa de dominio público de la Biblioteca del Congreso o Wikimedia Commons, verificando "No known restrictions"/PD).

## 7. Estilo de imagen (dirección de fotografía)

**Look:** "cinematic historical realism". Lente 35 mm / 50 mm, poca profundidad de campo, luz motivada (velas, ventanas, antorchas, atardecer), polvo en suspensión, texturas reales (piedra, lana, cuero, madera gastada).

**Etalonaje (grading) común** — se aplica en DaVinci Resolve a TODO plano para unificar:
1. Contraste suave con negros levantados ligeramente (no negro puro).
2. Sombras hacia verde-azulado muy leve, altas luces hacia ámbar (split-toning).
3. Saturación global −15 %.
4. Grano de película 35 mm sutil. Ojo: el ResolveFX *Film Grain* es de la versión Studio; en la versión gratuita usar un nodo *Fast Noise* de Fusion en modo Overlay al 4–6 %, o un clip de grano CC0 superpuesto.
5. Viñeta suave.

Guarda este etalonaje como **PowerGrade "THE"** y aplícalo a cada clip: es lo que hará que imágenes de distintas fuentes parezcan del mismo documental.

**Prohibido:** estética "fantasy" saturada, piel plástica, caras perfectas simétricas, armaduras brillantes de película, texto generado por IA dentro de la imagen, multitudes con caras deformes en primer plano.

## 8. Sistema de miniaturas (resumen; detalle en EPISODIO-01-MINIATURAS.md)

**Fórmula: UN objeto/persona + UNA tensión + máximo 3 palabras.**

- Composición: sujeto en el tercio izquierdo o centro, gran contraste de luz (iluminación lateral de vela).
- Elemento de firma: **una cifra o moneda dorada** (`#C9A24A`) en todas las miniaturas → reconocible en el feed.
- Texto: 0–3 palabras en Inter Black o Cinzel Black, pergamino o dorado, con sombra.
- Fondo oscuro siempre (destaca en el modo claro y oscuro de YouTube).
- Prueba de legibilidad: reducir a 160×90 px; si no se entiende la idea en 1 segundo, se rehace.
