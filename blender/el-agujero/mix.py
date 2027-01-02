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
for n in('a2','b1','c','d','h','k','n2','o','p','r','s','t','u','v'):put(whoosh(),CT[n]-.17,.13)
fall=CT['a2']+1.25;put(nrm(sweep(900,170,.9)*np.hanning(int(.9*SR))),fall,.11);put(chew(),CT['b2']-.55,.13)
for n in 'cd':put(nrm(sweep(200,800,.35)*np.hanning(int(.35*SR))),CT[n]+.02,.13);put(ding(1760,.6),CT[n]+.95,.14)
for n in 'egjm':put(paper(),CT[n],.3)
for n in 'fil':k=[z for z,_ in SH].index(n);put(scrib((SH[k+1][1]-CT[n])*.70),CT[n]+.03,.10)
for h in(.55,1.15):put(thud(.6,80),CT['n2']+h,.75)
put(creak(),CT['m']+1.9,.10);put(thud(.5,70),CT['m']+2.3,.30);put(click(),CT['o']+.45,.4);put(boom(),CT['p'],.5);put(boom(),CT['q'],.55);put(thud(.35,140),CT['s']+.40,.45);put(boom(),CT['u'],.6);put(creak(.8),CT['t']+.5,.11)
hb=np.concatenate([sweep(75,40,.14)*np.hanning(int(.14*SR)),np.zeros(int(.09*SR)),sweep(65,36,.14)*np.hanning(int(.14*SR))*.7])
t=CT['n1']
while t<CT['u']:
  if not CT['n2']<=t<CT['o']:put(hb,t,.38)
  t+=.95 if t<CT['r'] else .72
put(pop(),CT['v'],.3);e=LN['21']['b'];put(nrm(sweep(900,170,.7)*np.hanning(int(.7*SR))),e+.12,.13)
# score: music box over soft pad, curious -> dark -> comic button
m=lambda n:440*2**((n-69)/12)
def box_(f,d=1.5):t=T(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*3.2)+.35*np.sin(2*np.pi*f*3.0*t)*np.exp(-t*8)+.15*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*16))*np.minimum(1,t*300)
def piz(f,d=.5):t=T(d);return (np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)+.2*np.sin(6*np.pi*f*t))*np.exp(-t*9)*np.minimum(1,t*200)
b=60/104;dark=CT['n1'];end=CT['v'];CH=[(57,60,64),(53,57,60),(50,53,57),(52,56,59)];ME=[76,None,72,69,None,71,72,None, 77,None,72,69,None,67,69,None, 74,None,69,65,None,67,69,None, 76,None,71,68,None,71,76,None]
t=0;k=0
while t<TOT:
  c=CH[(k//8)%4];g=1 if t<dark else .5
  n=ME[k%32]
  if n and (t<dark or t>=end or k%4==0):x=box_(m(n if t<dark or t>=end else n-12));p=.35+.3*rg.random();i=int(t*SR);x=x[:N-i];mu[i:i+len(x),0]+=x*.16*g*(1-p)*1.4;mu[i:i+len(x),1]+=x*.16*g*p*1.4
  if t<dark or t>=end:
    if k%2==0:
      x=piz(m(c[0]-12 if k%4==0 else c[(k//2)%3]));i=int(t*SR);x=x[:N-i];mu[i:i+len(x)]+=(x*.24)[:,None]
  if k%8==0 and t<end:
    d=b*4.4;tt=T(d);en=np.sin(np.pi*np.minimum(1,tt/d))**.5;cc=c if t<dark else (45,51,57);x=sum(np.sin(2*np.pi*m(q-(0 if t<dark else 12))*tt*(1+.002*z))+.3*np.sin(4*np.pi*m(q-(0 if t<dark else 12))*tt) for z,q in enumerate(cc))*en;i=int(t*SR);x=x[:N-i];mu[i:i+len(x)]+=(x*(.05 if t<dark else .11))[:,None]
  t+=b/2;k+=1
def riser(a,z,g):
  d=z-a;tt=T(d);x=filt(nz(d),400,4000)*(tt/d)**2.5;i=int(a*SR);mu[i:i+len(x)]+=(x*g)[:,None]
riser(CT['t'],CT['u'],.10);riser(CT['o'],CT['p'],.06)
mu[int((CT['u']-.12)*SR):int(CT['u']*SR)]*=.05
import sys;sys.path.insert(0,'..');from music import score
mu=score(TOT,quiet=[(CT['m'],CT['n1'])],stops=[(CT['u']-.30,CT['u'])],build=(CT['r'],CT['u']-.3),end=CT['v']-.05,mode='wink',hit=(CT['n1'],CT['q'],CT['u']))
vo=np.load('voice.npy')[:N];vo=np.r_[vo,np.zeros(N-len(vo))]
# kid voice from above: a bit of room
ir=np.exp(-T(.35)*14)*nz(.35)*.05
for l in TL['lines']:
  if False:i,j=int(l['a']*SR),min(N,int((l['b']+.35)*SR));seg=vo[i:j].copy();vo[i:j]+=fftconvolve(seg,ir)[:j-i]*.35
env=sosfilt(butter(1,5,'lp',fs=SR,output='sos'),np.abs(vo));dk=1/(1+6*np.clip(env,0,.3)/.1*.35)
mx=vo[:,None]*1.25+fx[:,None]*.75+mu*.55*dk[:,None];mx=np.tanh(mx*1.1);f=int(.25*SR);mx[-f:]*=np.linspace(1,0,f)[:,None];mx=mx/np.abs(mx).max()*.93
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=9','-ar','48000','mix.wav'],input=mx.astype(np.float32).tobytes());np.save('mu.npy',(mu*.55*dk[:,None]).astype(np.float32));print('ok',TOT,[(n,round(a,2)) for n,a in SH][:8])
