#!/bin/bash
# acabado + sonido de un tramo ya renderizado · bash montar.sh f0 f1 nombre  -> nombre.mp4 y nombre-sin-musica.mp4
export LIB=~/lemo-opuscar FD=${FD:-out/f}; P=$LIB/.venv/bin/python; A=$PWD/out; T=out/m_$3; mkdir -p $T
$P mix.py & SINMUS=1 $P mix.py & wait
for k in 0 1 2; do $P post.py $(($1+($2-$1)*k/3)) $(($1+($2-$1)*(k+1)/3)) $T/$k.mp4 & done; wait
printf "file 0.mp4\nfile 1.mp4\nfile 2.mp4\n" > $T/l.txt; ffmpeg -v error -y -f concat -i $T/l.txt -c copy $T/v.mp4
S=$(echo "scale=4;$1/24"|bc); L=$(echo "scale=4;($2-$1)/24"|bc)
for z in ":mix" "-sin-musica:mix_sinmusica"; do
 ffmpeg -v error -y -ss $S -t $L -i out/${z#*:}.wav -af "afade=t=out:st=$(echo "$L-.12"|bc -l):d=0.1" $T/a.wav
 (cd $LIB && LEMO_COLOR=bt709 sh core/render/mux.sh $A/m_$3/v.mp4 $A/m_$3/a.wav $A/$3${z%%:*}.mp4 24 0 2>&1 | tail -3)
done
