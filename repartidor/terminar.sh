#!/bin/bash
# render completo (reanudable) + fotogramas extra + acabado + sonido. salida: out/el-repartidor-v3.mp4
SC=/tmp/claude-0/s/898665057788/scratchpad; export LIB=~/lemo-opuscar SIZE=648x1152 SPP=7 FD=out/g; P=$LIB/.venv/bin/python; B="${BPY:-$SC/bl/bin/python}"; A=$PWD/out
monta(){ # f0 f1 salida [segundos]
  for k in 0 1 2; do $P post.py $(($1+($2-$1)*k/3)) $(($1+($2-$1)*(k+1)/3)) out/pz_$k.mp4 & done; wait
  printf "file pz_0.mp4\nfile pz_1.mp4\nfile pz_2.mp4\n" > out/pz.txt; ffmpeg -v error -y -f concat -i out/pz.txt -c copy out/pz.mp4
  ffmpeg -v error -y -t $4 -i out/mix.wav -af "afade=t=out:st=$(echo "$4-.12"|bc -l):d=0.1" out/pz.wav
  (cd $LIB && LEMO_COLOR=bt709 sh core/render/mux.sh $A/pz.mp4 $A/pz.wav $A/$3 24 0 2>&1 | tail -3); }
case $1 in
 prueba) $B film.py ext 0:1:1 $FD >out/g.log 2>&1; $B film.py range 0:240:1 $FD >>out/g.log 2>&1; monta 0 249 prueba-v3.mp4 10.375;;
 todo) $B film.py range 0:955:1 $FD >>out/g.log 2>&1; $B film.py ext 0:7:1 $FD >>out/g.log 2>&1; monta 0 1006 el-repartidor-v3.mp4 41.917;;
esac
