#!/bin/bash
# espera al render, añade los fotogramas extra y monta el corto final
SC=/tmp/claude-0/s/898665057788/scratchpad; export LIB=~/lemo-opuscar; P=$LIB/.venv/bin/python; A=$PWD/out
until [ -f out/f/00954.jpg ]; do pgrep -f 'film.py range 138' >/dev/null || { echo MUERTO; tail -5 out/render.log; exit 1; }; sleep 10; done
SIZE=648x1152 SPP=7 $SC/bl/bin/python film.py ext 0:7:1 out/f > out/ext.log 2>&1
$P post.py 0 9999 out/final_v.mp4 && (cd $LIB && LEMO_COLOR=bt709 sh core/render/mux.sh $A/final_v.mp4 $A/mix.wav $A/el-repartidor-sos-vos.mp4 24 0 2>&1 | tail -3)
ffmpeg -v error -y -ss 10 -i out/el-repartidor-sos-vos.mp4 -vf "fps=2,scale=230:-1,tile=10x7" -frames:v 1 out/final.jpg; ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv out/el-repartidor-sos-vos.mp4
