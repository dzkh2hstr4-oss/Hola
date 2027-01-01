#!/bin/sh
# une gancho + corto: sh montar.sh video.mp4 audio.wav salida.mp4
set -e; A=$PWD/out; printf "file '$A/hook_v.mp4'\nfile '$A/$1'\n" > out/l.txt
ffmpeg -v error -y -f concat -safe 0 -i out/l.txt -c copy out/j.mp4
ffmpeg -v error -y -i out/hookmix.wav -i "out/$2" -filter_complex "[0]aresample=48000,aformat=channel_layouts=stereo[a];[1]aresample=48000,aformat=channel_layouts=stereo[b];[a][b]concat=n=2:v=0:a=1" out/j.wav
(cd "$LIB" && LEMO_COLOR=bt709 sh core/render/mux.sh "$A/j.mp4" "$A/j.wav" "$A/$3" 24 0 2>&1 | tail -3)
