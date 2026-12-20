# HERRAMIENTAS — Producción 100 % gratuita (Presupuesto: 0 €)

> Criterios aplicados: (1) gratis de verdad, sin tarjeta ni prueba que caduque; (2) exportación sin marca de agua; (3) licencia que permite uso en vídeos **monetizados**; (4) preferencia por código abierto.
> Las licencias cambian. **Antes de usar cada herramienta por primera vez, vuelve a leer su licencia** en el enlace oficial y guarda una captura con fecha en `/licencias` (prueba ante reclamaciones).

## 0. Hardware: lo que necesitas saber

| Nivel | Equipo | Qué puedes hacer en local |
|---|---|---|
| Básico | Portátil sin GPU dedicada, 8–16 GB RAM | Investigación, guion, voz (Kokoro funciona en CPU), edición 1080p en Kdenlive/Shotcut, parallax 2.5D en Blender (lento), miniaturas. Imágenes y vídeo IA → usar nube gratuita (Hugging Face Spaces, Kaggle, Colab). |
| Medio | GPU NVIDIA 8–12 GB VRAM (RTX 3060/4060) + 32 GB RAM | Todo lo anterior + FLUX schnell/Qwen-Image cuantizados en ComfyUI + Wan 2.2 TI2V-5B a 720p con *offloading* (varios minutos por clip) + DaVinci Resolve fluido. |
| Alto | GPU 16–24 GB VRAM (RTX 4080/4090/3090) | Todo en local y rápido, incluidos modelos de vídeo 14B cuantizados. |

**Si no tienes GPU**, el cuello de botella será la generación de imágenes/vídeo: cuenta con cuotas diarias limitadas en la nube gratuita y planifica la generación durante la semana.

## 1. Tabla maestra

| Herramienta | Enlace oficial | Uso | Gratis permite | Limitaciones | Uso comercial | Instalación |
|---|---|---|---|---|---|---|
| **INVESTIGACIÓN** | | | | | | |
| Internet Archive | archive.org | Libros históricos y académicos antiguos | Lectura/descarga de obras de dominio público; préstamo digital de obras con copyright | Préstamo limitado en tiempo; no reutilizar imágenes de libros con copyright | Citar datos: sí. Reutilizar escaneos: solo si son PD | No (web) |
| HathiTrust | hathitrust.org | Fuentes primarias editadas (Pipe Rolls, cuentas) | Texto completo de obras PD | Obras con copyright solo búsqueda | Ídem | No |
| Gallica (BnF) | gallica.bnf.fr | Manuscritos, mapas, grabados franceses | Consulta y descarga | Reutilización comercial de algunos documentos sujeta a condiciones de la BnF → leer la ficha | Revisar cada documento | No |
| British History Online | british-history.ac.uk | Historia local inglesa, *Victoria County History*, calendarios de documentos | Gran parte del contenido gratuito | Algunas colecciones son de pago (no necesarias) | Citar datos: sí | No |
| JSTOR (Register & Read) | jstor.org | Artículos académicos | Lectura online gratuita de un número limitado de artículos al mes con cuenta | Cupo mensual limitado; sin descarga de muchos PDF | Citar: sí | No |
| Google Scholar / Google Books | scholar.google.com | Localizar artículos y vistas previas | Búsqueda; PDF de acceso abierto | Vistas previas parciales | Citar: sí | No |
| Zotero | zotero.org | Gestor de fuentes y citas | Todo; 300 MB de sincronización | Más espacio en la nube es de pago (no necesario) | Sí (AGPL) | Sí (o web) |
| **GUION** | | | | | | |
| LibreOffice | libreoffice.org | Guion, hoja de cifras, hoja de competencia | Todo | — | Sí (MPL) | Sí |
| Ollama + modelo local (p. ej. Qwen3, licencia Apache 2.0) | ollama.com | Asistente para estructurar, resumir fuentes, pulir inglés | Todo, sin límite, privado | Necesita 16 GB RAM o GPU para modelos medianos; calidad inferior a los mejores modelos en la nube | Sí (comprobar licencia de cada modelo) | Sí |
| Claude / ChatGPT / Gemini (planes gratuitos) | claude.ai, chatgpt.com, gemini.google.com | Revisión de estilo, contraargumentos, verificación cruzada | Uso gratuito con cupo | Límites diarios de mensajes; **nunca** usar sus cifras sin fuente primaria | Sí, el texto de salida es tuyo según sus términos | No |
| **VOZ** | | | | | | |
| **Tu propia voz + Audacity** ⭐ | audacityteam.org | Narración (mejor opción para "valor original") | Todo | Requiere micrófono decente (USB ~ ya disponible) y una habitación tratada con mantas | Sí (GPL) | Sí |
| **Kokoro-82M** ⭐ (IA) | huggingface.co/hexgrad/Kokoro-82M | Voz IA en inglés natural | Todo, ilimitado, funciona en CPU | Entonación algo plana en frases largas → escribir frases cortas; sin clonación de voz | **Sí (Apache 2.0)** | Sí (Python) o Spaces |
| Chatterbox (Resemble AI) | github.com/resemble-ai/chatterbox | Voz IA expresiva con control de emoción | Todo | Requiere GPU para ir rápido; incluye **marca de agua inaudible PerTh** en el audio (no afecta al sonido) | **Sí (MIT)** | Sí (Python) |
| Piper TTS | github.com/rhasspy/piper | Voz IA ligera | Todo | Calidad inferior; **la licencia varía por voz** (revisar la de cada modelo) | Según voz | Sí |
| DeepFilterNet | github.com/Rikorose/DeepFilterNet | Limpiar ruido de tu grabación | Todo | — | Sí (MIT/Apache) | Sí |
| ⚠️ ElevenLabs plan gratuito | elevenlabs.io | — | — | **El plan gratuito no incluye licencia comercial** | **No** → descartado | — |
| **IMAGEN** | | | | | | |
| **ComfyUI** ⭐ | github.com/comfyanonymous/ComfyUI | Interfaz para ejecutar modelos de imagen y vídeo | Todo | Curva de aprendizaje; requiere GPU | Sí (GPL-3) | Sí |
| **FLUX.1 [schnell]** ⭐ | huggingface.co/black-forest-labs/FLUX.1-schnell | Recreaciones históricas fotorrealistas | Todo | Requiere ~12 GB VRAM (versiones GGUF cuantizadas funcionan con 6–8 GB); a veces anatomía imperfecta | **Sí (Apache 2.0)** | Sí, o Space gratuito en HF |
| Qwen-Image | huggingface.co/Qwen/Qwen-Image | Imágenes realistas con muy buena comprensión del prompt | Todo | Modelo grande: GPU potente o versiones cuantizadas | Sí (Apache 2.0) — verificar en la ficha | Sí |
| Stable Diffusion XL | huggingface.co/stabilityai/stable-diffusion-xl-base-1.0 | Alternativa ligera (8 GB) con muchos LoRA | Todo | Calidad algo menor | Sí (CreativeML OpenRAIL++-M, con restricciones de uso dañino) | Sí |
| ⚠️ FLUX.1 [dev] | huggingface.co/black-forest-labs/FLUX.1-dev | — | — | Pesos con licencia **no comercial**; las condiciones sobre las imágenes generadas deben leerse con cuidado → **no lo usamos** para evitar riesgos | Dudoso → descartado | — |
| Hugging Face Spaces (ZeroGPU) | huggingface.co/spaces | Ejecutar FLUX schnell, Wan, etc. sin GPU propia | Cuota diaria gratuita de GPU | Cuota limitada y colas; una cuenta gratuita recibe pocos minutos de GPU al día | Según la licencia del modelo | No |
| Kaggle Notebooks | kaggle.com | GPU gratuita en la nube para ComfyUI | Cuota semanal gratuita de GPU (consultar la cifra actual en tu perfil) | Requiere verificar teléfono; sesiones con límite de tiempo | Según modelo | No |
| Google Colab (gratuito) | colab.research.google.com | GPU gratuita ocasional | GPU T4 cuando hay disponibilidad | Sin garantía de GPU; desconexiones | Según modelo | No |
| Real-ESRGAN / Upscayl | github.com/xinntao/Real-ESRGAN · upscayl.org | Ampliar imágenes a 4K para poder hacer movimientos | Todo | Puede "inventar" texturas | Sí (BSD-3 / AGPL) | Sí |
| Depth Anything V2 **Small** | huggingface.co/depth-anything/Depth-Anything-V2-Small | Mapas de profundidad para parallax 2.5D | Todo | Solo la versión *Small* es Apache 2.0; **Base/Large son no comerciales** | Sí (Small) | Sí |
| rembg | github.com/danielgatis/rembg | Recortar personajes/objetos | Todo | Bordes a veces imperfectos | Sí (MIT) | Sí |
| **VÍDEO IA** | | | | | | |
| **Wan 2.2 TI2V-5B** ⭐ | huggingface.co/Wan-AI/Wan2.2-TI2V-5B | Animar imágenes (image-to-video) a 720p/24 fps | Todo | ~8 GB VRAM con *offloading* (lento); la configuración oficial a máxima calidad pide 24 GB; clips de ~5 s; manos y caras pueden deformarse | **Sí (Apache 2.0)** | Sí (ComfyUI) o Space |
| Wan 2.2 I2V-A14B | huggingface.co/Wan-AI/Wan2.2-I2V-A14B | Más calidad de movimiento | Todo | Muy exigente (versiones cuantizadas con 16–24 GB) | Sí (Apache 2.0) | Sí |
| ⚠️ HunyuanVideo / FramePack | — | — | — | La licencia de Tencent Hunyuan **excluye su uso en la UE, Reino Unido y Corea del Sur** → si produces desde España, **no usar** | No en la UE | — |
| ⚠️ LTX-Video | github.com/Lightricks/LTX-Video | — | — | Licencia propia de pesos abiertos con condiciones; leerla antes de usar | Verificar | — |
| RIFE / Flowframes | github.com/hzwer/ECCV2022-RIFE | Interpolar 24→48 fps o suavizar cámara lenta | Todo | Artefactos en movimientos rápidos | Sí (MIT) | Sí |
| **EDICIÓN Y EFECTOS** | | | | | | |
| **DaVinci Resolve (gratuito)** ⭐ | blackmagicdesign.com/products/davinciresolve | Montaje, etalonaje, Fusion (VFX y gráficos), Fairlight (audio) | Exporta hasta UHD/60 fps **sin marca de agua**; Fusion y Fairlight incluidos | Algunos efectos son de la versión Studio (de pago): p. ej. *Voice Isolation*, reducción de ruido temporal, ResolveFX *Film Grain* → hay alternativas gratuitas (ver abajo). En **Linux** la versión gratuita no exporta H.264/AAC: exportar DNxHR y convertir con FFmpeg. Requiere GPU decente | Sí | Sí |
| Kdenlive | kdenlive.org | Alternativa ligera de montaje | Todo | Menos potente en color | Sí (GPL) | Sí |
| Blender | blender.org | Parallax 2.5D, monedas 3D, maquetas de castillos, cámaras virtuales | Todo | Curva de aprendizaje | Sí (GPL; lo que creas es tuyo) | Sí |
| FFmpeg | ffmpeg.org | Conversión, normalización de audio, automatización | Todo | Línea de comandos | Sí (LGPL/GPL) | Sí |
| Remotion | remotion.dev | Mapas y gráficos animados programados (ya está en este repositorio) | Licencia gratuita para particulares y empresas de **hasta 3 personas**, incluso comercial | Por encima de 3 personas requiere licencia de empresa | Sí (con la condición indicada) | Sí (Node) |
| Grano de película gratis | Fusion "Fast Noise" en Resolve gratuito, o clip de grano CC0 superpuesto | Unificar el look | Todo | — | Sí | — |
| **GRÁFICOS, MAPAS, MINIATURAS** | | | | | | |
| GIMP / Krita | gimp.org · krita.org | Miniaturas, retoque, capas | Todo | — | Sí (GPL) | Sí |
| Inkscape | inkscape.org | Logo, banner, gráficos vectoriales | Todo | — | Sí (GPL) | Sí |
| Photopea | photopea.com | Editor tipo Photoshop en el navegador | Todo (con anuncios) | Anuncios en la interfaz; el plan de pago solo los quita | Sí | No |
| QGIS | qgis.org | Mapas base precisos | Todo | Curva de aprendizaje | Sí (GPL) | Sí |
| Natural Earth | naturalearthdata.com | Datos de costas, ríos, fronteras | Todo | Escala mundial/regional, no local | **Dominio público** | — |
| Mapas antiguos de Wikimedia Commons / Library of Congress | commons.wikimedia.org · loc.gov | Mapas históricos reales | Descarga | Comprobar en cada ficha "Public domain" / "No known restrictions" | Sí si es PD | — |
| ⚠️ David Rumsey Map Collection | davidrumsey.com | — | — | Muchas imágenes bajo **CC BY-NC-SA (no comercial)** → no usar en monetizado sin permiso | No | — |
| Museos Open Access (The Met, Rijksmuseum, Smithsonian, National Gallery of Art) | metmuseum.org/art/collection · rijksmuseum.nl | Monedas, manuscritos, objetos reales | Imágenes marcadas Open Access / CC0 | Solo las marcadas como OA/CC0 | **Sí (CC0)** | — |
| Google Fonts | fonts.google.com | Tipografías del canal | Todo | — | Sí (SIL OFL) | — |
| ⚠️ Canva (gratuito) | canva.com | Alternativa rápida para miniaturas | Elementos gratuitos | Los elementos "Pro" llevan marca de agua o exigen pago → usar solo elementos gratuitos o, mejor, GIMP/Photopea | Sí con elementos gratuitos | No |
| **MÚSICA** | | | | | | |
| **YouTube Audio Library** ⭐ | studio.youtube.com → Biblioteca de audio | Música de fondo | Uso libre en YouTube, monetizado incluido | Algunas pistas exigen atribución (indicado en cada pista); solo pensada para YouTube | Sí (en YouTube) | No |
| Incompetech (Kevin MacLeod) | incompetech.com | Música cinematográfica/medieval | Todo con atribución | Licencia **CC BY 4.0** → atribución obligatoria en la descripción | Sí | No |
| Pixabay Music | pixabay.com/music | Música variada | Descarga libre con Pixabay Content License | Algunas pistas están registradas en Content ID por sus autores → pueden generar reclamaciones (se resuelven con el certificado de licencia de Pixabay); guarda siempre el enlace y certificado | Sí | No |
| Musopen | musopen.org | Grabaciones de música clásica | Grabaciones de dominio público | Revisar licencia de cada grabación; cuenta gratuita con descargas limitadas | Sí (si es PD) | No |
| LMMS / composición propia | lmms.io | Crear música original (máxima seguridad) | Todo | Requiere conocimientos musicales | Sí (GPL; tu música es tuya) | Sí |
| Música sintetizada por script (este repo) | `scripts/` | Pads y drones originales generados por código | Todo | Estilo limitado a ambientes; ver piloto | Sí (obra propia) | Python |
| ⚠️ MusicGen (Meta) | — | — | — | Pesos con licencia **CC BY-NC** → no usar | No | — |
| **EFECTOS DE SONIDO** | | | | | | |
| Freesound | freesound.org | Efectos (monedas, fuego, mercado, martillo) | Descarga con cuenta gratuita | **Licencia distinta por sonido**: usar solo **CC0** o **CC BY** (atribuir). Evitar CC BY-NC | Sí (CC0/CC BY) | No |
| Sonniss GDC Game Audio Bundles | sonniss.com/gameaudiogdc | Miles de efectos profesionales | Descarga gratuita de los paquetes anuales | Archivos muy grandes | Sí, sin atribución (leer licencia incluida) | No |
| YouTube Audio Library (efectos) | studio.youtube.com | Efectos básicos | Todo | Catálogo pequeño | Sí (YouTube) | No |
| ⚠️ BBC Sound Effects | sound-effects.bbcrewind.co.uk | — | — | Licencia RemArc **solo uso personal/educativo/investigación** → no usar | No | — |
| **SUBTÍTULOS** | | | | | | |
| Whisper / faster-whisper | github.com/openai/whisper | Transcribir la narración → SRT con tiempos | Todo | GPU recomendada (CPU funciona, más lento) | Sí (MIT) | Sí |
| Subtitle Edit | nikse.dk/subtitleedit | Corregir y ajustar subtítulos, traducir | Todo | Windows (Linux con Mono) | Sí (GPL) | Sí |
| YouTube Studio | studio.youtube.com | Subtítulos automáticos y traducciones | Todo | Hay que revisarlos | — | No |
| **ANALÍTICA** | | | | | | |
| YouTube Studio Analytics | studio.youtube.com | Retención, CTR, fuentes de tráfico | Todo | — | — | No |
| vidIQ (gratuito) | vidiq.com | Investigación de competencia y palabras clave | Funciones básicas | Funciones avanzadas de pago (no necesarias) | — | Extensión |

⭐ = elección principal recomendada.

## 2. ¿Merece la pena? Veredicto por fase

| Fase | Combinación 0 € recomendada | Calidad alcanzable | Limitación real y alternativa |
|---|---|---|---|
| Investigación | Internet Archive + HathiTrust + JSTOR R&R + BHO + Zotero | Profesional | El acceso a algunas monografías recientes es limitado → bibliotecas públicas (préstamo interbibliotecario gratuito) |
| Guion | Escritura humana + LLM gratuito como editor | Profesional | — |
| Voz | **Tu voz** (Audacity + DeepFilterNet) > Kokoro > Chatterbox | Profesional con tu voz; muy buena con Kokoro | La voz IA suena algo menos expresiva en 20 min; y una voz humana refuerza la originalidad ante YouTube |
| Imagen | FLUX schnell / Qwen-Image en ComfyUI | Muy alta | Requiere GPU o paciencia con cuotas en la nube |
| Animación | Parallax 2.5D (Blender) + Wan 2.2 para planos clave | Alta | Vídeo IA de 720p: escalar a 1080p con Real-ESRGAN; acciones complejas fallan → usar parallax |
| Edición | DaVinci Resolve gratuito | Profesional (estándar de la industria) | Linux: exportar DNxHR + FFmpeg |
| Música | YouTube Audio Library + Incompetech + composición propia | Buena-muy buena | Poca música "épica medieval" de primer nivel gratis → combinar pistas y usar silencio |
| Efectos | Sonniss + Freesound CC0 | Profesional | — |
| Mapas | QGIS + Natural Earth + Remotion/Fusion | Profesional | Curva de aprendizaje inicial (plantilla reutilizable) |
| Subtítulos | Whisper + Subtitle Edit | Profesional | — |
| Exportación 1080p | Resolve / FFmpeg (H.264, 1080p, 24 fps, ~16–20 Mbps) | Profesional | — |

**Conclusión:** con 0 € se puede alcanzar calidad profesional. Lo que **no** es gratis es el **tiempo** y, si no se dispone de GPU, la **velocidad** de generación. La única "inversión" que sí recomendaría cuando haya ingresos: una GPU de 12–16 GB.
