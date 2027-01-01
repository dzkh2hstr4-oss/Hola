#!/bin/sh
# Reconstruye la prueba. Las placas ya están en plates/ (tools/plates.py las rehace desde img/).
set -e
HERE=$(cd "$(dirname "$0")" && pwd); LIB=${LIB:-$HOME/lemo-opuscar}; export LIB
cd "$HERE"; mkdir -p out; "$LIB/.venv/bin/python" mix.py
cd "$LIB"; node core/render/video.mjs "$HERE" --fps 24 --workers 4 --size 1080x1920 --out "$HERE/out/video.mp4"
LEMO_COLOR=bt709 sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/ultimo-humano-prueba-10s.mp4" 24 0
