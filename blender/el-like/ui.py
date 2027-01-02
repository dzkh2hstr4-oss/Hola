"""Phone screens, drawn with PIL. draw(name, t) -> RGB array 368x808"""
from PIL import Image, ImageDraw, ImageFont
import math, os
W,H=368,808
F='/home/user/Hola/public/fonts/'
import subprocess
def conv(n):
    o=f'/root/work/{n}.ttf'
    if not os.path.exists(o):
        from fontTools.ttLib import TTFont
        f=TTFont(F+n+'.woff2');f.flavor=None;f.save(o)
    return o
B=conv('montserrat-800');S=conv('montserrat-600')
ft=lambda p,z:ImageFont.truetype(p,z)
fB=lambda z:ft(B,z);fS=lambda z:ft(S,z)
PH={}
def photo(n,sz):
    k=(n,sz)
    if k not in PH:
        p=f'/root/work/ph_{n}.png'
        im=Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB',(600,600),{'m':'#88aadd','p':'#ffcc77','c':'#dd88aa'}.get(n[0],'#999'))
        PH[k]=im.resize(sz,Image.LANCZOS)
    return PH[k]
def heart(d,cx,cy,s,fill,outline=None,w=4):
    pts=[]
    for i in range(80):
        a=i*math.pi*2/80
        pts.append((cx+s*16*math.sin(a)**3/17,cy-s*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/17))
    if fill: d.polygon(pts,fill=fill)
    if outline: d.line(pts+pts[:2],fill=outline,width=w,joint='curve')
def circ(im,src,x,y,r,ring=None):
    m=Image.new('L',(r*4,r*4),0);ImageDraw.Draw(m).ellipse((0,0,r*4-1,r*4-1),fill=255);m=m.resize((r*2,r*2),Image.LANCZOS)
    if ring: ImageDraw.Draw(im).ellipse((x-r-5,y-r-5,x+r+5,y+r+5),fill=ring);ImageDraw.Draw(im).ellipse((x-r-2,y-r-2,x+r+2,y+r+2),fill='#fff')
    im.paste(photo(src,(r*2,r*2)),(x-r,y-r),m)
def bar(d,c='#111',h='2:00'):
    d.text((30,16),h,font=fB(19),fill=c)
    for i in range(4): d.rounded_rectangle((268+i*7,32-5-i*3,272+i*7,34),1,fill=c)
    d.rounded_rectangle((304,20,336,35),4,outline=c,width=2);d.rectangle((307,23,314,32),fill='#E4473C')
def profile(t):
    im=Image.new('RGB',(W,H),'#fff');d=ImageDraw.Draw(im);bar(d)
    d.text((W/2,70),'noa.exe',font=fB(25),fill='#111',anchor='mm')
    circ(im,'cara',78,150,46,'#F2447A')
    for x,a,b in ((175,'214','fotos'),(246,'8.902','segs.'),(318,'61','sigue')):
        d.text((x,138),a,font=fB(20),fill='#111',anchor='mm');d.text((x,163),b,font=fS(14),fill='#666',anchor='mm')
    d.text((26,212),'Noa',font=fB(18),fill='#111');d.text((26,236),'superando a mi ex',font=fS(16),fill='#333')
    d.rounded_rectangle((24,272,W-24,312),11,fill='#3B82F6');d.text((W/2,292),'Seguir',font=fB(18),fill='#fff',anchor='mm')
    g=['monte','playa','cumple','cara','playa','monte','cumple','cara','monte','playa','cara','cumple'];off=int(60*t)
    for i,n in enumerate(g):
        x=(i%3)*123;y=330+(i//3)*123-off*0
        im.paste(photo(n,(120,120)),(x,y))
    return im
def post(im,d,y,src,who,when,cap,likes,liked,pulse=0,avatar='cara'):
    circ(im,avatar,40,y+32,21,'#F2447A');d.text((76,y+32),who,font=fB(19),fill='#111',anchor='lm')
    d.text((W-22,y+32),'•••',font=fB(16),fill='#111',anchor='rm')
    im.paste(photo(src,(W,400)) if 0 else photo(src,(400,400)).crop((16,0,16+W,400)),(0,y+66))
    hy=y+500;s=25*(1+.5*pulse)
    if liked: heart(d,42,hy,s,'#F0233C')
    else: heart(d,42,hy,23,None,'#111',4)
    d.ellipse((82,hy-20,122,hy+18),outline='#111',width=4);d.polygon([(112,hy+8),(125,hy+22),(104,hy+17)],fill='#111')
    d.line([(150,hy-16),(188,hy-18),(168,hy+20),(163,hy),(150,hy-16)],fill='#111',width=4,joint='curve')
    d.text((22,hy+50),f'{likes} Me gusta',font=fB(19),fill='#111',anchor='lm')
    d.text((22,hy+80),who,font=fB(17),fill='#111',anchor='lm');d.text((26+d.textlength(who,font=fB(17))+4,hy+80),cap,font=fS(17),fill='#111',anchor='lm')
    d.text((22,hy+110),when,font=fB(17),fill='#8a8a8a',anchor='lm')
def feed(scroll,liked=False,pulse=0,big=0,date_hl=0,likes=None):
    im=Image.new('RGB',(W,H),'#fff');d=ImageDraw.Draw(im);o=-int(scroll*660)
    post(im,d,60+o,'monte','noa.exe','hace 5 meses','aire puro','1.204',False)
    post(im,d,720+o,'playa','noa.exe','HACE 6 AÑOS','veranito','313' if not liked else '314',liked,pulse)
    post(im,d,1380+o,'cumple','noa.exe','hace 9 años','mi día','87',False)
    if date_hl:
        y=720+o+500+110;d.rounded_rectangle((12,y-21,182,y+20),10,fill='#FFD94A',outline='#F0233C',width=int(4*date_hl)+1);d.text((22,y),'HACE 6 AÑOS',font=fB(21),fill='#111',anchor='lm')
    d.rectangle((0,0,W,56),fill='#fff');bar(d)
    if big: heart(d,W/2,720+o+266,150*big,'#F0233C','#fff',9)
    return im
def cop(liked,pulse=0,big=0):
    im=Image.new('RGB',(W,H),'#fff');d=ImageDraw.Draw(im);bar(d,h='2:07')
    post(im,d,60,'cumple','noa.exe','hace 9 años','mi día','88' if liked else '87',liked,pulse)
    d.rounded_rectangle((16,700,W-16,766),16,fill='#EEF2FF' if liked else '#EAF8EE')
    d.text((W/2,733),'agente_paco, te gusta' if liked else 'Ya no te gusta',font=fB(18),fill='#22355E' if liked else '#1E7A3C',anchor='mm')
    if big: heart(d,W/2,326,120*big,'#F0233C','#fff',9)
    return im
def grad(a,b):
    im=Image.new('RGB',(1,H));a=Image.new('RGB',(1,1),a).getpixel((0,0));b=Image.new('RGB',(1,1),b).getpixel((0,0))
    for y in range(H): im.putpixel((0,y),tuple(int(p+(q-p)*y/H) for p,q in zip(a,b)))
    return im.resize((W,H))
def lock(n=1,ex=0,title='Nuevo me gusta',txt=('tu ex ha dado like','a tu foto de hace 6 años')):
    im=grad('#3B2A7A','#F26D8F');d=ImageDraw.Draw(im);bar(d,'#fff')
    d.text((W/2,120),'sábado, 2 de enero',font=fS(19),fill='#fff',anchor='mm');d.text((W/2,200),'2:00',font=fB(104),fill='#fff',anchor='mm')
    y=int(330-60*(1-n));
    if n>0:
        d.rounded_rectangle((16,y,W-16,y+128),26,fill='#FFF6FA');d.rounded_rectangle((32,y+34,90,y+92),15,fill='#F2447A');heart(d,61,y+62,19,'#fff')
        d.text((104,y+32),title,font=fB(19),fill='#111',anchor='lm')
        for k,l in enumerate(txt): d.text((104,y+62+26*k),l,font=fS(16),fill='#333',anchor='lm')
    return im
def call(t):
    im=grad('#14352A','#0B1512');d=ImageDraw.Draw(im);bar(d,'#fff','2:04')
    d.text((W/2,170),'POLICÍA',font=fB(54),fill='#fff',anchor='mm');d.text((W/2,225),'llamando'+'.'*(int(t*3)%4),font=fS(22),fill='#A6E3C2',anchor='mm')
    for k in range(3):
        r=70+int(((t*60+k*40)%120));d.ellipse((W/2-r,400-r,W/2+r,400+r),outline='#3E9A6B',width=3)
    d.ellipse((W/2-66,334,W/2+66,466),fill='#3564B0');d.text((W/2,400),'112',font=fB(46),fill='#fff',anchor='mm')
    d.ellipse((W/2-42,630,W/2+42,714),fill='#E4473C');d.rounded_rectangle((W/2-24,664,W/2+24,680),8,fill='#fff')
    return im
def plane(on):
    im=grad('#20264F','#5A3F92');d=ImageDraw.Draw(im);bar(d,'#fff','2:11')
    d.text((W/2,130),'Modo avión',font=fB(38),fill='#fff',anchor='mm')
    c='#FF9F2E' if on>.5 else '#6a6f92';d.ellipse((74,210,294,430),fill=c)
    p=[(0,-78),(14,-56),(14,-22),(80,18),(80,38),(14,18),(10,52),(32,70),(32,84),(0,74)];p=p+[(-x,y) for x,y in p[::-1]]
    d.polygon([(184+x*.95,318+y*.95) for x,y in p],fill='#fff')
    d.rounded_rectangle((104,510,264,590),40,fill='#35C56B' if on>.5 else '#555A7A');x=104+40+int(80*on);d.ellipse((x-33,517,x+33,583),fill='#fff')
    d.text((W/2,650),'ACTIVADO' if on>.5 else 'desactivado',font=fB(28),fill='#fff',anchor='mm')
    return im
if __name__=='__main__':
    s=Image.new('RGB',(W*7,H));
    for i,x in enumerate((profile(0),feed(0),feed(1,True,.3,.8),feed(1,date_hl=1),lock(),call(1),plane(1))): s.paste(x,(i*W,0))
    s.save('ui.png')
