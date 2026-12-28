# Del prototipo al vídeo
Las rutas de trabajo están fijas al principio de cada script; cámbialas si lo montas en otro sitio.

1. `python3 voz.py edge` (voz provisional) o `python3 voz.py fish` (voz del canal): graba las frases de `subs`, ajusta el ritmo de cada escena y mete tiempos y audio en `atraco-lowpoly.html`.
2. `bash mezcla.sh edge|fish`: saca efectos y música y los mezcla con la voz.
3. `bash render.sh edge|fish salida.mp4`: dibuja los fotogramas en 4 procesos y monta el MP4 1080×1920.
