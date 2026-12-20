# EPISODIO 01 — PROMPTS DE IMAGEN Y ANIMACIÓN

## 0. Configuración común

**Modelo de imagen:** FLUX.1 [schnell] (Apache 2.0) — 4 pasos, CFG 1 (schnell no usa CFG), 1344×768 (16:9) → upscale 2× con Real-ESRGAN.
Alternativa: Qwen-Image (Apache 2.0), 1664×928, 30–50 pasos.
**Modelo de vídeo:** Wan 2.2 TI2V-5B (Apache 2.0), image-to-video, 1280×704, 24 fps, ~121 frames (5 s).

**Bloque de estilo `[STYLE]`** (pegar al final de cada prompt de imagen):
```
cinematic historical realism, 35mm film still, natural motivated lighting, warm candlelight and cool shadows, muted earthy palette, fine film grain, shallow depth of field, authentic 12th-century English materials, no text, no watermark
```
**Prompt negativo `[NEG]`** (Qwen-Image/SDXL; FLUX schnell ignora el negativo → incluir "no text" en positivo):
```
fantasy, glossy armor, plate armor, plastic skin, oversaturated, cartoon, anime, text, letters, watermark, logo, modern objects, glass windows in peasant houses, extra fingers, deformed hands, symmetrical perfect face
```
**Bloque de movimiento `[MOTION]`** (final de cada prompt de vídeo):
```
cinematic, realistic, subtle natural motion, stable camera, no morphing, no flicker
```

**Precisión histórica (s. XII, Inglaterra):** cotas de malla y yelmos cónicos/de nasal (no armaduras de placas), túnicas de lana, capas con fíbula, sin botones metálicos, castillos de piedra caliza clara recién labrada (no ruinas), herramientas de hierro y madera.

## 1. Fichas de personaje (coherencia)

| Personaje | Descripción fija (copiar literal) | Cómo filmarlo |
|---|---|---|
| **KING JOHN** (S01) | `a stern English king in his late 40s, short reddish-brown beard, dark wool cloak with fur trim, simple gold circlet, rings on fingers` | Perfil o espaldas, cara en sombra |
| **HENRY II** (S04) | `a stocky English king in his 30s, close-cropped reddish hair and short beard, practical riding tunic in deep red wool, plain gold circlet` | Contraluz de ventana, perfil |
| **HUGH BIGOD** (S04, S09) | `a powerful Anglo-Norman earl in his 60s, grey beard, weathered face, heavy blue wool mantle with fur collar, sword belt` | Medio cuerpo, cara a media luz |
| **RICHARD I** (S05) | `a tall English king in his late 30s, reddish-blond hair, mail hauberk under a red surcoat, seen from behind` | Siempre de espaldas |
| **THE SCRIBE** (marca) | `close-up of a medieval scribe's hands, ink-stained fingers, plain brown wool sleeves, holding a goose-feather quill` | Solo manos. NUNCA cara |

Guardar la mejor imagen de cada personaje como **referencia** (IP-Adapter en ComfyUI) y reutilizar seed.

---

## 2. Prompts por plano

> Formato: **IMG** = prompt de imagen (+ `[STYLE]`). **VID** = prompt de movimiento (+ `[MOTION]`). Planos de capa C/D (Ledger, mapas) se construyen en Remotion/Fusion: ver sección 3.

### S01 — Cold open

**S01-01** IMG: `wide establishing shot of a massive square Norman stone keep at Rochester rising above a misty river at dawn, siege camp smoke drifting in the foreground, crows in the grey sky, November 1215` [STYLE]
VID: `very slow dolly in toward the keep, smoke drifts slowly, crows circle in the distance` [MOTION]

**S01-02** IMG: `soldiers in mail and padded gambesons beside a wooden trebuchet in a muddy siege camp, light rain, grey morning, 13th century England` [STYLE]
VID: `slow lateral tracking shot to the right, rain falls, soldiers adjust ropes on the siege engine` [MOTION]

**S01-03** IMG: [KING JOHN] `seen in profile in shadow inside a candlelit canvas tent, dictating to a kneeling scribe writing on parchment at a small wooden table` [STYLE]
VID: `static camera, candle flames flicker, the scribe writes, the king gestures slightly` [MOTION]

**S01-04** IMG: [THE SCRIBE] `extreme close-up of a quill writing on parchment by candlelight, ink glistening, illegible marks, macro shot` [STYLE]
VID: `slow push in, the quill moves across the parchment leaving ink` [MOTION]

**S01-05** IMG: `a lone messenger on horseback galloping out of a siege camp along a muddy road at dawn, cloak flying, 13th century England` [STYLE]
VID: `tracking shot following the rider, mud splashes, cloak flutters` [MOTION]

**S01-06** IMG: `a muddy medieval pen with several large fat pigs, two peasants in wool tunics driving them with sticks, overcast light, English farmyard 1215` [STYLE]
VID: `static camera, pigs move and grunt, peasants push them toward a gate` [MOTION]

**S01-07** IMG: `inside a narrow mining tunnel dug under a stone castle tower, rough wooden props holding up the earth ceiling, miners crouching with torches, dirt walls, 1215` [STYLE]
VID: `slow dolly in along the tunnel, torchlight flickers, dust falls from the ceiling` [MOTION]

**S01-08** IMG: `wooden props in a dark tunnel catching fire, burning animal fat sputtering, orange flames climbing the timber, smoke` [STYLE]
VID: `static camera, flames grow and spread along the props, smoke rises` [MOTION]

**S01-09** IMG: `exterior wide shot of the corner of a massive Norman stone keep cracking and collapsing in a cloud of dust and smoke, siege camp in foreground, overcast` [STYLE]
VID: `slight handheld shake, the corner of the tower crumbles and falls, dust billows outward` [MOTION]
> Si Wan no logra el derrumbe: usar S01-09 como imagen estática + partículas de polvo de Fusion + sonido. Es preferible a un derrumbe deformado.

**S01-10** IMG: `a ragged gap in a stone tower wall after a collapse, dust settling, shafts of pale light through the opening, rubble below` [STYLE]
VID: `slow dolly out, dust particles float in the light beams` [MOTION]

**S01-11** IMG: `an empty open leather-bound ledger with blank parchment pages on a dark oak desk, a single candle, quill in an inkpot, deep shadows` [STYLE]
VID: `slow push in, candle flame flickers` [MOTION]

### S02 — Ident y promesa

**S02-03** IMG: `still life on a dark wooden table: a small pile of medieval silver pennies, a block of carved limestone, an iron chisel, a timber beam, candlelight` [STYLE]
VID: (parallax P) — sin vídeo IA.

**S02-04** IMG: `a stone castle under construction in summer, wooden scaffolding, workers carrying stones, a treadwheel crane, blue sky, 12th century England` [STYLE]
VID: `slow dolly out revealing the whole building site, workers move, dust in sunlight` [MOTION]

**S02-05** IMG: [THE SCRIBE] `hands opening a large leather-bound ledger on an oak desk, candlelight, parchment pages` [STYLE]
VID: `static camera, the hands open the book and turn a page` [MOTION]

### S03 — Pounds you could never hold

**S03-03** → Preferir **archivo real** (penique de Enrique II, Open Access). Si no hay licencia segura: IMG: `macro photograph of a single worn medieval English silver penny with a crowned king's bust and a cross on the reverse, on black velvet, rim light` [STYLE]

**S03-04** IMG: `close-up of a peasant's rough open palm holding three small thin silver pennies, blurred busy medieval market in the background` [STYLE]
VID: `static camera, fingers close slightly over the coins, background people move` [MOTION]

**S03-06** IMG: `a medieval clerk in a plain tunic writing figures in a large account roll at a slanted desk, daylight from a stone window, 12th century royal treasury` [STYLE]
VID: `slow push in, the clerk writes, dust floats in the window light` [MOTION]

### S04 — A castle to watch one man

**S04-03** IMG: [HUGH BIGOD] `standing in a great hall with a large hearth fire, half of his face in shadow, banners on stone walls` [STYLE]
VID: `slow push in, fire flickers, the earl turns his head slightly` [MOTION]

**S04-04** IMG: [HENRY II] `in profile against a bright stone window, looking down at a hand-drawn parchment map on a table` [STYLE]
VID: `static camera, the king leans over the map, light shifts subtly` [MOTION]

**S04-05** IMG: `a flat coastal estuary in Suffolk in 1165, workers in tunics marking out a building site with wooden stakes and ropes, reeds, grey sea light, gulls` [STYLE]
VID: (parallax P) + gaviotas (overlay CC0 o Wan: `gulls fly across, reeds sway in the wind` [MOTION])

**S04-10** IMG: `a newly built pale stone castle keep with a polygonal many-sided tower and three tall rectangular turrets, on a grassy mound by an estuary at dawn, high angle` [STYLE]
> Revisar con la planta real de Orford (polígono de 18 lados + 3 torretas). Si la IA no lo consigue, usar foto actual de Orford con licencia CC BY/CC0 de Wikimedia y "restaurarla" con etalonaje y overlay de cielo (indicar "Orford Castle today").
VID: (parallax P, tilt up).

**S04-11** IMG: `inside a medieval castle kitchen, large stone fireplace with cauldron, servants preparing food, smoke and warm firelight` [STYLE]
VID: `static camera, fire crackles, a servant stirs the cauldron, steam rises` [MOTION]

**S04-12** IMG: `view from the battlements of a stone castle over flat green countryside to the horizon, late afternoon, wind` [STYLE]
VID: (parallax P, dolly in).

### S04B — How a king counted his money

**S04B-01** IMG: `medieval sheriffs in travelling cloaks entering a large stone hall carrying heavy leather money bags, 12th century England` [STYLE]
VID: `slow lateral tracking, men walk across the hall, footsteps` [MOTION]

**S04B-02** IMG: `top-down view of a large table covered with a chequered cloth in dark green and black squares, small counters arranged in columns, clerks around the table, medieval exchequer` [STYLE]
VID: (parallax P, dolly in cenital).

**S04B-03** IMG: `close-up of a hand sliding small round counters across squares of a chequered cloth, columns of counters` [STYLE]
VID: `static camera, the hand slides counters from one square to the next` [MOTION]

**S04B-04** IMG: `close-up of a medieval wooden tally stick with notches of different sizes, held in two hands, being split lengthwise with a knife` [STYLE]
VID: `static camera, the stick splits into two halves` [MOTION]

**S04B-06** IMG: `two medieval clerks stitching long sheets of parchment together end to end and rolling them into a long roll, candlelit room` [STYLE]
VID: `static camera, hands pull the thread and roll the parchment` [MOTION]

### S05 — The price of the big ones

**S05-03** IMG: `a massive square stone keep under construction on top of white chalk cliffs above the sea, scaffolding, 1180s, Dover` [STYLE]
VID: `slow dolly out, waves below, workers on scaffolding` [MOTION]

**S05-04** IMG: `a large castle being built on a high limestone cliff above a wide river valley in Normandy, scaffolding, workers, late 12th century` [STYLE]
VID: (parallax P, lateral).

**S05-05** IMG: [RICHARD I] `seen from behind on a hilltop, looking at a castle under construction on a distant cliff above a river` [STYLE]
VID: `static camera, wind moves the surcoat, clouds drift` [MOTION]

**S05-07** IMG: `aerial view of a great stone castle with eight round towers and a long ring of town walls beside a river estuary at sunset, north Wales, late 13th century` [STYLE]
VID: (parallax P, dolly out).

**S05-09** IMG: `a simple gold crown resting on an open wooden chest full of silver coins, dark background, candle rim light` [STYLE]
VID: `slow push in, candlelight glints on the coins` [MOTION]

### S05B — What the money bought

**S05B-02** IMG: `a medieval stone quarry, men cutting limestone blocks with iron picks and wedges, dust in sunlight` [STYLE]
VID: `lateral tracking, a worker strikes a wedge, chips fly` [MOTION]

**S05B-03** IMG: `a flat-bottomed medieval cargo boat moored at a wooden quay on an estuary, men unloading stone blocks with ropes` [STYLE]
VID: `slow dolly out, water ripples, men lift a block` [MOTION]

**S05B-04** IMG: `an ox cart loaded with stone stuck in a deep muddy road, drover pushing the wheel, rain` [STYLE]
VID: `static camera, oxen strain, the cart barely moves, rain falls` [MOTION]

**S05B-05** IMG: `a medieval wooden treadwheel crane lifting a stone block on a castle building site, a man walking inside the wheel` [STYLE]
VID: `static camera, the wheel turns slowly, the block rises` [MOTION]

**S05B-06** IMG: `a temporary blacksmith forge on a medieval building site, smith sharpening a chisel, sparks, glowing coals` [STYLE]
VID: `static camera, sparks fly, coals glow` [MOTION]

**S05B-07** IMG: `wide view of a busy medieval castle building site: a master mason with a drawing on a board, stone cutters at benches, layers on the wall, labourers carrying hods` [STYLE]
VID: (parallax P, lateral).

**S05B-08** IMG: `an unfinished stone castle wall covered with straw and frost in winter, empty building site, grey light` [STYLE]
VID: `static camera, light snow falls, straw moves in the wind` [MOTION]

**S05B-09** IMG: `the same building site in spring sunshine, workers returning carrying tools, green grass` [STYLE]
VID: `slow push in, workers walk in, birds fly` [MOTION]

### S06 — Building it was the cheap part

**S06-02** IMG: `an empty silent stone castle courtyard at dusk, closed gate, no people, wind` [STYLE]
VID: (parallax P).

**S06-03a** IMG: `a castle constable in a mail coat holding a heavy ring of iron keys, stone gateway` [STYLE] · VID: `keys jingle as he lifts them` [MOTION]
**S06-03b** IMG: `a porter opening a heavy wooden castle gate` [STYLE] · VID: `the gate swings open slowly` [MOTION]
**S06-03c** IMG: `a watchman on a castle tower at night with a torch` [STYLE] · VID: `torch flame flickers in the wind` [MOTION]
**S06-03d** IMG: `a castle cook stirring a large pot over a fire` [STYLE] · VID: `steam rises, the cook stirs` [MOTION]

**S06-04** IMG: `a kneeling knight placing his joined hands between the hands of a seated lord in a castle hall, act of homage` [STYLE]
VID: `static camera, subtle movement, candles flicker` [MOTION]

**S06-05** IMG: `a knight in a mail hauberk and conical helmet standing guard on a castle wall walk at night in the rain` [STYLE]
VID: `static camera, rain falls, the knight shifts his weight` [MOTION]

**S06-06** IMG: `a knight's hand handing a small leather purse of coins to a constable's hand, close-up` [STYLE]
VID: `slow push in, the purse changes hands` [MOTION]

**S06-09** IMG: `six garrison men in simple mail and wool tunics eating bread and stew at a long table in a castle hall, firelight` [STYLE]
VID: `static camera, men eat and talk, fire flickers` [MOTION]

**S06-12** IMG: `crossbowmen and supply carts arriving at a castle gate in wartime, overcast` [STYLE]
VID: `lateral tracking, men march, carts roll` [MOTION]

**S06-13** IMG: `symbolic still life: silver coins pouring from above into the top of a small carved stone tower model on a dark table, dramatic rim light` [STYLE]
VID: `static camera, coins fall continuously into the tower` [MOTION]

### S07 — Re-hook

**S07-01** IMG: `view from inside a dark stone castle gateway looking out at bright golden wheat fields, a village and a watermill in the distance` [STYLE]
VID: `slow dolly forward through the gateway toward the fields` [MOTION]

**S07-02** IMG: `wide panoramic view of a medieval English manor from a hill: stone castle, open fields in strips, village, church, watermill on a river, market square` [STYLE]
VID: (parallax P, dolly out).

### S08 — The money machine outside the walls

**S08-03** IMG: `medieval peasants harvesting wheat with sickles in a large field, a reeve with a staff supervising, castle in the distance` [STYLE] · VID: `lateral tracking, sickles swing, wheat sways` [MOTION]
**S08-04** IMG: `a cart loaded with grain sacks and wool bales on a country road toward a market town` [STYLE] · VID: `tracking, cart wheels turn` [MOTION]
**S08-05** IMG: `tenants queuing to pay rents to a steward seated at a table with a tally stick and coins, castle courtyard` [STYLE] · VID: `static camera, a man places coins on the table` [MOTION]
**S08-06** IMG: `a medieval timber watermill on a river, large wooden waterwheel turning, stone weir` [STYLE] · VID: `static camera, the wheel turns, water splashes` [MOTION]
**S08-07** IMG: `close-up of a miller's hands scooping a portion of grain from a peasant's sack into a wooden measure` [STYLE] · VID: `slow push in, grain pours` [MOTION]
**S08-08** IMG: `two lord's men carrying a small stone hand-mill out of a peasant cottage, the family watching from the doorway` [STYLE] · VID: `static camera, the men carry the stone away` [MOTION]
**S08-09** IMG: `a manor court in session in a castle hall: a lord seated, a clerk writing, peasants standing before them` [STYLE] · VID: `slow push in, a peasant gestures, the clerk writes` [MOTION]
**S08-11** IMG: `a busy medieval market below a castle, stalls with cloth and pots, a toll collector at the town gate taking coins` [STYLE] · VID: (parallax P, lateral).
**S08-13** IMG: `a stone castle keep dominating golden fields at sunset, long shadows` [STYLE] · VID: (parallax P, dolly out).

### S09 — When the castle ruins you

**S09-03** IMG: [HUGH BIGOD] `riding a warhorse at the head of mounted men in mail with a plain banner, East Anglian countryside, 1173` [STYLE] · VID: `tracking shot, horses canter, banner flaps` [MOTION]
**S09-04** IMG: `a fallen banner lying in mud after a battle, rain, discarded shields` [STYLE] · VID: `static camera, rain falls on the banner` [MOTION]
**S09-05** IMG: `royal workers with picks demolishing the wall of a stone castle, falling stones and dust` [STYLE] · VID: `slight handheld, picks strike, stones fall` [MOTION]
**S09-07** IMG: `a medieval stone-throwing siege engine launching a rock toward a tall stone keep, 1215` [STYLE] · VID: `handheld, the arm swings, the rock flies` [MOTION]
**S09-08** IMG: `exhausted starving defenders sitting in a dark stone room inside a keep, thin light from an arrow slit` [STYLE] · VID: `static camera, a man breathes slowly, dust in the light` [MOTION]
**S09-09** IMG: `smoking ruins at the base of a damaged tower, workers measuring the damage with rods and ropes` [STYLE] · VID: (parallax P, dolly out).

### S10 — Verdict

**S10-01** IMG: [THE SCRIBE] `hands writing in a ledger by candlelight, close-up` [STYLE] · VID: `static camera, the quill writes` [MOTION]
**S10-02** = reutilizar S04-10 con otro encuadre/hora: `the same polygonal stone castle by an estuary at golden sunset` [STYLE] · VID: (parallax P).
**S10-04** IMG: `a medieval lord seen from behind on top of a castle tower looking over his lands at sunset` [STYLE] · VID: (parallax P, dolly out).
**S10-05** IMG: `overgrown rubble of a demolished stone castle wall, crows, grey sky` [STYLE] · VID: (parallax P).
**S10-06** IMG: `a silver coin spinning on top of a closed leather ledger with a red wax seal beside it, candlelight` [STYLE] · VID: `the coin spins and falls flat on the book` [MOTION]

### S11 — Cierre

**S11-01** IMG: `close-up of a blacksmith's hands hammering a glowing nail on an anvil, sparks, dark forge` [STYLE] · VID: `slow push in, hammer strikes, sparks fly` [MOTION]
**S11-02** IMG: `a single silver medieval penny lying on a dark anvil, warm rim light` [STYLE] · VID: — (keyframe K).

---

## 3. Gráficos (Ledger, mapas) — especificación para Remotion/Fusion

| ID | Tipo | Contenido exacto | Animación |
|---|---|---|---|
| S03-02 | Ledger | `£1 = 20s = 240d` | Escritura izquierda→derecha, 1,5 s por término |
| S03-05 | Monedas | 240 monedas → bloque "£1" | Caída escalonada 2 s, rebote mínimo |
| S03-07 | Ledger | "£1 = ? €/$" tachado en rojo | Tachón 0,4 s con sonido |
| S04-07 | Ledger | "Orford Castle, 1165–73 ........ £1,413" / "(Historic England: £1,414 9s 2d)" / fuente "Pipe Rolls" | Línea a línea |
| S04-08 | Escala | 1.413 × 240 = 339.120 → "≈ 340,000 pennies" | Contador numérico 2 s |
| S04-09 | Barras | *Solo si se verifica Painter* | — |
| S05-08 | Barras | Orford £1,413 (1165–73) · Dover c. £6,000 (1180s) · Château Gaillard c. £12,000 (1196–98) · Conwy c. £15,000 incl. town walls (1283–87) | Barras crecen en secuencia 0,8 s; nota al pie |
| S06-10 | Ledger | `2d × 365 = 730d = £3 0s 10d` / `× 6 men = £18 5s 0d` | Cálculo paso a paso |
| S06-11 | Ledger | Food · Repairs · Weapons · Horses · Firewood (sin cifras) | Lista roja |
| S10-03 | Balance | Expenditure: Build · Garrison · Repairs · War / Income: Demesne · Rents · Mills · Courts · Markets / Castle → "Protection" | Final con subrayado doble |

**Mapas** (QGIS + Natural Earth → SVG): S04-02 Inglaterra→Suffolk; S05-02 Suffolk→Dover→Les Andelys; S05-06 Gwynedd; S06-08 Kenilworth; S08-02 señorío ilustrado (dibujado en Inkscape); S09-02 Suffolk 1173.
Coordenadas de referencia: Orford 52.094 N, 1.530 E · Framlingham 52.224 N, 1.346 E · Rochester 51.390 N, 0.501 E · Dover 51.129 N, 1.323 E · Château Gaillard 49.238 N, 1.403 E · Conwy 53.280 N, −3.826 W · Kenilworth 52.347 N, −1.593 W.

## 4. Prompts de miniatura → ver EPISODIO-01-MINIATURAS.md
