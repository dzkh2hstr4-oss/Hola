import json,numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;s=open('film.py').read();i=s.index("SH=[");TL=json.load(open('tl.json'));LN={l['id']:l for l in TL['lines']};A=lambda i:LN[i]['a'];W=lambda i,k:LN[i]['words'][k][0];exec(s[i:s.index("\n",i)]);CT=dict(SH);TOT=TL['total'];N=int(TOT*SR);rg=np.random.default_rng(3);json.dump(SH,open('cuts.json','w'))
T=lambda d:np.arange(int(d*SR))/SR;nz=lambda d:rg.standard_normal(int(d*SR))
def filt(x,lo=None,hi=None):
  if lo:x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x)
  if hi:x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x)
  return x
nrm=lambda x:x/max(1e-9,np.abs(x).max())*.9
def sweep(a,b,d):t=T(d)/d;return np.sin(2*np.pi*np.cumsum(a*(b/a)**t)/SR)
def whoosh(d=.45):x=nz(d);t=np.linspace(0,1,len(x));e=np.sin(np.pi*t**.7)**2;return nrm((filt(x,300,900)*(1-t)+filt(x,900,3500)*t*.8)*e)
def pop(f=420):d=.09;return nrm(sweep(f,f*2.4,d)*np.exp(-T(d)*38))
def ding(f=1568,d=.9):t=T(d);return nrm(sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,1,5),(2.01,.5,8),(3.02,.25,12)))*np.minimum(1,t*400))
def thud(d=.5,f=95):return nrm(sweep(f,32,d)*np.exp(-T(d)*8)+filt(nz(d),hi=700)*np.exp(-T(d)*22)*.7)
def boom(d=2.2):return nrm(np.tanh(2*(filt(nz(d),hi=200)*np.exp(-T(d)*3)+sweep(72,26,d)*np.exp(-T(d)*2)*1.6)))
def paper():d=.22;return nrm(filt(nz(d),1800,9000)*np.sin(np.pi*np.linspace(0,1,int(d*SR)))*(.5+.5*rg.random(int(d*SR))))
def scrib(d):t=T(d);return nrm(filt(nz(d),1500,5200)*(.35+.65*np.abs(np.sin(2*np.pi*4.1*t)))*(np.sin(2*np.pi*.9*t)>-.8))
def chew():return nrm(np.concatenate([np.r_[filt(nz(.07),700,5000)*np.exp(-T(.07)*45),np.zeros(int(.11*SR))] for _ in range(3)]))
def creak(d=.9):t=T(d);f=230+110*np.sin(t*5);x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*(np.sin(2*np.pi*np.cumsum(28+22*t/d)/SR)>.3);return nrm(filt(x,300,3000)*np.sin(np.pi*t/d)**.5)
def click():return nrm(filt(nz(.03),2000)*np.exp(-T(.03)*200))
fx=np.zeros(N);mu=np.zeros((N,2))
def put(x,t,g,b=None):
  i=max(0,int(t*SR));x=x[:max(0,N-i)];(fx if b is None else b)[i:i+len(x)]+=x*g

PG={n:CT[n] for n in('a3','c','d','e1','g','h1','n1','n2','o1','w1')}
def vib(d=.5):t=T(d);return nrm((np.sign(np.sin(2*np.pi*155*t))*.5+filt(nz(d),hi=400)*.4)*(np.sin(2*np.pi*11*t)>-.5)*np.minimum(1,(d-t)*20))
def lockc():return nrm(np.concatenate([click(),np.zeros(1500),thud(.12,210)]))
def crash():d=1.3;x=nz(d)*np.exp(-T(d)*5)*.8+filt(nz(d),hi=600)*np.exp(-T(d)*7)*1.5+sweep(130,34,d)*np.exp(-T(d)*6)*1.6;return nrm(np.tanh(2*x))
def rocks():
  o=np.zeros(int(1.3*SR))
  for k in range(22):p=rg.random()**1.4*1.1;x=thud(.10,rg.uniform(120,420))*rg.uniform(.2,.9);i=int(p*SR);o[i:i+len(x)]+=x[:len(o)-i]
  return nrm(o)
def thunder(d=3):t=T(d);return nrm(filt(nz(d),hi=170)*(np.exp(-t*1.3))*(1+.7*np.sin(t*7))*np.minimum(1,t*9))
for n in('a2','d','e2','f1','f2','f3','i1','i2','j1','j2','l','o2','p1','q1','r1','s','t2'):put(whoosh(),CT[n]-.17,.12)
for n,t in PG.items():put(vib(),t,.16);put(ding(1320 if n!='w1' else 1046,1.0),t+.03,.20 if n!='w1' else .24);(put(boom(),t,.22) if n not in('a3','w1') else None)
put(vib(1.1),CT['v2']+.15,.22)
for k in range(4):put(click(),.05+k*.42,.25)
for k in range(3):put(lockc(),CT['f1']+.17+k*.27,.5)
put(nrm(sweep(320,520,.5)*np.hanning(int(.5*SR))),CT['f2']+.2,.05)
for t in(LN['05']['b']-.1,LN['08']['b']+.15,LN['15']['b']+.05):put(thunder(),t,.55)
put(creak(.8),CT['i1']+.2,.10)
for k in range(5):put(thud(.16,120),CT['j1']+k*.13,.35)
put(boom(),CT['m']+.1,.45);put(boom(),CT['o2'],.6)
put(whoosh(.35),CT['p2']-.05,.3);put(crash(),CT['p2']+.28,1.0);put(rocks(),CT['p2']+.45,.5);put(creak(.5),CT['q2']+.3,.08);put(paper(),CT['r1'],.3);put(paper(),CT['s'],.3)
hb=np.concatenate([sweep(75,40,.14)*np.hanning(int(.14*SR)),np.zeros(int(.09*SR)),sweep(65,36,.14)*np.hanning(int(.14*SR))*.7])
t=CT['c']
while t<CT['p1']:
  if not CT['j1']<=t<CT['j2']:put(hb,t,.30)
  t+=.95 if t<CT['g'] else .78 if t<CT['n1'] else .6
out=(t0:=T(TOT+.01)[:N]);rain=filt(rg.standard_normal(N),500,6000);rain/=np.abs(rain).max();rv=np.ones(N)*.060;rv[int(CT['j1']*SR):int(CT['n1']*SR)]=.006;rv[int(CT['r1']*SR):]=.035;rv=sosfilt(butter(1,6,'lp',fs=SR,output='sos'),rv);fx+=rain*rv
# score: low pulse and glass notes, then a warm piano once he opens the box
m=lambda n:440*2**((n-69)/12)
def pad(ns,a,d,g,w=1):
  tt=T(d);en=np.sin(np.pi*np.minimum(1,tt/d))**.5;x=sum(np.sin(2*np.pi*m(n)*tt*(1+.0015*z))+.3*np.sin(4*np.pi*m(n)*tt)+.12*np.sin(6*np.pi*m(n)*tt) for z,n in enumerate(ns))*en;i=int(a*SR);x=x[:max(0,N-i)];mu[i:i+len(x)]+=(x*g)[:,None]
def key_(n,a,g,p=.5,d=2.6):
  t=T(d);f=m(n);x=sum(c*np.sin(2*np.pi*f*h*(1+.0003*h*h)*t)*np.exp(-t*(1.3+.9*h)) for h,c in((1,1),(2,.45),(3,.22),(4,.1)))*np.minimum(1,t*250);i=int(a*SR);x=x[:max(0,N-i)];mu[i:i+len(x),0]+=x*g*(1.2-p);mu[i:i+len(x),1]+=x*g*(.2+p)
def puls(n,a,g):t=T(.22);f=m(n);x=(np.sin(2*np.pi*f*t)+.5*np.sign(np.sin(2*np.pi*f*t)))*np.exp(-t*16);i=int(a*SR);x=filt(x,hi=700)[:max(0,N-i)];mu[i:i+len(x)]+=(x*g)[:,None]
warm=CT['q2']+.1;t=0;k=0;b=60/112;CH=[(38,50,57),(38,50,56),(36,48,55),(37,49,56)]
while t<CT['p2']:
  c=CH[(k//16)%4];quiet=CT['k']<=t<CT['m']
  puls(c[0],t,(.26 if k%4==0 else .15)*(.5 if quiet else 1))
  if k%16==0:pad((c[1],c[2],c[1]+12),t,b*8.6,.045)
  if k%8 in(0,3):key_([74,77,73,76][(k//8)%4]+(0 if k%8==0 else 8),t,.10,rg.random(),1.8)
  t+=b/2;k+=1
def riser(a,z,g):d=z-a;tt=T(d);x=filt(nz(d),400,4000)*(tt/d)**2.5;i=int(a*SR);x=x[:N-i];mu[i:i+len(x)]+=(x*g)[:,None]
riser(CT['o2']-.6,CT['p2']+.25,.10);riser(CT['d'],CT['e1'],.04);riser(CT['g'],CT['h1'],.05)
PR=[((50,57,62),(74,78,81,78)),((47,54,62),(74,78,83,78)),((43,55,59),(74,79,83,79)),((45,57,61),(73,76,81,76))];t=warm;k=0;bb=60/72
while t<TOT-.3:
  c,me=PR[k%4]
  for z,n in enumerate(c):key_(n,t+.012*z,.13,.35)
  pad([n+12 for n in c],t,bb*4.6,.022)
  for z,n in enumerate(me):
    if t+z*bb<TOT-.3:key_(n,t+z*bb,.15,.6)
  t+=bb*4;k+=1
for z,n in enumerate((50,57,62,66,69,74,78,86)):key_(n,CT['w1']+.05+z*.05,.17,.5,3.2)
mu[int((CT['p2']+.20)*SR):int((CT['p2']+.28)*SR)]*=.05
import sys;sys.path.insert(0,'..');from music import score
mu=score(TOT,quiet=[(CT['k'],CT['m'])],stops=[(CT['p2']+.02,CT['p2']+.28)],build=(CT['n1'],CT['p2']),end=CT['q2']+.1,mode='warm',hit=(CT['c'],CT['d'],CT['e1'],CT['g'],CT['h1'],CT['m'],CT['o1']))
vo=np.load('voice.npy')[:N];vo=np.r_[vo,np.zeros(N-len(vo))]
# kid voice from above: a bit of room
ir=np.exp(-T(.35)*14)*nz(.35)*.05
for l in TL['lines']:
  if False:i,j=int(l['a']*SR),min(N,int((l['b']+.35)*SR));seg=vo[i:j].copy();vo[i:j]+=fftconvolve(seg,ir)[:j-i]*.35
env=sosfilt(butter(1,5,'lp',fs=SR,output='sos'),np.abs(vo));dk=1/(1+6*np.clip(env,0,.3)/.1*.35)
mx=vo[:,None]*1.25+fx[:,None]*.75+mu*.55*dk[:,None];mx=np.tanh(mx*1.1);f=int(.8*SR);mx[-f:]*=np.linspace(1,0,f)[:,None];mx=mx/np.abs(mx).max()*.93
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=9','-ar','48000','mix.wav'],input=mx.astype(np.float32).tobytes());np.save('mu.npy',(mu*.55*dk[:,None]).astype(np.float32));print('ok',TOT,[(n,round(a,2)) for n,a in SH][:8])
