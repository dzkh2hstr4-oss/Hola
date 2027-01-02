# Acabado: barridos, brillo, grano, subtítulos · python post.py f0 f1 salida.mp4
import sys,json,subprocess,numpy as np,cv2,os
from PIL import Image,ImageDraw,ImageFont
FD=os.environ.get('FD','out/f');HK=False
TL=json.load(open(os.environ.get('TLF','timeline.json')));F0,F1=int(sys.argv[1]),int(sys.argv[2]);W,H=1080,1920;FPS=24
KEY={'Mala','idea.','¡Llegó','revés.','plata.','patrulleros!','torta!','torta.','trencito.','¡Muy','rica!','Eh...','pasamontañas,','banco.','¡Mala','idea,','cuatro','llegado','jefe!','yo.','revés,','Pulga,','plan?','pasta.','genio.','policía.','¡Veinte','cumpleaños,','¡Queremos','tarta!','tarta.','chocolate!','Canta','comisario.','conga.','¡Está','buenísima!','moneda.','frío.'}
fo={s:ImageFont.truetype('fonts/Lilita.ttf',s) for s in range(70,151,2)};cache={}
def word(s,key,sz):
    k=(s,key,sz)
    if k not in cache:
        f=fo[sz];x0,y0,x1,y1=f.getbbox(s);P=40;im=Image.new('RGBA',(x1-x0+2*P,sz*2));d=ImageDraw.Draw(im);o=(P-x0,sz//3);d.text((o[0],o[1]+7),s,font=f,fill=(12,10,24,255),stroke_width=11,stroke_fill=(12,10,24,255));d.text(o,s,font=f,fill=(64,232,214) if key else (255,246,224),stroke_width=9,stroke_fill=(20,16,38));cache[k]=np.array(im).astype(np.float32)
    return cache[k]
EX=TL.get('ext',[]);mp=lambda a:a+sum(round(e*FPS)/FPS for c,e in EX if c<=a+1e-6)
SEQ=[]
for f_ in range(round(TL['dur']*FPS)):
    for i_,(c_,e_) in enumerate(EX):
        if f_==int(np.ceil(c_*FPS-.5)):SEQ+=[f'x{i_}_{j:02d}' for j in range(round(e_*FPS))]
    SEQ.append(f'{f_:05d}')
F1=min(F1,len(SEQ));SUB=[(mp(x),mp(x)+min([y]+[c for c,_ in EX if c>x])-x,q) for x,y,q in TL['sub']]
WH={}   # cortes limpios, sin transiciones
yy,xx=np.mgrid[:H,:W];vig=(1-.20*np.clip(np.hypot((xx-W/2)/W,(yy-H/2)/H)*1.35-.35,0,1)**1.5)[...,None].astype(np.float32);rng=np.random.default_rng(1);GR=[cv2.GaussianBlur(rng.standard_normal((H,W,1)).astype(np.float32),(0,0),.8)[...,None]*3.4 for _ in range(6)]
if HK:   # lente de mirilla: abombado, aro y aberración de color
    R_=670;cx,cy=540,900;dx=(xx-cx)/R_;dy=(yy-cy)/R_;rr=np.hypot(dx,dy);mp=[]
    for ca in(1.012,1,.988):
        q=(.50+.44*np.clip(rr,0,1.2)**2.2)*ca;mp.append(((540+dx*q*R_*1.12).astype(np.float32),(960+dy*q*R_*1.5).astype(np.float32)))
    EDG=np.clip((1-rr)/.035,0,1)[...,None]*(1-.75*np.clip((rr-.62)/.38,0,1)**1.6)[...,None];ANG=np.arctan2(dy,dx);RING=(np.exp(-((rr-1.022)/.014)**2)*(.35+.65*np.clip(np.cos(ANG+2.2),0,1)**2))[...,None]*np.array([40,120,190])
pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',sys.argv[3]],stdin=subprocess.PIPE)
for f in range(F0,F1):
    t=(f+.5)/FPS;a=cv2.imread(f'{FD}/{SEQ[f]}.jpg');a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    if HK and (t<.95 or t>=2.15):a=np.stack([cv2.remap(a[...,c],*mp[c],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT) for c in range(3)],-1)
    a=a+.45*(a-cv2.GaussianBlur(a,(0,0),1.6))
    s=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(np.clip(s-195,0,None),(0,0),14);a=a+.45*cv2.resize(b,(W,H))
    for c,d in ((mp(c_),d_) for c_,d_ in WH.items()):
        dt=t-c
        if -.13<dt<.15:
            k=1-abs(dt)/(.13 if dt<0 else .15);n=int(420*k**1.4)|1;sh=int((-1 if dt<0 else 1)*d*-260*k**2)
            a=np.roll(a,sh,1);a=cv2.blur(cv2.copyMakeBorder(a,0,0,n,n,cv2.BORDER_REFLECT),(n,1))[:,n:-n]
    g=np.clip(a/255,0,None);g=1.12*g**.97;g=np.where(g>.74,.74+.25*np.tanh((g-.74)/.25),g)*vig;L=g.mean(-1,keepdims=True);g=L+(g-L)*1.24;g=g+(np.array([.055,-.008,.030])*(1-np.clip(L*2.4,0,1))+np.array([-.030,.006,.030])*np.clip(L*1.8-.8,0,1))*(L>.02)
    a=g*255+GR[f%6]*(.35+.65*(1-L))*(L>.004)
    if HK and (t<.95 or t>=2.15):a=a*EDG+RING
    if HK and t>3.12:a=a*0
    for x,y,wd in SUB:
        if x-.02<=t<y:
            p=min(1,(t-x+.02)/.13);sc=.72+.28*(1+2.2*(p-1)**3+1.2*(p-1)**2);key=wd in KEY;sz=int((118 if key else 100)*sc/2)*2;sz=max(70,min(150,sz))
            while sz>72 and fo[sz].getlength(wd.upper())>880:sz-=2
            im=word(wd.upper(),key,sz);h,w=im.shape[:2];X=(W-w)//2;Y=1380-h//2;al=im[...,3:]/255;a[Y:Y+h,X:X+w]=a[Y:Y+h,X:X+w]*(1-al)+im[...,2::-1]*al;break
    pr.stdin.write(np.clip(a,0,255).astype(np.uint8).tobytes())
pr.stdin.close();pr.wait()
