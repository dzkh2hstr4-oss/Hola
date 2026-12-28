# Del prototipo al vídeo
Las rutas de trabajo están fijas al principio de cada script; cámbialas si lo montas en otro sitio.

1. Voz Leo: `python3 grabar_leo.py` en un entorno con la clave de api.fish.audio, y `python3 oir.py 0` … `oir.py 3` para transcribir las tomas.
2. `python3 voz.py edge` (voz de repuesto) o `python3 voz.py fish` (voz Leo): prepara las frases de `subs`, ajusta el ritmo de cada escena y mete tiempos y audio en `atraco-lowpoly.html`.
3. `bash mezcla.sh edge|fish`: saca efectos y música y los mezcla con la voz.
4. `bash render.sh edge|fish salida.mp4`: dibuja los fotogramas en 4 procesos y monta el MP4 1080×1920.
