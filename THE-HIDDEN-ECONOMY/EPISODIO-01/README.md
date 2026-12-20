# EPISODIO 01 — versión completa animada por código (≈ 20 min, 1080p)

**Could You Get Rich Owning a Medieval Castle?** — 20:18, 1920×1080, 24 fps, 290 planos.
Coste: **0 €**. Sin imágenes de IA, sin bancos de imágenes, sin música de terceros: todo lo que se ve y se oye está generado por código propio, así que no hay ninguna licencia que verificar ni reclamación de Content ID posible (salvo la voz, ver abajo).

## Qué ha cambiado respecto al piloto

| Problema del piloto | Solución en esta versión |
|---|---|
| Fotos fijas durante muchos segundos | 290 planos animados; duración media **4,2 s** por plano (el más largo dura 7,9 s, sin contar la pantalla final) |
| Zoom sobre una imagen como único movimiento | Cámara virtual con **parallax real** por capas (cielo, colinas, castillo, figuras, primer término) y 11 movimientos (push, pull, paneos, rise, sink, drift…) |
| Nada se movía dentro del plano | Figuras articuladas (caminan, golpean, cavan, cargan), caballos, cerdos, bueyes, carros, barcos, trabuquetes que disparan, grúa de rueda, humo, fuego, lluvia, nieve, pájaros, niebla |
| Principio lento | Primer fotograma ya en movimiento: asedio nocturno de Rochester con trabuquete y hogueras; **6 planos distintos en los primeros 20 s y 9 en los primeros 30 s** |
| Mapas inexistentes | Mapa real (Natural Earth, dominio público) con zoom Inglaterra → condado, chinchetas, rutas y flujos animados |
| Cifras dichas sin apoyo visual | Libro de cuentas que se escribe solo, monedas en 3D, barras, balanza, contador, ábaco del Exchequer, tarjas que se cortan, Pipe Rolls que se desenrollan, carta de 1215 |
| Música genérica y sin sincronía | Partitura **original** sintetizada por capítulo + ambientes + efectos sincronizados con la animación + silencios dramáticos |

## Arquitectura

```
src/HiddenEconomy/doc/
  lib.tsx          cámara/parallax, cielo, colinas, niebla, partículas, fuego, humo, rótulos, grano, papel, viñeta
  actors.tsx       figuras articuladas, caballos, cerdos, bueyes, carros, barcos, trabuquete, grúa, estandartes, moneda 3D
  castles.tsx      8 castillos (Rochester, Orford, Dover, Gaillard, Conwy, Kenilworth, Framlingham, torre genérica)
                   con construcción progresiva, derrumbe, ruina e incendio
  scenes1.tsx      escenas "de mundo": paisaje, mina, cerdos, obra, oficios, transporte, estaciones, guarnición,
                   caballeros, señorío (mercado, molino, tribunal, rentas…), ejércitos, rey, campamento
  scenes2.tsx      escenas "de explicación": writ, libro de cuentas, monedas, unidades £/s/d, Exchequer, tarjas,
                   Pipe Rolls, barras, Magna Carta, cálculo, máquina, planta, sección, balanza, mapa, capítulos, final
  Documentary.tsx  monta shots.json en una línea de tiempo con fundidos
  shots.json       los 290 planos (generado)
  timeline.json    tiempos reales de cada frase de la voz
  map.json         costas simplificadas (Natural Earth 1:10m, dominio público)

THE-HIDDEN-ECONOMY/EPISODIO-01/tools/
  shots.py         guion visual: frase → planos (escena + parámetros + cámara). Edita aquí y regenera.
  build_map.mjs    proyecta Natural Earth a map.json (d3-geo)
  simplify_map.py  simplifica el mapa
  stills.mjs       renderiza fotogramas sueltos para revisión (hojas de contactos)
  audio_ep01.py    música + ambientes + efectos + mezcla con ducking
  srt_ep01.py      subtítulos EN (por frase) y ES (del guion traducido)
```

## Cómo reproducirlo (todo gratis)

```bash
npm install
# 1. Planos
python3 THE-HIDDEN-ECONOMY/EPISODIO-01/tools/shots.py .
# 2. Vídeo (≈ 45 min en 4 núcleos)
npx remotion render src/index.ts HiddenEconomy-EP01-Full out/video_muted.mp4 --muted --concurrency=4 --crf=17
# 3. Audio (≈ 1,5 min): la voz Kokoro (Apache-2.0) ya ensamblada está en EP01_voz_kokoro.flac
python3 THE-HIDDEN-ECONOMY/EPISODIO-01/tools/audio_ep01.py . THE-HIDDEN-ECONOMY/EPISODIO-01/EP01_voz_kokoro.flac out/audio
ffmpeg -i out/audio/mix.wav -af "volume=10.8dB,alimiter=limit=0.78:attack=3:release=60:level=disabled" out/audio/final.wav
# 4. Unión final
ffmpeg -i out/video_muted.mp4 -i out/audio/final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart out/EP01_1080p.mp4
# 5. Subtítulos
python3 THE-HIDDEN-ECONOMY/EPISODIO-01/tools/srt_ep01.py . THE-HIDDEN-ECONOMY/EPISODIO-01
```

Previsualizar o retocar un plano: `npx remotion studio` → composición `HiddenEconomy-EP01-Full`.

## Sonido

- **Voz:** Kokoro-82M (licencia Apache-2.0, uso comercial permitido), voz `bm_george`, 0,9×.
- **Música:** compuesta y sintetizada por código (`audio_ep01.py`): pads, cuerdas en trémolo, laúd (Karplus-Strong), campanas y timbales. Un carácter por capítulo (tenso en el asedio, curioso en las explicaciones, majestuoso en los grandes castillos, rítmico en los oficios, oscuro en la ruina). **Es obra propia: sin licencias ni Content ID.**
  - Se intentó usar Incompetech (CC BY): el servidor no respondió desde este entorno. Wikimedia Commons, Internet Archive, Free Music Archive, Pixabay y Freesound están bloqueados por la red del entorno de trabajo. Si quieres música orquestal grabada, la mejor opción gratuita es la **Biblioteca de audio de YouTube** (descárgala tú desde YouTube Studio y sustituye `music.wav`).
- **Silencios dramáticos:** la música desaparece en "To burn.", "It works.", "The tower's corner fell." y "No. Not from the castle.", y vuelve con un golpe de timbal.
- **Ambientes:** viento, fuego, lluvia, multitud de mercado, agua del molino, sala interior, fragua.
- **Efectos sincronizados:** disparos de trabuquete al ritmo de la animación, picos en la mina, derrumbe, cerdos, pluma y páginas en los documentos, monedas, ábaco, cincel en las tarjas, cascos de caballo, crujidos de carro, martillo y yunque, golpes de capítulo.
- **Mezcla:** la música baja automáticamente ≈ 18 dB bajo la voz (ducking por envolvente) y sube en las pausas. Sonoridad final **−14 LUFS integrados, pico ≤ −1,2 dBTP** (estándar YouTube).

## Subtítulos

- `EP01_subtitulos_EN.srt` — 246 entradas, una por frase, con los tiempos reales de la voz.
- `EP01_subtitulos_ES.srt` — traducción del guion, alineada a las mismas frases.

## Archivos que no están en Git

El MP4 final (≈ 1 GB) supera el límite de GitHub. Se entrega aparte; para regenerarlo, sigue los pasos de arriba.

## Revisión de calidad (QA) y evaluación honesta

**Revisado:** las 290 imágenes centrales de cada plano (10 hojas de contactos antes del render), un fotograma cada 10 s del vídeo final, los primeros 30 s fotograma a fotograma y la sincronía de los dos derrumbes con la voz. Corregido antes del render: un sol que tapaba el título, un rótulo ilegible sobre los acantilados de Dover, un barco fuera de cuadro, un primer plano de la Carta Magna que cortaba la cláusula, un contador cortado, cerdos invisibles de noche, polvo con aspecto de globos, libros de cuentas vacíos y una balanza sin castillo.

**Nota: 7,5/10.** Ya parece un documental animado de verdad y no una presentación.

Lo que funciona:
- Hay movimiento en todo momento: cada plano dura de media 4,2 s y ningún plano supera los 8 s (salvo la pantalla final).
- El estilo es coherente de principio a fin ("grabado vivo / teatro de sombras").
- Cada cifra tiene su propio apoyo visual.
- El sonido está sincronizado con la imagen y los silencios están colocados con intención.
- La sonoridad (−14 LUFS) es la estándar de YouTube.
- No hay ningún riesgo de derechos.

Lo que aún lo separa de una productora de primer nivel:
1. **Personajes simples.** Las siluetas se mueven bien, pero no tienen rostro ni ropa detallada. Es una elección de estilo (como Kurzgesagt u OverSimplified, pero en tono histórico), no realismo.
2. **Planos de explicación repetidos.** El libro de cuentas aparece en 33 planos. Es el hilo de marca del canal, pero en el episodio 2 conviene alternarlo con más reconstrucciones.
3. **Música sintetizada.** Es correcta y adapta su carácter a cada capítulo, pero no suena a orquesta real. Mejora gratuita: pistas de la Biblioteca de audio de YouTube.
4. **Voz de IA (Kokoro).** Es natural, pero tiene menos matices que un narrador humano. Si la grabas tú, este es el salto de calidad más grande.
5. **Cifras `[VERIFICAR]` del guion.** Hay que confirmarlas antes de publicar (ver `EPISODIO-01-GUION.md`, A.3).
