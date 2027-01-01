import sys,json,numpy as np,soundfile as sf,soxr,os
sys.path.insert(0,os.environ['LIB']+'/core/audio')
from sfx import *
N=10*SR;rng=np.random.default_rng(5);mus=np.zeros((N,2));fx=np.zeros((N,2));vo=np.zeros((N,2));T=np.arange(N)/SR
def put(b,s,at,g=1.,pan=0.):
    i=int(at*SR);s=s[:N-i];b[i:i+len(s),0]+=s*g*np.cos((pan+1)*np.pi/4);b[i:i+len(s),1]+=s*g*np.sin((pan+1)*np.pi/4)
def rev(s,d=2.2,mixv=.3):
    from scipy.signal import fftconvolve
    L=int(d*SR);ir=rng.standard_normal((L,2))*np.exp(-np.arange(L)/SR*(5/d))[:,None];ir=np.stack([lp(ir[:,0],3800),lp(ir[:,1],3800)],1);ir/=np.sqrt((ir**2).sum(0))
    w=np.stack([fftconvolve(s[:,c],ir[:,c])[:len(s)] for c in(0,1)],1);return s+w*mixv
def boom(f=46,d=2.,v=1.):
    t=t_(d);return norm(np.sin(2*np.pi*(f*t+38*(1-np.exp(-t*16))/16))*np.exp(-t*2.4)+.5*lp(noise(d),240)*np.exp(-t*9)+.25*hp(noise(d),1800)*np.exp(-t*30))*v
def clang(f,d=1.6):
    t=t_(d);return norm(sum(a*np.sin(2*np.pi*f*r*t+r)*np.exp(-t*k) for r,a,k in((1,1,3),(2.76,.6,5),(5.4,.35,8),(8.9,.2,12)))+.2*bp(noise(d),800,4000)*np.exp(-t*40))
# voz
V=[('1b',.05,1.6),('2a',3.05,1.),('3a',4.93,1.),('4b',8.18,1.2)];spans=[]
for k,at,g in V:
    a,sr=sf.read(f'voz/{k}.wav');a=a if a.ndim==1 else a.mean(1);a=soxr.resample(a,sr,SR);a=hp(a,75);a=compress(a/np.abs(a).max()*.9);r=np.sqrt(np.mean(a[np.abs(a)>.02]**2));a=a*(.15/r)*g
    if k=='1b':a=a[:int(1.93*SR)];a[-900:]*=np.linspace(1,0,900)
    put(vo,a,at);spans.append((at,at+len(a)/SR))
m=vo.mean(1);h=SR//24;en=np.array([np.sqrt(np.mean(m[i*h:(i+1)*h]**2)) for i in range(240)]);pk=en[:48].max();json.dump([round(float(min(1,v/pk*1.25)),3) for v in en],open('env.json','w'))
v2=rev(vo,1.5,.16)
# grito: sirena + subgrave, corte seco a silencio
t=t_(1.99);s=np.sin(2*np.pi*np.cumsum(620+190*np.sign(np.sin(2*np.pi*2.4*t)))/SR);s=bp(np.tanh(s*2),400,3000)*.10;put(fx,s,0,.38,-.2);put(fx,boom(50,1.9),0,.48)
ri=np.sin(2*np.pi*np.cumsum(70*2**(t/1.99*1.6))/SR);put(mus,np.tanh(ri*2.4)*.07*(t/2)**1.2,0)
put(fx,bp(noise(1.99),90,700)*.035,0)
for c in(.62,1.22):put(fx,boom(62,.7),c,.33)
# 2.0–2.24 silencio; latidos al abrir los ojos
for c in(2.3,2.56,3.02):put(fx,norm(lp(boom(52,.5),160)),c,.5)
put(fx,norm(bp(noise(.9),500,2600)*np.sin(np.pi*t_(.9)/.9)**2),2.42,.055)            # inhala
# dron (re menor) desde 3.25
d=T-3.25;on=np.clip(d/.9,0,1)*(1-np.clip((T-7.72)/.14,0,1));dr=np.zeros((N,2))
for f,a in((73.42,.9),(110,.6),(146.83,.42),(174.61,.34),(220,.16)):
    for c,dt in((0,-.35),(1,.35)):
        q=2*np.pi*(f+dt)*T;dr[:,c]+=a*(np.sin(q)+.35*np.sin(2*q+1)+.18*np.sin(3*q))*(1+.25*np.sin(2*np.pi*.21*T+f))
mus+=dr*on[:,None]*.040
for k,b in enumerate(np.arange(3.3,7.7,.5)):   # pulso electrónico
    tt=t_(.3);put(mus,norm(lp(np.sign(np.sin(2*np.pi*(73.42 if k%4<3 else 69.3)*tt)),520+60*k)*np.exp(-tt*13)),b,.085+.008*k,(-1)**k*.25)
fx+=np.stack([lp(noise(10),420),lp(noise(10),420)],1)*(.014*np.clip(d/.5,0,1)*(1-np.clip((T-9.87)/.01,0,1)*1))[:,None]
ms=np.zeros((N,2));put(ms,clang(208),3.42,.13,-.6);put(ms,clang(151),4.45,.09,.7);put(ms,creak(),5.5,.05,-.5);fx+=rev(ms,3,.9)
put(fx,norm(bp(noise(.95),350,1700)*np.sin(np.pi*t_(.95)/.95)**2),5.12,.05);put(fx,norm(bp(noise(.9),350,1500)*np.sin(np.pi*t_(.9)/.9)**2),7.05,.045)
for i in range(6):put(fx,click(1.5),6.05+i*.035,.05,.2)
for c in(6.31,6.56,6.81):tt=t_(.11);put(fx,np.sin(2*np.pi*988*tt)*np.hanning(len(tt)),c,.10)
put(fx,whoosh(.4),6.72,.10)
# silencio 7.72–7.92 y golpe de la Tierra
put(fx,boom(41,2.)*np.exp(-t_(2.)*1.6),7.90,.95)
tt=t_(1.95);br=sum(np.tanh(1.8*np.sin(2*np.pi*f*tt+f))*a for f,a in((36.7,.7),(73.4,1),(110.6,.6),(116.5,.45),(146.8,.4),(220.5,.2)));put(mus,lp(br,900)*np.exp(-tt*.45)*(.5+.5*tt/1.95),7.92,.075)
put(fx,boom(58,.9),9.08,.5);put(fx,crash(),8.0,.07,.3)
for c in(9.22,9.52):tt=t_(.14);put(fx,bp(np.sign(np.sin(2*np.pi*740*tt)),400,3000)*np.hanning(len(tt)),c,.06)
duck=np.ones(N)
for a,b in spans[1:]:duck=np.minimum(duck,1-.58*np.clip((T-a+.12)/.12,0,1)*np.clip((b+.25-T)/.25,0,1))
o=v2+(mus+fx)*duck[:,None];o[int(1.995*SR):int(2.25*SR)]*=.02;e=int(9.87*SR);o[e:]*=np.exp(-np.arange(N-e)/SR*55)[:,None]
o=np.stack([limit(o[:,c]/max(1,np.abs(o).max())) for c in(0,1)],1);sf.write('out/mix.wav',o,SR,subtype='PCM_24')
print('voz/fondo dB',[round(20*np.log10(np.sqrt(np.mean(v2[int(a*SR):int(b*SR)]**2))/np.sqrt(np.mean(((mus+fx)*duck[:,None])[int(a*SR):int(b*SR)]**2))),1) for a,b in spans])
