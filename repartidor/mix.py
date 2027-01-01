# Música y efectos sintetizados + voz
import sys,json,numpy as np,soundfile as sf,os
sys.path.insert(0,os.environ['LIB']+'/core/audio')
from sfx import *
from scipy.signal import fftconvolve
TL=json.load(open('timeline.json'));FR=24;EX=[(c,round(e*FR)/FR) for c,e in TL['ext']];mp=lambda a:a+sum(e for c,e in EX if c<=a+1e-6);D0=TL['dur'];D=D0+sum(e for _,e in EX);N=int(D*SR);w=TL['w'];o=TL['o'];rng=np.random.default_rng(4);mus=np.zeros((N,2));fx=np.zeros((N,2));T=np.arange(N)/SR
def put(b,s,at,g=1.,pan=0.):put0(b,s,mp(at),g,pan)
def put0(b,s,at,g=1.,pan=0.):
    i=int(at*SR)
    if i>=N:return
    s=s[:N-i];b[i:i+len(s),0]+=s*g*np.cos((pan+1)*np.pi/4);b[i:i+len(s),1]+=s*g*np.sin((pan+1)*np.pi/4)
def rev(s,d=1.2,m=.2):
    L=int(d*SR);ir=rng.standard_normal((L,2))*np.exp(-np.arange(L)/SR*(5/d))[:,None];ir=np.stack([lp(ir[:,0],4200),lp(ir[:,1],4200)],1);ir/=np.sqrt((ir**2).sum(0))
    return s+m*np.stack([fftconvolve(s[:,c],ir[:,c])[:len(s)] for c in(0,1)],1)
def boom(f=46,d=1.6):
    t=t_(d);return norm(np.sin(2*np.pi*(f*t+38*(1-np.exp(-t*16))/16))*np.exp(-t*2.8)+.45*lp(noise(d),240)*np.exp(-t*9))
def bell(f,d=1.6):
    t=t_(d);return norm(sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in((1,1,3),(2,.45,4.5),(3.01,.25,7),(4.2,.12,12))))
def timbre(at):   # ding-dong
    put(fx,bell(784),at,.24,-.1);put(fx,bell(622,2.2),at+.42,.24,.1);put(fx,click(.8),at-.02,.2)
def pz(f,d=.32):
    t=t_(d);return norm((np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)*np.exp(-t*12)+.28*np.sin(6*np.pi*f*t)*np.exp(-t*22))*np.exp(-t*11)+.15*noise(d)*np.exp(-t*160))
def bs(f,d=.3):
    t=t_(d);return norm(np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*7))
m=lambda n:440*2**((n-69)/12)
def groove(a,b,bpm,g=1,full=True,base=57):
    s=30/bpm;k=0;t=a;B=[0,None,7,None,3,None,7,6, 5,None,8,None,7,None,3,2];H=[None,12,None,15,None,12,14,None,None,17,None,15,None,11,None,14]
    while t<b-.05:
        i=k%16
        if B[i] is not None:put(mus,bs(m(base-12+B[i])),t,.11*g);put(mus,pz(m(base+B[i])),t,.075*g,-.35)
        if H[i] is not None:put(mus,pz(m(base+12+H[i]-12)),t,.07*g,.4)
        if full:
            if i%4==2:put(mus,norm(bp(noise(.06),2500,9000)*np.exp(-t_(.06)*60)),t,.05*g,.15)
            if i%8==0:put(mus,boom(58,.25),t,.10*g)
            if i%8==4:put(mus,norm(bp(noise(.12),900,5000)*np.exp(-t_(.12)*35)),t,.055*g)
        k+=1;t+=s
def drone(a,b,f=55,g=.05):
    t=T;e=np.clip((t-a)/.6,0,1)*np.clip((b-t)/.12,0,1)
    for q,am in((1,1),(1.5,.5),(1.189,.45),(2.0,.25)):
        for c,dt in((0,-.3),(1,.3)):mus[:,c]+=g*am*e*(np.sin(2*np.pi*(f*q+dt)*t)+.3*np.sin(4*np.pi*(f*q+dt)*t+1))*(1+.3*np.sin(2*np.pi*.4*t+q))
# --- música
off0=w['10'][4];BED=.022
# cama de fondo: suave y continua (marimba + bajo + escobillas + colchón), nunca por encima de la voz
bed=np.zeros((N,2))
def bedput(x,at,g,pan=0):put0(bed,x,at,g,pan)
def mar(f,d=.9):
    t=t_(d);return norm(np.sin(2*np.pi*f*t)*np.exp(-t*6)+.22*np.sin(2*np.pi*3.93*f*t)*np.exp(-t*22)+.06*noise(d)*np.exp(-t*220))
CH=[(57,(60,64,69)),(57,(60,64,67)),(53,(60,65,69)),(52,(59,62,68))];MEL=[(0,76),(1.5,72),(2,71),(3,72),(4,69),(6,64),(6.5,67),(8,69),(9.5,72),(10,74),(11,72),(12,71),(13.5,68),(14,71),(15,64)]
bt=60/96.;bar=4*bt;nb=int(D/bar)+1
for b in range(nb):
    a0=b*bar;ro,ch=CH[b%4]
    for q,st in((0,0),(1.5,0),(2.5,7),(3.5,0)):t=t_(.55);bedput(norm(np.sin(2*np.pi*m(ro-12+st)*t)*np.exp(-t*4.5)+.25*np.sin(4*np.pi*m(ro-12+st)*t)*np.exp(-t*9)),a0+q*bt,.60)
    for q in(.5,1.5,2.5,3.5):
        for z,n_ in enumerate(ch):bedput(mar(m(n_),.5),a0+q*bt+z*.012,.15,(z-1)*.5)
    for q in range(8):bedput(norm(bp(noise(.07),5000,11000)*np.exp(-t_(.07)*55)),a0+q*bt/2,.07 if q%2 else .035,.3)
    for q in(1,3):bedput(norm(bp(noise(.16),1200,5200)*np.exp(-t_(.16)*26)),a0+q*bt,.11,-.1)
    t=t_(bar+.3);pad=sum(np.sin(2*np.pi*m(n_)*t+n_)+.5*np.sin(2*np.pi*m(n_)*1.004*t) for n_ in ch)*np.minimum(1,t/.4)*np.clip((bar+.3-t)/.3,0,1);bedput(norm(lp(pad,1400)),a0,.11)
for k in range(nb//4+1):
    for q,n_ in MEL:bedput(mar(m(n_),1.),k*4*bar+q*bt,.26,.25*(-1)**int(q))
bed=np.stack([lp(bed[:,c],6500) for c in(0,1)],1);ap=np.clip((T-mp(off0))/.25,0,1)*np.clip((mp(TL['on'])+.25-T)/.25,0,1);bed*=(1-.75*ap)[:,None]   # en el apagón casi desaparece
bed*=BED/np.sqrt(np.mean(bed**2))
for a in(w['02'][7],):put(mus,boom(44,1.9),a,.26);[put(mus,np.sin(2*np.pi*m(n)*t_(1.1))*np.exp(-t_(1.1)*3),a,.05,p) for n,p in((57,-.5),(60,0),(63,.5),(66,.2))]
# --- ambiente
fx+=np.stack([lp(noise(D),300),lp(noise(D),300)],1)[:N]*.012*(1-((T>mp(31.69))&(T<mp(33.33))))[:,None]
t=t_(.75);gr0=norm(lp(np.sign(np.sin(2*np.pi*np.cumsum(70+26*np.sin(2*np.pi*3.1*t)+9*rng.standard_normal(len(t)).cumsum()/900)/SR)),300)*np.sin(np.pi*t/.75)**1.1);put(fx,gr0,.46,.30)   # tripas
put(fx,pop(),1.14,.14);put(fx,whoosh(.22),1.30,.12);put(fx,click(1.5),1.76,.35);put(fx,pop(),1.77,.16)
tt=t_(.13);put(fx,np.sin(2*np.pi*1320*tt)*np.hanning(len(tt)),2.55,.10);put(fx,np.sin(2*np.pi*1760*tt)*np.hanning(len(tt)),2.66,.10)
timbre(TL['bell0']);timbre(TL['bell'])
a=w['02'][3];put(fx,clack(.8),a-.12,.28);put(fx,creak(),a,.16)
for c in(1.98,5.72,7.02,7.72,10.36,14.46,18.17,21.0,26.36):put0(fx,whoosh(.3),mp(c+.06)-.16,.16,(-1)**int(c)*.3)
put(fx,boom(60,.5),7.1,.4);put(fx,pop(),7.1,.2)
put(fx,norm(bp(noise(.5),400,2200)*np.sin(np.pi*t_(.5)/.5)**2),7.15,.06)
tt=t_(.3);put(fx,np.sin(2*np.pi*(380*tt+500*tt**2))*np.sin(np.pi*tt/.3),w['04'][2]-.02,.09)
put(fx,clack(.5),w['05'][3]-.12,.25);put(fx,thump(),w['05'][3]-.05,.22)
i=0;t=14.52
while t<18.4:put(fx,step(),t,.07+.18*(t-14.5)/3.9,(-1)**i*.2);t+=1/5.4;i+=1
put(fx,boom(64,.5),18.24,.3);put(fx,pop(),w['06'][16],.25);put(fx,bell(1568,.8),w['06'][17],.08)
put(fx,bell(1046,1.6),w['07'][1]-.1,.22);n=norm(bp(noise(1.0),120,900)*np.sin(np.pi*t_(1.)/1.)**.6);put(fx,n,w['07'][2]-.05,.09);put(fx,thump(),w['07'][2]+.95,.3)
put(mus,boom(40,2.),w['07'][7]-.05,.25)
t=t_(1.1);gr=norm(lp(np.sign(np.sin(2*np.pi*np.cumsum(62+22*np.sin(2*np.pi*2.3*t)+9*rng.standard_normal(len(t)).cumsum()/900)/SR)),260)*np.sin(np.pi*t/1.1)**1.2)   # tripas
put(fx,gr,w['08'][5]+.35,.24);put(fx,gr[::-1],w['08'][3]-.1,.12,.4)
for c in(.0,.13,.26):put(fx,pop(),w['09'][7]-.55+c*.5,.08)
b=w['09'][10]+.1;put(fx,norm(hp(noise(.16),1200)*np.exp(-t_(.16)*30)*(rng.random(int(round(.16*SR)))>.6)),b,.42);put(fx,clack(1.3),b,.3);put(fx,boom(55,.9),b,.55)
for k in range(4):put(fx,norm(bp(noise(.09),700,3500)*np.exp(-t_(.09)*40)),b+.35+k*.2,.10)
off=w['10'][4];tt=t_(.55)
for c in(-.34,-.22,-.08):put(fx,norm(bp(noise(.07),2000,8000)*np.exp(-t_(.07)*50)),off+c,.14)
put(fx,np.tanh(3*np.sin(2*np.pi*(120*tt-95*tt**2)))*np.exp(-tt*4),off,.12);put(fx,boom(44,.9),off+.45,.5)
for i in range(18):put(fx,pz(m(76+(i*5)%13),.2),off+.37+i*.085,.085,((i*.37)%1)*1.4-.7)
on=TL['on']
for c in(0,.09,.2):put(fx,norm(bp(noise(.05),2500,9000)*np.exp(-t_(.05)*60)),on+c,.14)
put(fx,bell(523,1.2),on+.2,.08);put(fx,pop(),w['11'][9],.16);put(fx,pop(),w['11'][13],.16)
n=norm(bp(noise(.75),500,2400)*np.sin(np.pi*t_(.75)/.75)**2);put(fx,n,o['12']+.0,.05)
# --- voz
import soxr
v=soxr.resample(np.load('out/voz.npy').astype(float),44100,SR);N0=int(D0*SR);v=np.pad(v,(0,N0))[:N0];v=hp(v,80);ks=sorted(o)
def nivela(z,q):   # cada trozo entre pausas al mismo volumen, para que un grito no hunda lo que se dice antes
    h=SR//50;n=len(z)//h;r=np.sqrt((z[:n*h].reshape(n,h)**2).mean(1));on_=r>r.max()*.03;sg=[];k=0
    while k<n:
        if on_[k]:
            j=k
            while j<n and on_[j:j+8].any():j+=1
            sg.append([k,j]);k=j
        k+=1
    sg=[x for x in sg if x[1]-x[0]>=6] or [[0,n]];g=[]
    for c,d in sg:
        y=r[c:d];g.append((.16*(1.2 if q=='06' and c*h/SR>3.3 else 1.35 if q=='06' and c*h/SR<.5 else 1))/np.sqrt((y[y>y.max()*.15]**2).mean()))
    tot=.16/np.sqrt(np.mean(z[np.abs(z)>.03]**2));g=np.clip(g,tot*.6,tot*4);mid=[(sg[i][1]+sg[i+1][0])/2 for i in range(len(sg)-1)]
    xs=[0];ys=[g[0]]
    for i,c in enumerate(mid):xs+=[c-2,c+2];ys+=[g[i],g[i+1]]
    xs.append(n);ys.append(g[-1]);return z*np.interp(np.arange(len(z))/h,xs,ys)
for i,q in enumerate(ks):   # nivela frase a frase
    a,b=int((o[q]-.03)*SR),int(((o[ks[i+1]]-.03) if i<11 else D0)*SR);z=v[a:b];m_=np.abs(z).max();z=compress(z/m_*.9);v[a:b]=nivela(z,q)
v0=v;v=np.zeros(N)
for i,q in enumerate(ks):
    a=int((o[q]-.03)*SR);b=int(((o[ks[i+1]]-.03) if i<11 else D0)*SR);p=int((mp(o[q])-.03)*SR);z=v0[a:b][:N-p];v[p:p+len(z)]+=z
V=np.stack([v,v],1)*.72;V=rev(V,.9,.07)
e=np.convolve(np.abs(v),np.ones(int(.12*SR))/int(.12*SR),'same');e=np.clip(e/.05,0,1);k=int(.1*SR);e=np.convolve(e,np.ones(k)/k,'same');corre=np.clip((T-mp(o['06'])+.3)/.3,0,1)*np.clip((mp(o['07'])-T)/.3,0,1);bg=(rev(mus,1.2,.18)*.8+rev(fx,1.,.16)*.72)*(1-.5*e)[:,None]+rev(bed,1.3,.2)*(1-.28*e*(1-corre))[:,None]
x=V+bg*.95;x[-int(.06*SR):]*=np.linspace(1,0,int(.06*SR))[:,None]
x=np.stack([limit(x[:,c]/max(1,np.abs(x).max()/1.2)) for c in(0,1)],1);sf.write('out/mix.wav',x,SR,subtype='PCM_24')
w={q:[mp(x) for x in w[q]] for q in w}
print('voz/fondo dB',{q:round(20*np.log10(np.sqrt(np.mean(V[int(w[q][0]*SR):int((w[q][-1]+.3)*SR)]**2))/np.sqrt(np.mean(bg[int(w[q][0]*SR):int((w[q][-1]+.3)*SR)]**2))),1) for q in w})
