# Música y efectos sintetizados + voz
import sys,json,numpy as np,soundfile as sf,os
sys.path.insert(0,os.environ['LIB']+'/core/audio')
from sfx import *
from scipy.signal import fftconvolve
TL=json.load(open('timeline.json'));D=TL['dur'];N=int(D*SR);w=TL['w'];o=TL['o'];rng=np.random.default_rng(4);mus=np.zeros((N,2));fx=np.zeros((N,2));T=np.arange(N)/SR
def put(b,s,at,g=1.,pan=0.):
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
groove(0,4.05,104,.9);drone(7.75,10.35,55,.028);groove(10.4,12.3,104,1);groove(12.4,14.35,104,.8,False)
groove(14.5,19.95,168,1.05,base=60);groove(26.4,28.7,140,1,base=59);groove(33.9,38.0,92,.75,False)
drone(24.0,26.3,49,.035)
for k,n in enumerate([72,76,79,76,74,77,81,77]):put(mus,bell(m(n),.7),w['07'][4]-.05+k*.2,.05,(-1)**k*.3)   # musiquita de ascensor
for a in(5.84,):put(mus,boom(44,1.9),a,.5);[put(mus,np.sin(2*np.pi*m(n)*t_(1.1))*np.exp(-t_(1.1)*3),a,.05,p) for n,p in((57,-.5),(60,0),(63,.5),(66,.2))]
# --- ambiente
fx+=np.stack([lp(noise(D),300),lp(noise(D),300)],1)[:N]*.012*(1-((T>31.69)&(T<33.33)))[:,None]
t=t_(.75);gr0=norm(lp(np.sign(np.sin(2*np.pi*np.cumsum(70+26*np.sin(2*np.pi*3.1*t)+9*rng.standard_normal(len(t)).cumsum()/900)/SR)),300)*np.sin(np.pi*t/.75)**1.1);put(fx,gr0,.46,.30)   # tripas
put(fx,pop(),1.14,.14);put(fx,whoosh(.22),1.30,.12);put(fx,click(1.5),1.76,.35);put(fx,pop(),1.77,.16)
tt=t_(.13);put(fx,np.sin(2*np.pi*1320*tt)*np.hanning(len(tt)),2.55,.10);put(fx,np.sin(2*np.pi*1760*tt)*np.hanning(len(tt)),2.66,.10)
timbre(TL['bell0']);timbre(TL['bell'])
a=w['02'][3];put(fx,clack(.8),a-.12,.28);put(fx,creak(),a,.16)
for c in(1.98,5.72,7.02,7.72,10.36,14.46,18.3,21.0,26.36):put(fx,whoosh(.3),c-.13,.16,(-1)**int(c)*.3)
put(fx,boom(60,.5),7.1,.4);put(fx,pop(),7.1,.2)
put(fx,norm(bp(noise(.5),400,2200)*np.sin(np.pi*t_(.5)/.5)**2),7.15,.06)
tt=t_(.3);put(fx,np.sin(2*np.pi*(380*tt+500*tt**2))*np.sin(np.pi*tt/.3),w['04'][2]-.02,.09)
put(fx,clack(.5),w['05'][3]-.12,.25);put(fx,thump(),w['05'][3]-.05,.22)
for v in range(8):put(mus,pz(m(64-v)),13.55+v*.085,.07)
i=0;t=14.52
while t<18.4:put(fx,step(),t,.07+.18*(t-14.5)/3.9,(-1)**i*.2);t+=1/5.4;i+=1
put(fx,boom(64,.5),18.36,.4);put(fx,pop(),w['06'][16],.25);put(fx,bell(1568,.8),w['06'][17],.08)
put(fx,bell(1046,1.6),w['07'][1]-.1,.22);n=norm(bp(noise(1.0),120,900)*np.sin(np.pi*t_(1.)/1.)**.6);put(fx,n,w['07'][2]-.05,.09);put(fx,thump(),w['07'][2]+.95,.3)
put(mus,boom(40,2.),w['07'][7]-.05,.5)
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
v=soxr.resample(np.load('out/voz.npy').astype(float),44100,SR);v=np.pad(v,(0,N))[:N];v=hp(v,80);ks=sorted(o)
for i,q in enumerate(ks):   # nivela frase a frase
    a,b=int((o[q]-.03)*SR),int(((o[ks[i+1]]-.03) if i<11 else D)*SR);z=v[a:b];m_=np.abs(z).max();z=compress(z/m_*.9);v[a:b]=z*(.16/np.sqrt(np.mean(z[np.abs(z)>.03]**2)))
V=np.stack([v,v],1)*.72;V=rev(V,.9,.07)
e=np.convolve(np.abs(v),np.ones(int(.12*SR))/int(.12*SR),'same');e=np.clip(e/.05,0,1);k=int(.1*SR);e=np.convolve(e,np.ones(k)/k,'same');bg=rev(mus,1.2,.18)*(1-.45*e)[:,None]+rev(fx,1.,.16)*(1-.35*e)[:,None]
x=V+bg*.95;x[-int(.06*SR):]*=np.linspace(1,0,int(.06*SR))[:,None]
x=np.stack([limit(x[:,c]/max(1,np.abs(x).max()/1.2)) for c in(0,1)],1);sf.write('out/mix.wav',x,SR,subtype='PCM_24')
print('voz/fondo dB',{q:round(20*np.log10(np.sqrt(np.mean(V[int(w[q][0]*SR):int((w[q][-1]+.3)*SR)]**2))/np.sqrt(np.mean(bg[int(w[q][0]*SR):int((w[q][-1]+.3)*SR)]**2))),1) for q in w})
