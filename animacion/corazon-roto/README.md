# ¿Por qué duele ver a tu ex con otro? (versión 2, dibujada en código)

Vídeo vertical 1080×1920, 57,6 s. Hecho con la skill `javascript-animation` (y `soundtrack`): cada
fotograma se dibuja en un `<canvas>` con JavaScript, sin imágenes ni fuentes cargadas, y la música
se sintetiza en la propia página con Web Audio.

- `corazon-roto.html`: la película entera (ábrela en un navegador; haz clic para oír la música).
- `parts/`: las piezas con las que `build.py` monta el HTML (cabecera, librería de dibujo del
  starter de la skill, película y partitura). Edita aquí y ejecuta `python3 build.py`.
- Final: `publicados/corazon-roto-v2.mp4` (dibujo + música + narración).

## Aspecto

Un cuaderno de anatomía de un corazón roto: tinta sepia que "hierve" (línea redibujada 7,5 veces
por segundo), sombreado a plumilla sobre papel cálido y **un solo color que importa**: el rojo del
corazón, que también es el **hilo rojo** que une todos los dibujos de la página. El ocre es el
sistema nervioso / la química; el azul pizarra, la clínica. Al final la cámara se aleja y se ve la
página completa: toda la cadena unida por el hilo.

Música: re menor, caja de música sobre un pad de cuerda, un latido que va y viene; se para cuando
"el corazón se rompe de verdad" y termina en re mayor cuando el corazón está cosido.

## Storyboard

| # | Tiempo | Dibujo | Qué pasa | Sonido |
|---|---|---|---|---|
| 1 | 0–4,7 s | Él y, al fondo, tu ex con otro | Título escrito a mano; la cámara entra al corazón, que se agrieta y se parte en "golpe" | crack, partir |
| 2 | 4,7–10,5 | Escáner, "2011" | El paciente entra en el escáner; corazón roto encima ("recién dejado") | zumbido, tic |
| 3 | 10,5–21,3 | Cerebro | Se clava la foto del ex; zonas en rojo; aparece una vela y ambas flechas apuntan a "las mismas zonas"; luego el circuito de recompensa en ocre ("el mismo de las adicciones") | chincheta, crecida, chisporroteo, campanitas |
| 4 | 21,3–29,6 | Gotero de "amor" | El tubo se corta, el corazón se vacía (gris, "ABSTINENCIA"); el tubo se engancha al corazón de la pareja ("tu dosis") | tijera, golpe sordo, enchufe |
| 5 | 29,6–36,7 | Figura anatómica | Nudo que aprieta el corazón; el nervio vago se dibuja del tronco cerebral al corazón y al estómago | crujido de cuerda, chispazo |
| 6 | 36,7–47,8 | Electrocardiograma → takotsubo | El trazo se vuelve caótico; "síndrome del corazón roto"; el corazón se abomba como una vasija para pulpos; adrenalina entrando | pitidos, alarma, vasija, efervescencia |
| 7 | 47,8–55,9 | Corazón cosido, calendario | El hilo rojo cose el corazón, vuelve el color, pasan los días; reaparece la foto y el corazón da un pinchazo | puntadas, páginas, disonancia |
| 8 | 55,9–57,6 | Página completa | La cámara se aleja: todos los dibujos unidos por el hilo | — |

Un medidor de "dolor" en la esquina sube y baja a lo largo de la historia.

## Comprobaciones (las de la skill)

- `asset-audit.mjs`: CLEAN (no carga ni incrusta nada).
- `layout-check.mjs`: CLEAN (ningún texto choca con otro texto ni con un objeto clave).
- `sync-check.mjs`: 7/7 cortes en el tiempo fuerte, sin sobresaltos de volumen.
- Revisión a ojo: hoja de contactos y un fotograma por acción del storyboard.

## Narración

La voz es la grabación sintética de la versión 1 (`public/corazon/l1..l9.wav`, Piper, voz
es_ES davefx). La página no la carga (es "cero assets"): se mezcla después con ffmpeg, con la
música bajando automáticamente cuando habla la voz (sidechain). Los tiempos de cada palabra
(`src/CorazonRoto/timing.json`) están dentro de la página como datos, así que los dibujos, los
subtítulos y la música están cortados a la voz.

## Fuentes de los datos

- Fotos del ex y zonas del dolor físico: Kross, Berman, Mischel, Smith y Wager (2011),
  *Social rejection shares somatosensory representations with physical pain*, PNAS 108(15).
  Compararon ver la foto de la expareja con un estímulo de calor doloroso en el brazo.
- Amor, recompensa y adicción tras un rechazo: Fisher, Brown, Aron, Strong y Mashek (2010),
  *Reward, addiction, and emotion regulation systems associated with rejection in love*,
  Journal of Neurophysiology 104(1).
- Nervio vago: conecta el tronco cerebral con el corazón y el aparato digestivo (fisiología básica).
- Síndrome del corazón roto (miocardiopatía de takotsubo): Wittstein et al. (2005),
  *Neurohumoral features of myocardial stunning due to sudden emotional stress*, NEJM 352(6).
  El nombre viene de la vasija japonesa para pescar pulpos (*tako-tsubo*), por la forma que toma
  el ventrículo izquierdo.
