import json,sys,os
from PIL import Image,ImageDraw
# qa.py s_from s_to out : 3 frames of each shot
C=json.load(open('/root/work/cuts.json'))[int(sys.argv[1]):int(sys.argv[2])];T=[]
for n,a,b in C:
    a,b=round(a*24),round(b*24)
    for u in (.06,.5,.94):
        f=int(a+(b-1-a)*u);p=f'/root/work/fr/{f:05d}.jpg'
        if os.path.exists(p):
            im=Image.open(p).resize((180,320));ImageDraw.Draw(im).text((4,4),f'{n} {f}',fill='yellow');T.append(im)
W=12;s=Image.new('RGB',(W*180,-(-len(T)//W)*320));[s.paste(t,(i%W*180,i//W*320)) for i,t in enumerate(T)];s.save(sys.argv[3]);print(len(T))
