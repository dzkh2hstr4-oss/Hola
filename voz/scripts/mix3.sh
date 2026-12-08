#!/bin/bash
set -e
T=/tmp/claude-0/s/062106279584/scratchpad/tren
V="/root/.claude/uploads/9c2a3110-61ee-5b9e-bd7f-104589d34862/8301be75-tren-317-3d.mp4"
OUT="$1"
ffmpeg -v error -y -i "$T/vc_full.wav" -af "aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:110.466667,loudnorm=I=-15.9:TP=-2:LRA=11" -ar 48000 "$T/voz_vc.wav"
ffmpeg -v error -y -i "$T/sep/htdemucs/orig/no_vocals.wav" -i "$T/voz_vc.wav" -filter_complex "[0:a]aresample=48000[b];[b][1:a]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]" -map "[a]" -ar 48000 "$T/mezcla3.wav"
ffmpeg -v error -y -i "$V" -i "$T/mezcla3.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
