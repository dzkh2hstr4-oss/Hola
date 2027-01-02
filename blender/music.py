# low suspense score: drone, muted string ostinato, felt piano, ticking, tremolo swells, big soft reverb
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;rg=np.random.default_rng(11);hz=lambda n:440*2**((n-69)/12);T=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo=None,hi=None):
  if lo:x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x)
  if hi:x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x)
  return x
def saw(f,t,k=14):return sum(np.sin(2*np.pi*f*h*t+h)/h for h in range(1,k) if f*h<9000)
def spic(n,v=1):d=.34;t=T(d);f=hz(n);x=sum(saw(f*(1+c),t) for c in(-.003,0,.0035));return bp(x,90,900+900*v)*np.exp(-t*11)*np.minimum(1,t*140)*.33*v
def felt(n,d=3.2):t=T(d);f=hz(n);return (sum(c*np.sin(2*np.pi*f*h*(1+.0004*h*h)*t)*np.exp(-t*(1.1+1.0*h)) for h,c in((1,1),(2,.30),(3,.12),(4,.05)))+.03*bp(rg.standard_normal(len(t)),hi=900)*np.exp(-t*40))*np.minimum(1,t*120)
def cel(n,d=2.4):t=T(d);f=hz(n);return (np.sin(2*np.pi*f*t)*np.exp(-t*2.6)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*9))*np.minimum(1,t*400)
def strs(ns,d,trem=0,br=900):
  t=T(d);x=0
  for n in ns:
    for c in(-.004,-.001,.003):x=x+saw(hz(n)*(1+c)*(1+.0015*np.sin(2*np.pi*5.2*t+n)),t,10) if 0 else x+saw(hz(n)*(1+c),t,10)
  x=bp(x,80,br)/(3*len(ns));e=np.sin(np.pi*np.clip(t/d,0,1))**.7
  if trem:e=e*(.55+.45*np.sin(2*np.pi*trem*t)**2)
  return x*e
def score(TOT,quiet=(),stops=(),build=None,end=None,mode='dark',hit=()):
  N=int(TOT*SR);dry=np.zeros((N,2));wet=np.zeros((N,2))
  def put(x,t,g,p=.5,w=.5):
    i=int(max(0,t)*SR);x=x[:max(0,N-i)];s=np.stack([x*np.sqrt(1-p),x*np.sqrt(p)],1)*1.41*g;dry[i:i+len(x)]+=s*(1-w*.5);wet[i:i+len(x)]+=s*w
  end=end or TOT;q=60/92/2;bars=[(38,62,65,69),(34,62,65,70),(31,62,67,70),(33,61,64,69)];k=0;t=0
  while t<end:
    bar=k//8;c=bars[(bar//2)%4];st=k%8;I=min(1,.35+.65*t/end);soft=.35 if any(a<=t<b for a,b in quiet) else 1;L=min(8*q+1.2,end-t+.4)
    if st==0 and bar%2==0:
      d=min(16*q+1.5,end-t+.5);tt=T(d);f=hz(c[0]);put((np.sin(2*np.pi*f*tt)+.5*np.sin(4*np.pi*f*tt+.6*np.sin(.9*tt))+.25*np.sin(2*np.pi*f*3.003*tt))*np.sin(np.pi*tt/d)**.5,t,.17,.5,.25);put(strs(c[1:],d,0,700),t,.16+.10*I,.5,.8)
    o=[0,0,7,0,8,7,0,3][st]+c[0]+12 if bar%2==0 else [0,0,7,0,12,7,8,7][st]+c[0]+12
    if t>1.0:put(spic(o,.5+.5*I)*(1.25 if st in(0,4) else .8),t+rg.uniform(-.004,.004),.34*soft*(.5+.5*I),.35+.3*(k%2),.45)
    if st%2==0:tt=T(.035);put(bp(rg.standard_normal(len(tt)),2500 if st%4==0 else 3600)*np.exp(-tt*190),t,.07*soft,.62,.5)
    if bar%2==0 and st in(0,3,5) or bar%4==3 and st==2:
      n={0:c[3]+5 if bar%4==0 else c[2]+12,3:c[2]+12,5:c[1]+12,2:c[3]+12}[st];put(felt(n),t+.01,.22*soft,.42,.9)
      if bar%4==2:put(cel(n+12),t+.02,.05*soft,.7,1)
    t+=q;k+=1
  if build:
    a,b=build;d=b-a;tt=T(d);put(strs((62,63,69,70),d*1.98,11,2400)[:len(tt)]*(tt/d)**1.6,a,.55,.5,.6);f=hz(38)*2**(tt/d*.5);put(np.sin(2*np.pi*np.cumsum(f)/SR)*(tt/d)**2,a,.2,.5,.3)
  for h in hit:put(felt(26,4)+.6*felt(33,4),h,.5,.5,.8)
  if mode=='warm':
    PR=[((50,57,62),(69,74,78,76)),((47,54,62),(74,73,74,78)),((43,55,59),(71,74,79,78)),((45,57,61),(76,73,69,73))];bb=60/66;t=end;k=0
    while t<TOT-.4:
      c,me=PR[k%4]
      for z,n in enumerate(c):put(felt(n,4),t+.02*z,.22,.35,.8)
      put(strs([n+12 for n in c],min(bb*5,TOT-t),0,1100),t,.30,.5,.9)
      for z,n in enumerate(me):
        if t+z*bb<TOT-.3:put(felt(n,3.5),t+z*bb+.01,.26,.6,.9)
      t+=bb*4;k+=1
  elif mode=='wink':
    for z,(n,s) in enumerate(((74,0),(77,.33),(81,.66),(80,1.15),(81,1.48))):put(cel(n),end+.1+s,.16,.55,.9);put(spic(n-24),end+.1+s,.4,.45,.5)
    for z,s in enumerate((2.2,2.55)):put(spic((45,38)[z]),end+s,.6,.5,.6)
  n=int(2.6*SR);tt=np.arange(n)/SR;ir=np.stack([bp(rg.standard_normal(n),180,4200)*np.exp(-tt*2.5) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
  rv=np.stack([fftconvolve(wet[:,j],ir[:,j])[:N] for j in(0,1)],1);x=dry+rv*.55
  lo=sosfilt(butter(1,130,'lp',fs=SR,output='sos'),x,axis=0);x=.5*lo+1.35*(x-lo) # keep it audible on a phone speaker
  for a,b in stops:
    i,j=int(a*SR),int(b*SR);r=int(.05*SR);x[i:i+r]*=np.linspace(1,0,r)[:,None];x[i+r:j]*=0
  return x/np.sqrt((x**2).mean())*.10
