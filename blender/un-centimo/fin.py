import cv2,numpy as np,json,os,sys,subprocess,math
from PIL import Image,ImageDraw,ImageFont
N=int(sys.argv[1]);OUT=sys.argv[2];W,H=1080,1920;FPS=24
SH=json.load(open('cuts.json'));C=[(a,SH[k+1][1]) for k,(n,a) in enumerate(SH[:-1])];NM=[n for n,_ in SH[:-1]]
TL=json.load(open('tl.json'));G=[]
for l in TL['lines']:
  g=[]
  for w in l['words']:
    if w[0]>N/FPS:break
    g.append(w)
    if sum(len(x[2])+1 for x in g)>=13 or w[2][-1] in ',.?…':G.append(g);g=[]
  if g:G.append(g)
KEY={'céntimo.','palabra.','«Sé».','«dónde».','«vives».','«Estoy».','«dentro».','«de».','«la».','«pared».','nadie.','blanca.','años.','murió','¿Quién?','martillo.','golpea.','caja','nombre.','pared,','hombros.','nota.','nueve','hablar','contigo.','ocho.','Hijo.','tres.','tres,'}
F={s:ImageFont.truetype('../work/m800.ttf',s) for s in range(70,112,2)}
def cap(im,t):
  for i,g in enumerate(G):
    a=g[0][0];b=min(g[-1][1]+.35,G[i+1][0][0] if i+1<len(G) else 99)
    if a<=t<b:break
  else:return im
  k=min(1,(t-a)/.13);sc=int((72+22*(1-(1-k)**3)+ (6*math.sin(k*math.pi)))//2*2);f=F[max(70,min(94,sc))];ov=Image.new('RGBA',(W,300));d=ImageDraw.Draw(ov);tx=[w[2].strip(',.…') for w in g];sp=f.getlength(' ');wd=[f.getlength(x) for x in tx];x=(W-sum(wd)-sp*(len(tx)-1))/2
  for w,s,l in zip(g,tx,wd):
    on=t>=w[0]-.02;c=((255,214,64) if w[2] in KEY else (255,255,255)) if on else (205,205,220);d.text((x,150),s,font=f,fill=c+((255 if on else 120),),stroke_width=7,stroke_fill=(28,18,48,255 if on else 120),anchor='lm');x+=l+sp
  o=np.asarray(ov).astype(np.float32);al=o[...,3:]/255;y=1300;sh=cv2.GaussianBlur(al,(0,0),12)[...,None]*.45 if al.ndim==3 else 0
  r=im[y:y+300];r=r*(1-np.roll(sh,8,0));im[y:y+300]=r*(1-al)+o[...,:3]/255*al;return im
rg=np.random.default_rng(1);P=rg.random((70,5));yy,xx=np.mgrid[0:H,0:W].astype(np.float32);V=(1-.13*np.clip((((xx/W-.5)**2*1.1+(yy/H-.5)**2)*2.1),0,1)**1.3)[...,None]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-map','0:v','-map','1:a','-t',str(N/FPS),'-af',f'afade=t=out:st={N/FPS-0.12:.3f}:d=0.12','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(N):
  t=i/FPS;a=cv2.imread(f'fr/{i:04d}.png')[...,::-1];a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255;a=np.clip(a,0,1)
  a=np.clip(a+.7*(a-cv2.GaussianBlur(a,(0,0),1.8)),0,1);c=next(j for j,(s,e) in enumerate(C) if s<=t<e);city=False
  s=cv2.resize(np.clip(a-.72,0,1),(W//4,H//4));bl=cv2.GaussianBlur(s,(0,0),7)+.8*cv2.GaussianBlur(s,(0,0),24);a=a+cv2.resize(bl,(W,H))*.28
  l=a.mean(2,keepdims=True);a=l+(a-l)*1.06
  lay=np.zeros((H//2,W//2,3),np.float32);snow=False
  for q in P:
    z=.4+q[2];x=(q[0]*W/2+(18*math.sin(t*1.3+q[3]*6)+t*14*z))%(W/2);y=(q[1]*H/2+(t*(70 if snow else -16)*z))%(H/2);al=(.5 if snow else .30)*(.55+.45*math.sin(t*3+q[4]*9));col=(1,1,1) if snow else ((1,.72,.95) if city else (1,.86,.6));cv2.circle(lay,(int(x),int(y)),int(1+2.6*z*q[4]),tuple(v*al for v in col),-1,cv2.LINE_AA)
  a=a+cv2.resize(cv2.GaussianBlur(lay,(0,0),1.3),(W,H))*.8
  for j,(st,e) in enumerate(C): # quick push smear around each cut
    fr=min(abs(t-st),9) if j else 9
    if fr<.09:
      n=int(44*(1-fr/.09));
      if n>2:a=cv2.blur(a,(1,n)) if j%2 else cv2.blur(a,(n,1))
  a=np.clip(cap(a*V,t),0,1);p.stdin.write((a*255+.5).astype(np.uint8).tobytes())
p.stdin.close();p.wait()
