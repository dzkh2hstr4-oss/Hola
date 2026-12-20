# PRODUCCIÓN — Flujo de trabajo completo

Ciclo objetivo: **1 documental de 18–25 min cada 7 días** (1 persona, ~30–40 h/semana). Durante el primer mes, 1 cada 10–14 días hasta que la plantilla esté rodada.

## 1. Estructura de carpetas (por episodio)

```
EP01_medieval-castle/
├── 01_research/      fuentes.bib (Zotero), notas.md, cifras.ods
├── 02_script/        guion_v1..vN.md, guion_final_EN.txt
├── 03_voice/         raw/, clean/, narracion_final.wav
├── 04_images/        prompts.csv, gen/, aprobadas/, upscaled/
├── 05_video/         wan/, parallax/, archivo/
├── 06_graphics/      ledger/, mapas/, charts/
├── 07_audio/         musica/, sfx/, LICENCIAS.txt
├── 08_edit/          proyecto_resolve.drp, render/
├── 09_thumbnail/     A.png, B.png, C.png
└── 10_publish/       titulo.txt, descripcion.txt, tags.txt, subs_EN.srt
```

Nomenclatura de planos: `S03_P02_v3.png` (escena 3, plano 2, versión 3). La misma referencia en storyboard, prompts y línea de tiempo.

## 2. Pipeline semanal

| Día | Fase | Herramientas | Entregable | Control de calidad |
|---|---|---|---|---|
| L | **Investigación** (6–8 h) | Zotero, HathiTrust, JSTOR, BHO, Internet Archive | `cifras.ods`: cada cifra con fuente, página, moneda, fecha y nivel de confianza (A = fuente primaria editada, B = monografía académica, C = divulgación → no usar sola) | Ninguna cifra C sin respaldo A/B |
| M | **Guion** (6 h) | LibreOffice + LLM como editor | Guion 2.800–3.400 palabras (≈150 ppm → 19–23 min) | Lectura en voz alta; test "¿cada párrafo aporta algo nuevo?" |
| M | **Storyboard + prompts** (3 h) | Plantilla de EPISODIO-01-STORYBOARD | Lista de 120–180 planos | Cada plano tiene función (informar/situar/emocionar/revelar) |
| X | **Voz** (3 h) | Audacity / Kokoro | `narracion_final.wav` −16 LUFS aprox. antes de mezcla | Sin clics, respiraciones controladas, pronunciación de nombres comprobada |
| X–J | **Imágenes** (8–10 h) | ComfyUI + FLUX schnell/Qwen-Image | 120–180 imágenes aprobadas | Revisión de manos, anacronismos, texto fantasma |
| J | **Animación** (6–8 h) | Wan 2.2, Blender parallax, RIFE | Clips de 3–7 s | Ninguna deformación visible a velocidad normal |
| J | **Gráficos y mapas** (4 h) | Remotion / Fusion / QGIS | Ledger, mapas, barras | Legible en móvil (probar a 360 px de ancho) |
| V | **Montaje** (8 h) | DaVinci Resolve | Corte completo | Ritmo: cambio visual medio cada 4–5 s |
| V | **Sonido** (3 h) | Fairlight, Sonniss, Freesound, YT Audio Library | Mezcla −14 LUFS, pico −1 dBTP | Escucha con auriculares y altavoz del móvil |
| S | **Color + export** (2 h) | Resolve PowerGrade "THE" | MP4 1080p 24 fps H.264 ~16–20 Mbps (o 4K si es posible: YouTube asigna mejor códec) | Ver el vídeo completo una vez sin parar |
| S | **Miniaturas + metadatos** (3 h) | GIMP/Photopea | 3 miniaturas (A/B/C), título, descripción con fuentes, SRT | Test 160×90 px |
| D | **Publicación** | YouTube Studio | Programado | Checklist final |

## 3. Investigación: método

1. **Pregunta central** en una frase ("Could you get rich owning a medieval castle?").
2. **Fuentes primarias editadas** (Pipe Rolls, cuentas de obras reales, registros de aduanas) → vía HathiTrust/Internet Archive/BHO.
3. **Síntesis académicas** (para contexto e interpretación): ej. R. Allen Brown, H. M. Colvin (*The History of the King's Works*), Christopher Dyer (*Standards of Living in the Later Middle Ages*), Spufford (*Money and its Use in Medieval Europe*).
4. **Divulgación fiable** (English Heritage, Cadw, Historic England, museos) para localizar datos → **siempre subir a la fuente que citan**.
5. Ficha de cifra: `cifra | moneda | fecha | lugar | fuente | página | confianza | cómo la contamos en pantalla`.
6. **Política de conversiones:** nunca "£1 = X € actuales". Sí: "equivalía a N días de salario de un jornalero en [año], según [fuente]".

## 4. Guion: reglas de escritura

- Frases de 8–18 palabras. Una idea por frase.
- Cada 60–90 s: un dato nuevo, una imagen nueva, una pregunta o un giro.
- Nunca repetir una cifra sin añadir algo (comparación, consecuencia).
- Indicaciones de plano entre corchetes `[S04]` para sincronizar con el storyboard.
- Escribir para el oído: números pronunciables ("one thousand four hundred and thirteen pounds").

## 5. Voz: especificaciones

**Opción A — Voz propia (recomendada para originalidad):**
- Micrófono USB a 15–20 cm, filtro antipop (una media sobre una percha sirve), habitación con mantas/armario de ropa.
- Audacity: 48 kHz / 24 bit mono. Cadena: DeepFilterNet (o Reducción de ruido) → Ecualización (paso alto 80 Hz) → Compresor 3:1 → Normalizar a −16 LUFS.
- Graba por párrafos; repite la frase completa si fallas (facilita la edición).

**Opción B — Kokoro (IA, Apache 2.0):**
- Voces inglesas recomendadas para documental: probar `bm_george`, `bm_fable`, `am_michael`, `bm_lewis` (británicas dan tono histórico). Elegir una y **no cambiarla nunca** (identidad de marca).
- Velocidad 0,92–0,98. Generar por frase o párrafo, no el guion entero, para controlar entonación.
- Insertar pausas en edición (0,3 s entre frases, 0,8 s entre ideas, 1,2 s antes de revelaciones).
- Indicar en la descripción que la narración es sintética (transparencia; ver ESTRATEGIA-YOUTUBE.md).

## 6. Imágenes: protocolo

1. Prompt = **[sujeto + acción] + [lugar y época concretos] + [encuadre/lente] + [luz] + bloque de estilo fijo** (ver ESTILO-ANIMACION.md).
2. Generar 4 variantes por plano → elegir 1 → si falla, corregir prompt (no forzar con 20 intentos).
3. Revisión de anacronismos (lista negra: patatas/tomates/maíz en la Europa medieval, cristales en ventanas de casas pobres, botones metálicos modernos, gafas antes de c. 1300, armaduras de placas completas antes de finales del XIV, etc.).
4. Upscale 2× (Real-ESRGAN) solo de las aprobadas.
5. Guardar prompt + seed en `prompts.csv` (reproducibilidad y prueba de autoría).

## 7. Montaje en DaVinci Resolve

- Proyecto 1920×1080, 24 fps (look cine). Si el equipo lo permite, línea de tiempo 3840×2160 para mejor bitrate en YouTube.
- Pistas: V1 escenas, V2 gráficos/ledger, V3 grano/viñeta/overlays · A1 voz, A2 ambientes, A3 SFX, A4 música.
- Primero montar sobre la voz (radio edit), después vestir con planos.
- Fairlight: *ducking* de música con sidechain a la voz; bus master con limitador a −1 dBTP; medir −14 LUFS integrado.
- Exportar: H.264/H.265, 1080p, 24 fps, 16–20 Mbps (1080p) o 40–50 Mbps (4K), audio AAC 320 kbps. En Linux: DNxHR HQ + `ffmpeg -c:v libx264 -crf 17 -preset slow -c:a aac -b:a 320k`.

## 8. Checklist de calidad antes de publicar

- [ ] Todas las cifras con fuente en la descripción.
- [ ] Ninguna conversión inventada a moneda actual.
- [ ] Ningún texto ilegible/fantasma dentro de imágenes IA.
- [ ] Ninguna mano/cara deformada visible.
- [ ] Ningún plano repetido (salvo recursos de marca).
- [ ] Licencias de música y SFX anotadas en `LICENCIAS.txt` + atribuciones en la descripción.
- [ ] Subtítulos revisados.
- [ ] Mezcla −14 LUFS; voz siempre inteligible.
- [ ] Hook visto por alguien externo: ¿quiere seguir viendo a los 30 s?
- [ ] Casilla de "contenido alterado o sintético" marcada si aplica (recreaciones realistas).
