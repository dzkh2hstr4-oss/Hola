#!/bin/bash
# render reanudable + acabado + sonido · bash terminar.sh f0 f1 salida.mp4
SC=/tmp/claude-0/s/898665057788/scratchpad; export LIB=~/lemo-opuscar SIZE=${SIZE:-648x1152} SPP=${SPP:-7} FD=out/f; P=$LIB/.venv/bin/python; B="${BPY:-$SC/bl/bin/python}"; A=$PWD/out
$B film.py range $1:$2:1 $FD >>out/render.log 2>&1
for k in 0 1 2; do $P post.py $(($1+($2-$1)*k/3)) $(($1+($2-$1)*(k+1)/3)) out/pz_$k.mp4 & done; wait
printf "file pz_0.mp4\nfile pz_1.mp4\nfile pz_2.mp4\n" > out/pz.txt; ffmpeg -v error -y -f concat -i out/pz.txt -c copy out/pz.mp4
S=$(echo "scale=4;$1/24"|bc); L=$(echo "scale=4;($2-$1)/24"|bc); ffmpeg -v error -y -ss $S -t $L -i out/mix.wav -af "afade=t=out:st=$(echo "$L-.12"|bc -l):d=0.1" out/pz.wav
(cd $LIB && LEMO_COLOR=bt709 sh core/render/mux.sh $A/pz.mp4 $A/pz.wav $A/$3 24 0 2>&1 | tail -3)
