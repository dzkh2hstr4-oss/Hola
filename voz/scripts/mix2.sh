#!/bin/bash
set -e
T=/tmp/claude-0/s/062106279584/scratchpad/tren
V="/root/.claude/uploads/9c2a3110-61ee-5b9e-bd7f-104589d34862/8301be75-tren-317-3d.mp4"
OUT="$1"; inputs=(); filt=""; i=0
while read -r s f; do
  ms=$(python3 -c "print(int(round($s*1000)))"); inputs+=(-i "$f")
  filt+="[$i:a]aresample=48000,aformat=channel_layouts=stereo,adelay=${ms}|${ms}[v$i];"; i=$((i+1))
done < <(python3 -c "import json;[print(s,f) for s,f,*_ in json.load(open('$T/plan.json'))]")
mixin=""; for ((k=0;k<i;k++)); do mixin+="[v$k]"; done
filt+="${mixin}amix=inputs=$i:normalize=0,apad,atrim=0:110.466667,loudnorm=I=-15.9:TP=-2:LRA=11[voz]"
ffmpeg -v error -y "${inputs[@]}" -filter_complex "$filt" -map "[voz]" -ar 48000 "$T/voz_nueva2.wav"
ffmpeg -v error -y -i "$T/sep/htdemucs/orig/no_vocals.wav" -i "$T/voz_nueva2.wav" -filter_complex "[0:a]aresample=48000[b];[b][1:a]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]" -map "[a]" -ar 48000 "$T/mezcla2.wav"
ffmpeg -v error -y -i "$V" -i "$T/mezcla2.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
