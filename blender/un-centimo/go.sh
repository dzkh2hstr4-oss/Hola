cd /tmp/claude-0/s/463259725042/scratchpad/ce
T=$(python3 -c "import json;print(int(json.load(open('tl.json'))['total']*24))")
for w in 0 1 2 3; do F=$(python3 -c "
import os
L=[f for f in list(range(0,$T,2))+list(range(1,$T,2)) if not os.path.exists(f'fr/{f:04d}.png')];print(','.join(map(str,L[$w::4])))")
[ -n "$F" ] && ../bl/bv/bin/python -W ignore film.py fr $F 6 66 1 > g$w.log 2>&1 & done; wait
n=$(ls fr/*.png | wc -l); echo frames $n de $T; [ $n = $T ] || exit 1
../v/bin/python mix.py && ../v/bin/python fin.py $T un_centimo.mp4 && ffprobe -v error -show_entries stream=codec_name,nb_frames,width,height,duration -of csv=p=0 un_centimo.mp4
