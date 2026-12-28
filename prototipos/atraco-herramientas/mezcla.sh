# mezcla.sh MOTOR
S=/tmp/claude-0/s/010197394194/scratchpad; D=$S/voz/$1; timeout 100 node $S/t/audio.js || exit 1
ffmpeg -v error -y -i $D/narracion.wav -f s16le -ar 48000 -ac 2 -i $S/voz/fx.pcm -filter_complex "[0:a]aformat=channel_layouts=stereo,asplit=2[v][k];[1:a]loudnorm=I=-24:TP=-6:LRA=14,aresample=48000[f];[f][k]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=280[fd];[v][fd]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[m]" -map "[m]" -c:a pcm_s16le $D/mezcla.wav
for f in $D/narracion.wav $D/mezcla.wav; do ffmpeg -hide_banner -nostats -i $f -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak|LRA):"; ffprobe -v error -show_entries format=duration -of csv=p=0 $f; done
ffmpeg -v error -y -f s16le -ar 48000 -ac 2 -i $S/voz/fx.pcm -lavfi "showwavespic=s=1600x200" -frames:v 1 $S/t/wfx.png; ffmpeg -v error -y -i $D/mezcla.wav -lavfi "showwavespic=s=1600x200" -frames:v 1 $S/t/wm.png
