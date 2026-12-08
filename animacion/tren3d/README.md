# El tren de las 3:17 (versión 3D)

Esta es la versión 3D del corto de terror vertical (1080×1920, unos 82 s). Imita el aspecto del vídeo
de referencia:

- un mundo 3D de noche, con hierba, focos y conos de luz;
- lluvia y niebla;
- cámara al hombro, a menudo en primera persona: tus manos sobre la mesa de la garita, el cartel
  en la pared, el reloj, tu móvil y la linterna mientras caminas hacia la puerta;
- subtítulos arriba que se escriben palabra a palabra.

Todo se genera con código. La escena es three.js, metido dentro de la propia página, así que no se
carga ningún archivo. Los relieves, las texturas (hierba, carretera, cartel, reloj, pantalla del
móvil), los personajes, el tren, el coche y la fábrica se construyen en JavaScript. La música y los
efectos se sintetizan con Web Audio.

## Archivos

- `tren3d.html`: la película. Se monta con `python3 build.py` a partir de `parts/`.
- `parts/three.js`: three.js (con `Reflector`) empaquetado con esbuild. Para regenerarlo:
  `npm i && npx esbuild three-entry.js --bundle --minify --format=iife --outfile=parts/three.js`.
- `parts/film.js`: el mundo, los planos, los personajes y los subtítulos.
- `parts/score.js`: el sonido.
- `timing.json`: los tiempos de cada palabra de la narración.
- El vídeo final, con imagen, música y voz, está en `publicados/tren-317-3d.mp4`.

## Voz

La voz es nueva: Kokoro (modelo neural local, voz masculina española "Alex"). Es un poco más lenta
y grave, con algo de sala.

- La genera `scripts/voz-kokoro.py` y los audios están en `public/tren3d/`.
- Los tiempos de cada palabra salen de Whisper (`scripts/voz-timing.py --whisper`).
- No es la voz del vídeo original: la voz de otro creador no se clona.

## Comprobaciones

- `layout-check.mjs`: CLEAN.
- `asset-audit.mjs`: la página no hace ninguna petición de red. Los avisos estáticos son código de
  cargadores (`fetch`, `URL`) que trae dentro three.js y que esta página nunca llama.
- `sync-check.mjs`: los cortes caen en el tiempo fuerte de la música.
