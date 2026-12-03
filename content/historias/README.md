# Historias «¿Qué haces?» (terror en 2ª persona + elección A/B)

Formato: historia narrada en segunda persona, escenas 3D low‑poly de noche, subtítulos
palabra a palabra arriba, ondas cuando algo suena, y al final dos tarjetas **A / B** +
«Sígueme para ver cómo sigue».

## Crear un vídeo

```bash
python3 scripts/historia.py <id>          # voz + sonido + render -> historias/<id>.mp4
python3 scripts/historia.py <id> --no-render   # solo voz, tiempos y mezcla
```

La voz es Piper (`es_ES-davefx-medium`, gratis y local; se descarga sola la primera vez).
El efecto de sonido, el dron de fondo y la mezcla se generan en el propio script.

## Guion (`content/historias/<id>.json`)

Lista de `shots` (planos). Cada plano dura lo que tarda en decirse su texto.

| campo | qué es |
|---|---|
| `scene` | `bedroom`, `hallway`, `landing`, `street`, `facade` |
| `cam` | preset de cámara (`CAMS` en `src/Historia/scenes.tsx`), p. ej. `bedroom.top`, `hallway.low`, `street.figure` |
| `params` | cosas de la escena (abajo) |
| `lines` | frases del narrador. `*palabras*` = resaltadas con caja negra |
| `sfx` | `{"n": nombre, "l": nº de frase, "o": segundos}`: `steps knock3 knock1 creak drip ring alert buzz msg static whoosh hit heart intercom elevator click breath` |
| `rings` | ondas: `{"color": "white"/"red", "x": %, "y": %, "l"?, "until"?}` |
| `overlay` | `phone` (modos `chat`, `call`, `alert`), `monitor` (cámara nocturna con otra escena dentro), `note` (papel escrito), `peephole` (mirilla), `choice` (final A/B) |
| `shake`, `flash`, `hold` | temblor, destello al entrar, segundos extra |

Parámetros útiles: dormitorio `phone` (`red|blue|green|off`), `ringing`, `monitor: "on"`,
`ceiling`, `led`, `figure: [x,y,z]`, `roomLight`, `empty`, `sink`; pasillo `under` (luz bajo
la puerta), `feet`, `note`, `figure: z`, `intercom: "on"`, `chain`; rellano `light`, `flicker`,
`elevator`, `figure`; calle `figure`, `figurePhone`, `pyjama`, `lampsOff: [t0,t1]`, `allOff`,
`phones`; fachada `mine: [col,fila]`, `mineOffAt`, `phones`, `open`, `openFigure`, `portal`.

Reglas del formato: la **primera frase es el gancho** (algo imposible, en 1 segundo), frases
cortas, un giro cada 10‑15 s, y cerrar con un dilema donde las dos opciones dan miedo.
