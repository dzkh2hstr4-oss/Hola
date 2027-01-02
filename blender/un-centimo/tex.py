from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random
B='../work/m800.ttf';X='../work/m900.ttf';H='hand.ttf';F=lambda p,s:ImageFont.truetype(p,s)
def phone(name,word,hour='3:00',fx=None):
  w,h=640,1280;im=Image.new('RGB',(w,h),'#0b1a33');d=ImageDraw.Draw(im)
  for y in range(h):d.line([(0,y),(w,y)],fill=(int(14+16*y/h),int(34+40*y/h),int(74+74*y/h)))
  d.text((w/2,150),hour,font=F(X,170),fill='white',anchor='mm');d.text((w/2,275),'Hola, Leo',font=F(B,46),fill='#a9c6ee',anchor='mm')
  d.rounded_rectangle((34,360,w-34,980),48,fill='#f7f9fd');d.ellipse((80,405,160,485),fill='#17a673');d.text((120,443),'€',font=F(X,56),fill='white',anchor='mm')
  d.text((185,445),'Has recibido',font=F(B,46),fill='#55617a',anchor='lm');d.text((w/2,580),'+0,01 €',font=F(X,118),fill='#17a673',anchor='mm');d.line((80,672,w-80,672),fill='#d8dfeb',width=4);d.text((w/2,722),'Mensaje:',font=F(B,42),fill='#8490a8',anchor='mm')
  if word:
    s=170
    while F(X,s).getlength(word)>500:s-=6
    d.text((w/2,850),word,font=F(X,s),fill='#101a30',anchor='mm')
  else:
    for i in(-1,0,1):d.ellipse((w/2+i*70-18,835,w/2+i*70+18,871),fill='#101a30')
  d.rounded_rectangle((w/2-110,1225,w/2+110,1236),6,fill='white');im.save(f'tx/{name}.png')
W=['Sé','dónde','vives','Estoy','dentro','de','la','pared','Hijo']
phone('p0',None)
for i,x in enumerate(W):phone(f'p{i+1}',x)
im=Image.new('RGB',(640,1280),'#0d1c38');d=ImageDraw.Draw(im);d.text((320,95),'Recibidos',font=F(X,74),fill='white',anchor='mm')
for i,x in enumerate(W[:8]):
  y=180+i*126;d.rounded_rectangle((30,y,610,y+110),28,fill='#f7f9fd');d.text((62,y+55),x,font=F(X,60),fill='#101a30',anchor='lm');d.text((582,y+55),'0,01 €',font=F(B,38),fill='#17a673',anchor='rm')
im.save('tx/list.png')
def clock(n,s):
  im=Image.new('RGB',(900,400),'#120506');d=ImageDraw.Draw(im);S={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','5':'afgcd','9':'abcdfg','8':'abcdefg'}
  def dig(c,x,y,w=150,h=290,t=36):
    P={'a':(x+t*.6,y,x+w-t*.6,y+t),'g':(x+t*.6,y+h/2-t/2,x+w-t*.6,y+h/2+t/2),'d':(x+t*.6,y+h-t,x+w-t*.6,y+h),'f':(x,y+t*.6,x+t,y+h/2-t*.3),'b':(x+w-t,y+t*.6,x+w,y+h/2-t*.3),'e':(x,y+h/2+t*.3,x+t,y+h-t*.6),'c':(x+w-t,y+h/2+t*.3,x+w,y+h-t*.6)}
    for k,r in P.items():d.rounded_rectangle(r,12,fill='#ff2a1a' if k in S[c] else '#2a0808')
  dig(s[0],130,55);dig(s[2],400,55);dig(s[3],620,55)
  for y in(140,250):d.ellipse((322,y-20,362,y+20),fill='#ff2a1a')
  g=im.filter(ImageFilter.GaussianBlur(16));Image.blend(im,Image.composite(im,g,im.convert('L').point(lambda v:255 if v>60 else 0)),1).save(f'tx/{n}.png')
clock('c259','2:59');clock('c300','3:00')
def note(n,lines,s,size=(900,1000),c='#22305e'):
  im=Image.new('RGB',size,'#efe0bd');d=ImageDraw.Draw(im);r=random.Random(2)
  for i in range(1500):x,y=r.randrange(size[0]),r.randrange(size[1]);q=r.randrange(1,5);v=r.randrange(-10,4);d.ellipse((x,y,x+q,y+q),fill=(236+v,221+v,184+v))
  y=size[1]/2-(len(lines)-1)*s*.56
  for l in lines:d.text((size[0]/2,y),l,font=F(H,s),fill=c,anchor='mm',stroke_width=1,stroke_fill=c);y+=s*1.12
  im.save(f'tx/{n}.png')
note('note',['Me quedaban','nueve céntimos.','','Los gasté en','hablar contigo.'],128);note('label',['Para Leo'],190,(700,300),'#3a1d12')
im=Image.new('RGB',(1200,800),'#eef3fa');d=ImageDraw.Draw(im);d.rectangle((0,0,1200,120),fill='#b3202c');d.text((50,60),'BANCO',font=F(X,70),fill='white',anchor='lm')
for i,(a,b) in enumerate((('Programado','hace 10 años'),('Titular','FALLECIDO'),('Pagos','9 x 0,01 €'))):y=220+i*190;d.text((60,y),a,font=F(B,50),fill='#75809a',anchor='lm');d.text((60,y+75),b,font=F(X,86),fill='#b3202c' if i==1 else '#13203c',anchor='lm')
im.save('tx/bank.png')
