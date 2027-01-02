#!/bin/bash
# versión argentina: espera a la imagen base, copia lo reutilizable, rehace lo demás y monta
BL=/tmp/claude-0/s/898665057788/scratchpad/bl/bin/python; export SIZE=648x1152 SPP=7
until [ -f out/f/01526.jpg ]; do pgrep -f 'film.py range 0:1527' >/dev/null || $BL film.py range 0:1527:1 out/f >> out/render.log 2>&1; sleep 4; done
mkdir -p out/fa; python3 -c "
import json,os,shutil
for f,k,o,n in json.load(open('plan.json')):
    if k=='copia':shutil.copy(f'out/f/{o:05d}.jpg',f'out/fa/{f:05d}.jpg')"
for i in 1 2 3; do [ $(ls out/fa | grep -vc tmp) -ge 1611 ] && break; $BL film.py plan plan.json out/fa >> out/arg.log 2>&1; done
N=$(ls out/fa | grep -vc tmp); echo fotogramas $N; [ $N = 1611 ] || exit 1
FD=out/fa bash montar.sh 0 1611 el-pasamontanas-argentino
ffmpeg -v error -y -i out/el-pasamontanas-argentino.mp4 -vf "fps=.9,scale=180:-1,tile=13x5" -frames:v 1 out/fin.jpg
ffprobe -v error -show_entries stream=codec_type,width,height,duration,nb_frames -of csv out/el-pasamontanas-argentino.mp4
