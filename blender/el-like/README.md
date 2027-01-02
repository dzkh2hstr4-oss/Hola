# El Like — corto 3D (Blender + Remotion)

Corto vertical de ~2 min: 84 planos (~1,4 s de media), personajes de plastilina hechos por código.

| Paso | Archivo | Qué hace |
|---|---|---|
| 1 | `lines.py`, `tts.py` | Guion y voces (Fish Audio, modelo gratuito `s2.1-pro-free`) |
| 2 | `asr.py`, `timeline.py` | Tiempos de cada palabra (Whisper) y línea de tiempo `tl.json` |
| 3 | `kit.py`, `sets.py`, `ui.py`, `photos.py` | Personajes, decorados y pantallas del móvil |
| 4 | `film.py`, `shots.py` | Animación y cámaras: una función por plano |
| 5 | `preview.py`, `render.sh` | Vista previa y render final (Cycles, 720×1280 a 24 fps) |
| 6 | `music.py`, `mix.py` | Música (FluidSynth + FluidR3 GM), efectos y mezcla a −14 LUFS |
| 7 | `finish.sh` | Color y escalado a 1080×1920 → `public/el-like/base.mp4` |
| 8 | composición `El-Like` de Remotion | Subtítulos y audio |

Los scripts usan `/root/work` como carpeta de trabajo. Necesitan `bpy==5.2.6` (Python 3.13),
`faster-whisper`, `mido`, `scipy`, `fluidsynth` y `ffmpeg`.
