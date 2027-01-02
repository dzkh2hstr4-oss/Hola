#!/bin/bash
export LIB=~/lemo-opuscar; P=$LIB/.venv/bin/python; A=$PWD/out; T=out/m_prov; rm -rf out/fp; mkdir -p $T out/fp
N=$(python3 avance.py $1); echo N=$N; R=$(pgrep -f 'bl/bin/python film.py'); kill -STOP $R
p=(); for k in 0 1 2 3; do FD=out/fp $P post.py $((N*k/4)) $((N*(k+1)/4)) $T/$k.mp4 & p+=($!); done; wait ${p[@]}; kill -CONT $R
printf "file 0.mp4\nfile 1.mp4\nfile 2.mp4\nfile 3.mp4\n" > $T/l.txt; ffmpeg -v error -y -f concat -i $T/l.txt -c copy $T/v.mp4
L=$(echo "scale=4;$N/24"|bc); ffmpeg -v error -y -t $L -i out/mix.wav -af "afade=t=out:st=$(echo "$L-.12"|bc -l):d=0.1" $T/a.wav
(cd $LIB && LEMO_COLOR=bt709 sh core/render/mux.sh $A/m_prov/v.mp4 $A/m_prov/a.wav $A/avance-argentino.mp4 24 0 2>&1 | tail -3)
ffmpeg -v error -y -i out/avance-argentino.mp4 -vf "fps=1,scale=190:-1,tile=10x3" -frames:v 1 out/lv.jpg; ls -la out/avance-argentino.mp4; ps -o stat= -p $R
