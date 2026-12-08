#!/bin/bash
set -e
T=/tmp/claude-0/s/062106279584/scratchpad/tren
V="/root/.claude/uploads/9c2a3110-61ee-5b9e-bd7f-104589d34862/8301be75-tren-317-3d.mp4"
OUT="$1"; BEDG="${2:--15}"; FXG="${3:--7}"
ffmpeg -v error -y -i "$T/voz_nueva2.wav" -i "$T/sfx/bed.wav" -i "$T/sfx/fx.wav" -filter_complex "\
[0:a]aresample=48000,asplit=2[v][key];\
[1:a]volume=${BEDG}dB[bed];[2:a]volume=${FXG}dB[fx];\
[bed][fx]amix=inputs=2:normalize=0[amb];\
[amb][key]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=500:makeup=1[ambd];\
[v][ambd]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map "[a]" -ar 48000 "$T/mezcla_final.wav"
ffmpeg -v error -y -i "$V" -i "$T/mezcla_final.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
