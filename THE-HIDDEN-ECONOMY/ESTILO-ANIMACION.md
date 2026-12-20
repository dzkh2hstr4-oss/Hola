# ESTILO DE ANIMACIÓN — El lenguaje cinematográfico del canal

## 1. Estilo elegido: "Documental de recreación híbrido"

Combinación de **cinco capas visuales**, cada una con una función narrativa fija:

| Capa | Qué es | Función narrativa | % aprox. del metraje |
|---|---|---|---|
| A. Recreación viva | Imagen IA → animada con vídeo IA (Wan 2.2) o parallax 2.5D | **Sentir** la época: personas, lugares, acción | 40 % |
| B. Archivo | Manuscritos, grabados, mapas y objetos de dominio público (museos, Wikimedia) | **Probar**: "esto existió de verdad" | 15 % |
| C. The Ledger | Libro de cuentas animado con cifras | **Explicar** el dinero | 15 % |
| D. Mapas | Mapas animados estilo pergamino | **Situar** en espacio y movimiento | 10 % |
| E. Objetos hero | Monedas, herramientas, mercancías en macro sobre fondo negro | **Enfatizar** una cifra o revelación | 10 % |
| F. Transiciones de época / manos del escribano | Plano recurrente | **Puntuar** capítulos | 10 % |

Regla: **nunca más de 3 planos seguidos de la misma capa** (salvo secuencias de acción).

## 2. Reglas de movimiento de cámara

Toda la animación imita una **cámara física** con peso. Nada de zooms digitales lineales tipo presentación.

| Movimiento | Cuándo se usa | Cómo se hace gratis |
|---|---|---|
| Push-in lento (dolly in) | Revelación, tensión, cuando el narrador hace una pregunta | Wan 2.2 "slow dolly in" o Resolve: zoom 100→108 % en 6–8 s con curva ease-in-out |
| Pull-out (dolly out) | Mostrar escala: del detalle al conjunto (de una moneda al castillo) | Wan 2.2 o imagen grande + keyframes |
| Travelling lateral | Recorrer mercados, murallas, filas de soldados | Parallax 2.5D (profundidad) → la clave anti-diapositiva |
| Tilt up | Majestuosidad (torre del castillo) | Imagen vertical alta + keyframe de posición |
| Plano fijo con vida | Escenas de diálogo implícito, interiores | Wan 2.2 con cámara estática: solo se mueven llamas, humo, personas |
| Cámara en mano sutil | Asedios, caos, quiebra | Resolve: Camera Shake (amplitud mínima) |

**Límites estrictos:**
- Máximo 8 % de escala por plano en zooms de imagen fija.
- Siempre **ease-in/ease-out**; nunca velocidad lineal.
- Duración por plano: 3–7 s (media 4,5 s). Planos de pergamino con cifras: hasta 9 s.
- **Prohibido** el efecto Ken Burns automático aplicado a todo (el "efecto diapositiva").
- Un plano estático de 3 s es mejor que un movimiento sin motivo.

## 3. La técnica anti-diapositiva: parallax 2.5D

Es lo que separa a un documental profesional de una presentación:

1. Generar imagen (FLUX/Qwen-Image) en 16:9, **ampliada a 2× resolución** (Real-ESRGAN).
2. Extraer mapa de profundidad (Depth Anything V2 *Small* — Apache 2.0).
3. En Blender (gratis): plano con la imagen + modificador *Displace* usando el mapa de profundidad; cámara que se desplaza lateralmente 5–10 %.
   - Alternativa sin Blender: separar 3 capas (primer plano, medio, fondo) con la herramienta de selección de GIMP o *rembg*, rellenar huecos con inpainting y moverlas a distinta velocidad en Resolve/Fusion.
4. Añadir **capas atmosféricas**: polvo, humo, partículas de vela (generadas en Fusion con pRender o vídeos CC0 de partículas).

Resultado: la cámara parece moverse dentro del espacio.

## 4. Generación de escenas animadas (vídeo IA)

- **Herramienta principal:** Wan 2.2 TI2V-5B (Apache 2.0) en ComfyUI, *image-to-video*: partimos SIEMPRE de nuestra imagen aprobada (consistencia) y pedimos movimiento simple.
- **Fórmula de prompt de movimiento:** `[movimiento de cámara] + [1 acción principal sencilla] + [elementos ambientales] + [estilo]`.
  Ej.: *"Slow dolly in. The mason lifts a stone block onto the wall. Dust drifts in warm sunlight. Cinematic, realistic, subtle motion."*
- **Una acción por clip.** Los modelos fallan con acciones complejas: dos personas interactuando con las manos, contar monedas, escribir texto legible.
- Clips de 3–5 s; se encadenan en edición.
- Revisión obligatoria: manos, caras, objetos que se deforman. Si falla 2 veces → pasar a parallax 2.5D.

## 5. Coherencia de personajes

1. **Ficha de personaje** (character sheet) para cada personaje recurrente: edad, rasgos, ropa exacta, colores, objeto distintivo. Ej.: *"Lord Hugh: man in his 40s, short dark beard with grey streaks, deep-set eyes, green wool tunic with fur-trimmed mantle, silver ring on right hand."*
2. Generar 1 imagen "maestra" del personaje; usarla como **referencia** para las siguientes con IP-Adapter (ComfyUI) o edición con Qwen-Image-Edit / FLUX Kontext *si su licencia lo permite* (ver HERRAMIENTAS.md).
3. Si la coherencia de cara falla: **planos sin cara frontal** (manos, espaldas, siluetas, contraluces, medio cuerpo con la cara en sombra). Es también más cinematográfico.
4. Misma *seed* base + mismo bloque de estilo en todos los prompts del episodio.

## 6. Coherencia de todo el documental

- **Bloque de estilo fijo** (se pega al final de cada prompt de imagen):
  > `cinematic historical realism, 35mm film still, natural motivated lighting, warm candlelight and cool shadows, muted earthy palette, fine film grain, shallow depth of field, authentic medieval materials, no text, no watermark`
- **Prompt negativo fijo:** `fantasy, glossy armor, plastic skin, oversaturated, cartoon, text, letters, watermark, logo, modern objects, extra fingers, deformed hands`
- **Mismo etalonaje** (PowerGrade "THE") aplicado a todo, incluido el archivo.
- **Mismo grano y viñeta** en todo → unifica fuentes muy diferentes.
- **Hora del día por secuencia**: una secuencia = una luz (amanecer, mediodía, vela). No mezclar.

## 7. Mapas, gráficos y cifras

### Mapas animados
- **Base:** Natural Earth (dominio público) en QGIS → exportar SVG/PNG con estilo pergamino (`#E8DCC0` tierra, `#2F4A57` agua, líneas `#4A4D50`).
- **Animación:** Remotion (React; gratis para personas y empresas de hasta 3 personas) o Fusion/Resolve: trazado de rutas con trazo dorado que se dibuja, iconos de castillo que aparecen con un ligero rebote, zoom de mapa con ease.
- Reglas: el espectador debe saber dónde está en 2 s; siempre etiquetar 1–3 lugares máximo; brújula o escala discreta.

### The Ledger (libro de cuentas)
- Doble página de pergamino. Columna izquierda "Income" (oro), derecha "Expenditure" (rojo).
- Cada línea aparece escrita (máscara de revelado de izquierda a derecha + sonido de pluma).
- Cifras en moneda original: **£ s d** ("£1,413", "2d a day"). Debajo, en pequeño, la comparación en días de trabajo **con fuente**.
- Al final del episodio: "Balance" con una línea que se tacha o se subraya.

### Gráficos económicos
- Barras horizontales sobre pergamino para comparar costes (más legibles en móvil que las tartas).
- Escalas de monedas: pilas de peniques 3D (Blender) que crecen = sensación física del dinero.
- Una sola idea por gráfico. Máximo 4 barras.

## 8. Transiciones entre épocas y capítulos

- **Transición de capítulo:** manos del escribano pasando página del libro de cuentas → título del capítulo en Cinzel (2 s) → nueva escena.
- **Transición de época:** "match cut" por objeto (una moneda medieval rueda y al detenerse es una moneda romana).
- **Dentro de un capítulo:** cortes secos o *J-cuts* de sonido (el sonido de la siguiente escena entra 0,5–1 s antes). Fundidos solo para paso del tiempo.
- **Prohibidas:** transiciones de plantilla (cubos, barridos de colores, destellos).

## 9. Sonido

- **3 capas siempre:** ambiente (room tone: viento, fuego, mercado) + efectos puntuales (monedas, martillos, pluma) + música.
- La música baja **−18 a −22 dB** bajo la voz (*ducking* automático en Fairlight).
- Silencio deliberado de 0,5–1 s antes de una revelación.
- Mezcla final: −14 LUFS integrados (referencia de normalización de YouTube), picos ≤ −1 dBTP.

## 10. Cómo mantener la atención durante 20 minutos

1. **Hook de 30–45 s** con la escena más fuerte del episodio + pregunta.
2. **"Open loops"**: plantear una pregunta y resolverla 2–4 minutos después ("But that wasn't the expensive part. We'll get there.").
3. **Cambio de capa visual cada ~15 s** y cambio de "modo" cada 2–3 min (escena → archivo → ledger → mapa).
4. **Re-hook en cada capítulo**: cada capítulo empieza con una cifra o un hecho sorprendente.
5. **Personajes**: siempre hay una persona concreta (el albañil, el condestable, el barón endeudado).
6. **Contraste de escala**: alternar lo enorme (el coste de un castillo) con lo diminuto (el salario de un día).
7. **Mid-roll narrativo** en el ~60 %: un giro ("Then the money stopped").
8. **Final con veredicto claro** y puente al siguiente vídeo (enlazado en la pantalla final).
