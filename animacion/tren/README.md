# El tren de las 3:17

Corto de terror vertical (1080×1920, 95,7 s), narrado en segunda persona, con subtítulos arriba que
se van construyendo palabra a palabra. Lo hice con la skill `javascript-animation` (y `soundtrack`).
Cada fotograma se dibuja con JavaScript en un `<canvas>`, sin imágenes. La música y los efectos se
sintetizan con Web Audio.

- `tren.html` es la película entera: ábrela en un navegador y haz clic para oír el sonido.
- `parts/` contiene las piezas: cabecera, librería de dibujo, película y partitura. Edítalas y
  ejecuta `python3 build.py`.
- El vídeo final, con dibujo, música y narración, está en `publicados/tren-317.mp4`.
- El guion está en `content/tren-guion.txt`. La voz está en `public/tren/l1..l17.wav`.
- `timing.json` tiene los tiempos por palabra y lo genera `scripts/voz-timing.py`.

## Formato

El formato está tomado del vídeo de referencia: noche, lluvia, conos de luz, un reloj, narración
en "tú" y un final abierto. La historia, el mundo y los personajes son nuevos.

- **Voz:** no es la del vídeo original, porque no se clona la voz de otro creador. Es nuestra voz
  sintética en español (Piper, es_ES davefx), más lenta y grave, con un poco de eco.

## Aspecto

- Noche *low-poly*: montañas facetadas en capas con paralaje, lluvia y niebla.
- Un solo color cálido, la luz de sodio. El rojo se reserva para el peligro: el reloj, el paso a
  nivel y los ojos del final.
- El impermeable amarillo es el vigilante, y también su doble.

## Storyboard

| Tiempo | Plano | Sonido |
|---|---|---|
| 0–4,7 | Valle general; un tren cruza con las ventanas apagadas | lluvia, trueno, traqueteo |
| 4,7–13,8 | Travelling del tren; la fábrica; tú en la garita | reloj, traqueteo |
| 16,2–26,5 | Cartel con la regla, línea a línea; reloj a las 3:16; garita bajo la lluvia | tic-tac |
| 27,8–35,7 | Coche parado en la carretera de la montaña, con los faros encendidos | lluvia |
| 35,7–43,5 | 3:17, silbato, paso a nivel en rojo; la fábrica se apaga ventana a ventana | silbato, campana, golpes de luz |
| 43,5–51,4 | Todo a oscuras menos los faros; el tren frena con chispas justo delante del coche | chirrido de frenos |
| 51,4–68,9 | Se abre la puerta del coche y baja alguien con tu chaqueta, tu linterna y tu cara (reflejada en la ventanilla); se gira y te mira | puerta, pasos, golpe |
| 68,9–78,8 | Se enciende una ventana, y otra, y otra; en todas hay siluetas de pie | clics |
| 78,8–86,0 | Tu móvil: "Número desconocido", "Te toca.", "Baja." | vibración, mensajes |
| 86,0–95,7 | La puerta de la fábrica está abierta; aparece una silueta de ojos rojos. "Continuará…" | crujido, golpe |

## Comprobaciones (las de la skill)

- `asset-audit.mjs`: CLEAN.
- `layout-check.mjs`: CLEAN, sin choques de texto.
- `sync-check.mjs`: los 25 cortes caen en el tiempo fuerte y ninguno da un salto brusco de volumen.
- Revisión a ojo: hoja de contactos y fotogramas sueltos de cada acción.
