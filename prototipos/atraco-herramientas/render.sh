# render.sh MOTOR SALIDA
S=/tmp/claude-0/s/010197394194/scratchpad;D=$S/voz/$1;cd $S/t
N=$(python3 -I -c "import json;print(int(sum(json.load(open('$D/voz.json'))['len'])*30))");Q=$(((N+3)/4))
for i in 0 1 2 3;do a=$((i*Q));b=$((a+Q));[ $b -gt $N ]&&b=$N;node cap.js $a $b $D/p$i.mp4 > $D/p$i.log 2>&1 & done;wait
for i in 0 1 2 3;do echo "file '$D/p$i.mp4'";done > $D/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/l.txt -i $D/mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $2 && ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $2;ls -la $2;grep -h PAGEERR $D/p*.log
