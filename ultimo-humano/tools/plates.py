# Placas -> dibujo animado: retoques de continuidad, ojos grandes, color plano y tinta
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as g,uniform_filter as u,map_coordinates as mc,median_filter as mf
rng=np.random.default_rng(3);S=2
def load(k): return Image.open(f'img/{k}.webp').convert('RGB')
def iris(a,cx,cy,r):
    y,x=np.mgrid[:a.shape[0],:a.shape[1]];d=np.hypot(x-cx,y-cy)
    L=a.mean(-1);m=np.clip((r-d)/2,0,1)*np.clip((d-r*.36)/2,0,1)
    t=np.clip(L*1.5+.16,0,1)*(.75+.5*(y>cy));c=np.stack([t*.42,t*1.15,t*.62],-1)
    a=a*(1-m[...,None])+np.clip(c,0,1)*m[...,None]
    p=np.clip((r*.40-d)/1.5,0,1)[...,None];a=a*(1-p)
    h=np.clip((r*.24-np.hypot(x-cx+r*.33,y-cy+r*.38))/1.2,0,1)[...,None];return a*(1-h)+h
def big(a,pts,R,k):
    y,x=np.mgrid[:a.shape[0],:a.shape[1]].astype(float);X=x.copy();Y=y.copy()
    for cx,cy in pts:
        d=np.hypot(x-cx,(y-cy)*1.15);w=np.clip(1-d/R,0,1);w=w*w*(3-2*w);s=1-(1-1/k)*w;X+=(x-cx)*(s-1);Y+=(y-cy)*(s-1)
    return np.stack([mc(a[...,c],[Y,X],order=1,mode='nearest') for c in range(3)],-1)
def kuw(a,r):
    m=np.stack([u(a[...,c],r) for c in range(3)],-1);L=a.mean(-1);v=u(L*L,r)-u(L,r)**2;h=r//2;b=None
    for dy in(-h,h):
        for dx in(-h,h):
            mm=np.roll(m,(dy,dx),(0,1));vv=np.roll(v,(dy,dx),(0,1))
            if b is None:b,bv=mm,vv
            else:k=vv<bv;b=np.where(k[...,None],mm,b);bv=np.minimum(bv,vv)
    return b
def toon(a,lift=1.,sat=1.6,rr=(23,17,11)):
    i=Image.fromarray((np.clip(a,0,1)*255).astype('uint8'));i=i.resize((1536,i.height*1536//i.width),3);a=np.asarray(i,np.float32)/255
    b=a
    for r in rr:b=kuw(b,r)
    b=np.clip(b,0,1)**lift;L=b.max(-1)+1e-3
    e=[.07,.2,.36,.56,.8];q=np.array([.045,.17,.34,.56,.82,1.]);t=q[np.digitize(g(L,2.2),e)]
    t=g(t,.9);c=b/L[...,None];m=c.mean(-1,keepdims=True);c=np.clip(m+(c-m)*sat,0,1);o=c*t[...,None]
    s=g(a.mean(-1),2.);d=s-g(a.mean(-1),6.5);o*=(1/(1+np.exp(-(d+.022)*250)))[...,None]
    sh=np.array([.03,.05,.13]);o=o+sh*(1-t[...,None])**2*.55
    return Image.fromarray((np.clip(o,0,1)*255).astype('uint8'))
def grito():
    a=np.asarray(load('grito1'),np.float32)/255;y,x=np.mgrid[:1344,:768]
    a[600:665,175:235]=mf(a[600:665,175:235],(41,41,1))
    for c in range(3):  # quita el punto rojo
        m=np.exp(-(((x-205)/26.)**2+((y-632)/26.)**2));a[...,c]=a[...,c]*(1-m)+np.array([.36,.30,.28])[c]*m
    f=np.exp(-(((x-390)/190.)**4+((y-560)/330.)**4));a=a*(1+.75*f[...,None])      # más luz en la cara
    # barba de tres días
    jaw=np.clip((y-640)/120.,0,1)*(np.hypot((x-392)/215.,(y-700)/275.)<1)*(y<968)*(1-np.exp(-(((x-395)/98.)**6+((y-800)/112.)**6)))
    jaw=g(jaw.astype(float),9);n=g(rng.standard_normal((1344,768)),(1.6,.7));n=(n/n.std()>.15).astype(float)
    a*=(1-jaw*(.30+.38*g(n,.5)))[...,None]
    for p in((283,484,20),(507,480,21)):a=iris(a,*p)
    a=big(a,[(283,486),(507,483)],95,1.38);toon(a,.86).save('plates/grito.jpg',quality=94)
def ojos_src():
    i=load('ojos3');d=ImageDraw.Draw(i);d.polygon([(338,1058),(345,1138),(440,1142),(548,1112),(534,1048),(430,1068)],fill=(10,14,20))
    a=np.asarray(i,np.float32)/255;y,x=np.mgrid[:1344,:768]
    f=np.exp(-(((x-420)/220.)**4+((y-560)/380.)**4));a=a*(1+.4*f[...,None])
    for p in((285,516,27),(533,511,27)):a=iris(a,*p)
    return big(a,[(285,516),(530,512)],110,1.34)
def ojos(): toon(ojos_src(),.9).save('plates/ojos.jpg',quality=94)
def macro(): toon(ojos_src()[200:1040,168:648],.85,1.7,(27,19,13)).save('plates/macro.jpg',quality=94)
def capsula():
    i=load('capsula2');a=np.asarray(i,np.float32)/255
    for y0,y1,x0,x1 in((860,1075,20,700),(1120,1290,350,700)):a[y0:y1,x0:x1]=mf(a[y0:y1,x0:x1],(13,13,1))
    y,x=np.mgrid[:1344,:768]
    for cx,cy in((317,515),(557,508)):
        m=np.clip((26-np.hypot(x-cx,(y-cy)*1.3))/8,0,1)[...,None];L=a.mean(-1,keepdims=True);a=a*(1-m)+np.concatenate([L*.6,L*1.5,L*.8],-1)*m
    f=np.exp(-(((x-400)/240.)**4+((y-560)/300.)**4));toon(a*(1+.45*f[...,None]),.88).save('plates/capsula.jpg',quality=94)
def head(size,cx,top,w,h,hairc,neck,rim,seed,nb=1.27):
    """nuca con pelo corto revuelto -> imagen RGBA (a 4x y reducida)"""
    Q=4;r=np.random.default_rng(seed);I=Image.new('RGBA',(size[0]*Q,size[1]*Q));d=ImageDraw.Draw(I)
    P=lambda x,y:((cx+x*w)*Q,(top+y*h)*Q)
    dk=tuple(int(v*.55) for v in neck)
    d.polygon([P(-.25,.72),P(.25,.72),P(.33,nb),P(-.33,nb)],fill=neck);d.polygon([P(-.25,.72),P(-.02,.72),P(-.06,nb),P(-.33,nb)],fill=dk)
    for sgn,c in((-1,dk),(1,neck)):
        d.ellipse([*P(sgn*.49-.075,.47),*P(sgn*.49+.075,.74)],fill=c,outline=(8,8,16),width=int(w*.018*Q))
    pts=[]
    for k in range(61):
        t=np.pi*(1+k/60);q=1+.022*np.sin(k*1.9)+(.075*r.uniform(.4,1.2) if k%6==3 else 0)
        pts.append(P(np.cos(t)*.47*q,.5+np.sin(t)*.5*q))
    pts+=[P(.47,.62),P(.40,.78),P(.30,.90),P(.24,.97),P(.17,.90),P(.08,.96),P(0,.91),P(-.09,.97),P(-.17,.90),P(-.25,.96),P(-.31,.88),P(-.41,.77),P(-.47,.62)]
    d.polygon(pts,fill=hairc,outline=(8,8,16))
    li=tuple(min(255,int(v*1.75+14)) for v in hairc)
    for x0,x1,y0,y1,t in((-.02,-.27,.10,.46,.035),(.05,.10,.07,.42,.03),(.13,.31,.13,.55,.035),(-.10,-.36,.20,.62,.022),(.02,-.02,.45,.80,.02),(.22,.33,.5,.8,.02)):
        d.polygon([P(x0,y0),P((x0+x1)/2+t,(y0+y1)/2),P(x1,y1),P((x0+x1)/2-t,(y0+y1)/2)],fill=li)
    d.line(pts[40:60],fill=rim,width=int(w*.03*Q),joint='curve')
    return I.resize(size,Image.LANCZOS)
def put(base,depth,H,z):
    b=Image.open(base).convert('RGB');h=H.resize(b.size,3);b.paste(h,(0,0),h);b.save(base,quality=94)
    m=H.split()[3];d=Image.open(depth).convert('L');d.paste(z,(0,0),m);d.save(depth)
def fillhelmet(i,box):   # borra el casco estirando el fondo de los lados
    a=np.asarray(i).copy();x0,x1,y0,y1=box
    for y in range(y0,y1):
        for c in range(3):a[y,x0:x1,c]=np.linspace(a[y,x0-6:x0,c].mean(),a[y,x1:x1+6,c].mean(),x1-x0)
    return Image.fromarray(a)
def pasillo():
    i=fillhelmet(load('pasillo1'),(338,452,372,440));toon(np.asarray(i,np.float32)/255,.9).save('plates/pasillo.jpg',quality=94)
    Image.open('img/pasillo1_d.png').save('plates/pasillo_d.png')
    put('plates/pasillo.jpg','plates/pasillo_d.png',head((768,1344),395,372,92,104,(38,28,30),(96,72,72),(150,225,250),2,1.0),115)
def tierra():
    toon(np.asarray(load('tierra1'),np.float32)/255,.72).save('plates/tierra.jpg',quality=94)
    a=np.asarray(Image.open('img/tierra1_d.png').convert('L')).copy();w=Image.new('L',(768,1344));ImageDraw.Draw(w).polygon([(80,375),(205,222),(738,210),(768,235),(768,968),(705,992),(560,985),(185,962),(80,835)],fill=255)
    w=np.asarray(w)>0;y,x=np.mgrid[:1344,:768];hel=(y<432)&(y>150)&(x>262)&(x<520);a=np.maximum(a,45);a[w&((a<112)|(hel&(y<428)))]=0
    Image.fromarray(a).save('plates/tierra_d.png')
    put('plates/tierra.jpg','plates/tierra_d.png',head((768,1344),388,186,188,196,(24,20,32),(58,46,60),(120,205,255),5),185)
globals()[sys.argv[1]]()
