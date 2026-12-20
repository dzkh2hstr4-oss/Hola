# PILOTO — EP01 "Could You Get Rich Owning a Medieval Castle?" (cold open, 77 s)

**Archivo final:** `THE-HIDDEN-ECONOMY_EP01_piloto_1080p.mp4`
1920×1080 · 24 fps · H.264 ~7,6 Mbps · AAC 320 kbps · **−14,0 LUFS integrados, pico −1,5 dBTP** · 77,5 s · sin marcas de agua · coste: **0 €**.

Contenido: cold open del asedio de Rochester (1215) → orden escrita de los cerdos → diagrama animado de la mina → pregunta central → ident de marca → apertura del libro de cuentas con la primera cifra real (Orford, £1.413, Pipe Rolls) → título del episodio.

## 1. Cómo se hizo (todo gratis, reproducible)

| Fase | Herramienta (licencia) | Qué se hizo |
|---|---|---|
| Imágenes | **FLUX.1 [schnell]** (Apache 2.0) en el Space oficial gratuito de Hugging Face | 8 imágenes 1344×768; 3 aprobadas, 5 descartadas (anacronismos o incoherencias) |
| Retoque | Python/Pillow | Eliminada una antena metálica moderna que la IA había colocado junto a la torre |
| Animación 2.5D | **Depth Anything V2 Small** (Apache 2.0, ONNX en CPU) + `parallax.py` (propio) | Mapas de profundidad → dolly in/out, travelling y push-in con curvas *ease*, a 1080p |
| Narración | **Kokoro-82M** (Apache 2.0), voz `bm_george`, velocidad 0,9, ONNX en CPU | 18 frases generadas por separado con pausas controladas |
| Control de voz | **faster-whisper** (MIT) | Transcripción de comprobación: 100 % de las frases reconocidas correctamente |
| Música | `audio_piloto.py` (composición propia por síntesis) | 4 cues: "Siege" (drone + tambor que se acelera), "Question", ident, "Ledger" (arpegio pulsado) |
| Efectos | `audio_piloto.py` (síntesis propia) | Viento, pluma, fuego, picos, retumbo, derrumbe, moneda, whoosh, página |
| Mezcla | FFmpeg | Compresión de voz, *ducking* de música por sidechain, loudnorm a −14 LUFS en dos pasadas |
| Gráficos y montaje | **Remotion** (gratis hasta 3 personas) — `src/HiddenEconomy/Pilot.tsx` | Orden escrita, diagrama de mina, libro de cuentas, ident, etalonaje común, grano, viñeta |
| Tipografías | Cinzel, Cormorant Garamond, Inter (SIL OFL) | — |
| Subtítulos | `subtitulos_EN.srt`, `subtitulos_ES.srt` | Generados desde los tiempos reales de la narración |

**Derechos:** imágenes generadas con modelo Apache 2.0; música y efectos son obra propia sintetizada (sin riesgo de Content ID); fuentes OFL; voz Kokoro Apache 2.0. Todo compatible con monetización.

### Reproducir / modificar
```bash
# 1. Voz (Kokoro ONNX): ver narracion.json  → voz.wav + tiempos_narracion.json
# 2. Planos 2.5D
python3 parallax.py imagen.jpg profundidad.png plano.mp4 --dur 7 --move dolly_in --amp 0.05 --zoom 0.07
# 3. Música + efectos sincronizados con la voz
python3 audio_piloto.py --timing tiempos_narracion.json --total 77.5 --out-music music.wav --out-sfx sfx.wav
# 4. Montaje (desde la raíz del repo; assets en public/the-hidden-economy/pilot/)
npx remotion render HiddenEconomy-Pilot-EP01 video.mp4 --muted
# 5. Mezcla final y loudnorm con FFmpeg (ver PRODUCCION.md §7)
```

## 2. Lo que NO se pudo hacer con 0 € en este entorno (y cómo hacerlo tú)

1. **Cuota de GPU gratuita agotada tras 8 imágenes.** El Space de FLUX y el de Wan 2.2 comparten la cuota diaria ZeroGPU de una cuenta gratuita de Hugging Face. Por eso faltan los planos de recreación de *mensajero, cerdos, túnel, fuego en la mina y derrumbe real*; los sustituí por un **diagrama de archivo animado**, que encaja con el estilo del canal pero no sustituye a una recreación.
   → **Solución gratuita:** generar a lo largo de varios días (la cuota se renueva), o en tu PC con ComfyUI si tienes GPU NVIDIA de 8 GB+, o en Kaggle Notebooks (cuota semanal gratuita de GPU). Los prompts exactos de esos planos están en `EPISODIO-01-PROMPTS.md` (S01-05 a S01-10).
2. **Sin vídeo IA (Wan 2.2).** Misma cuota. Todo el movimiento es parallax 2.5D (que, bien hecho, es lo que más se usa en documentales de este tipo). Wan 2.2 aportaría movimiento interno: humo, llamas, personas.
   → En local: Wan 2.2 TI2V-5B con ComfyUI (8 GB VRAM con *offloading*).
3. **Generación local de imágenes en CPU** (FLUX cuantizado): bloqueada en esta sesión; en un PC propio es posible pero muy lenta sin GPU (decenas de minutos por imagen).

## 3. Evaluación de calidad (autocrítica de productora)

**Puntuación global: 6,5 / 10 como pieza profesional. Suficiente para validar el estilo; NO suficiente para publicar como episodio 1 tal cual.**

| Aspecto | Nota | Comentario |
|---|---|---|
| Guion y hook | 9 | Gancho fuerte, verificable (orden del 25 nov. 1215), pregunta clara, sin datos inventados |
| Narración | 7 | Kokoro es claro y natural (Whisper lo transcribe sin errores) pero algo uniforme en emoción. Una voz humana grabada con cuidado subiría la calidad y refuerza la "originalidad" ante YouTube |
| Imagen (recreaciones) | 7 | Look cinematográfico coherente (niebla, luz de vela, grano). Pero solo 3 imágenes aprobadas para 77 s → el castillo se repite y faltan planos de acción |
| Coherencia histórica | 7 | Corregidos: antena moderna, bolígrafo moderno, hombreras de placas (descartadas). Rochester real tiene torre cuadrada de 4 torretas: la imagen es una aproximación, no una reconstrucción exacta |
| Animación | 6,5 | Parallax 2.5D suave y sin artefactos visibles, sin zooms lineales. Falta movimiento interno (llamas, humo, personas) que daría Wan 2.2 |
| Gráficos (pergamino, mina, ledger, ident) | 7,5 | Limpios y con identidad propia. El diagrama de la mina es funcional pero sencillo; en producción final debería ir **después** de la recreación real del derrumbe, no en su lugar |
| Sonido | 7 | Mezcla correcta (−14 LUFS, voz siempre inteligible). Música y efectos sintetizados son seguros pero menos ricos que una buena pista orquestal de la YouTube Audio Library + efectos de Sonniss |
| Ritmo | 7 | Cambio visual cada 5–8 s; el tramo del diagrama (15 s) es algo largo |

### Qué falta para llegar a 8,5–9 / 10 (todo gratis)
1. Generar los 6 planos de recreación que faltan (S01-02, S01-05 a S01-10) y animar 3–4 con Wan 2.2.
2. Narración con voz humana (Audacity + DeepFilterNet) o, si se mantiene Kokoro, editar entonación frase a frase.
3. Sustituir la música sintetizada por una pista cinematográfica de la YouTube Audio Library y efectos reales de Sonniss/Freesound CC0.
4. Reducir el diagrama a 6–8 s, intercalado con la recreación.
5. Incluir 1 imagen de archivo real (Pipe Roll o penique de Enrique II en dominio público) en la apertura del libro de cuentas.

**Veredicto:** el piloto demuestra que el sistema funciona de principio a fin con 0 € y que la identidad visual es premium y reconocible. Antes de producir el documental completo, recomiendo cerrar el punto 1 (imágenes que faltan) y decidir el punto 2 (tu voz o IA): son los dos que más separan este piloto de una productora profesional.
