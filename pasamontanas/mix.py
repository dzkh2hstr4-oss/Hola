# EL PASAMONTAÑAS · música y efectos sintetizados + voz
import sys,json,numpy as np,soundfile as sf,os
sys.path.insert(0,os.environ['LIB']+'/core/audio')
from sfx import *
from scipy.signal import fftconvolve
TL=json.load(open('timeline.json'));FR=24;EX=[(c,round(e*FR)/FR) for c,e in TL.get('ext',[])];mp=lambda a:a+sum(e for c,e in EX if c<=a+1e-6);D0=TL['dur'];D=D0+sum(e for _,e in EX);N=int(D*SR);w=TL['w'];o=TL['o'];rng=np.random.default_rng(4);mus=np.zeros((N,2));fx=np.zeros((N,2));T=np.arange(N)/SR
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
# --- música propia de suspense: zumbido grave, tictac, latido, cuerdas pellizcadas sigilosas y campanita. SINMUS=1 la quita
BED=.021;bed=np.zeros((N,2));BPM=96.
def bedput(x,at,g,pan=0):put0(bed,x,at,g,pan)
def mar(f,d=.9):t=t_(d);return norm((np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-t*9)+.2*np.sin(8*np.pi*f*t)*np.exp(-t*25))*np.exp(-t*5)*np.minimum(1,t/.003))
def piz(f,d=.45):t=t_(d);return norm(sum(np.sin(2*np.pi*f*h*t)/h**1.3*np.exp(-t*(7+4*h)) for h in range(1,7))*np.minimum(1,t/.002))
def camp(f,d=2.2):t=t_(d);return norm((np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*4)+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*9))*np.exp(-t*2.2)*np.minimum(1,t/.003))
bt=60/BPM;bar=4*bt;nb=int(D/bar)+2;CU0=o['11']-.15;CU1=o['12']-.1
def voz_(a0):return CU0-.05<a0<CU1
RO=[38,38,34,33];TR=[(62,65,69),(62,65,68),(62,65,70),(61,64,69)]   # Re m · Re dis · Si b · La
tk_=norm(bp(noise(.03),2200,5200)*np.exp(-t_(.03)*170));tk2=norm(bp(noise(.03),1400,3200)*np.exp(-t_(.03)*150))
lat=norm(np.sin(2*np.pi*(46*t_(.3)+30*(1-np.exp(-t_(.3)*30))/30))*np.exp(-t_(.3)*12))
for b_ in range(nb):
    A0=b_*bar;r=RO[b_%4];q_=TR[b_%4]
    if not voz_(A0) and not voz_(A0+bar*.9):   # cuerdas tremoladas muy suaves + grave
        d=bar+.5;t=t_(d);en=np.minimum(1,t/.5)*np.clip((d-t)/.5,0,1);tr=.7+.3*np.sin(2*np.pi*7*t)
        for z,n_ in enumerate(q_):bedput(norm(lp(sum(2*((m(n_)*q*t+p)%1)-1 for q,p in((1,0),(1.005,.4))),1300)*en*tr),A0,.055,(z-1)*.6)
        bedput(norm((np.sin(2*np.pi*m(r)*t)+.5*np.sin(4*np.pi*m(r)*t)+.25*np.sin(6*np.pi*m(r)*t))*en),A0,.20)
    for q in range(8):
        if not voz_(A0+q*bt/2):bedput(tk_ if q%2==0 else tk2,A0+q*bt/2,.10,.3*(-1)**q)
    for q,g in((0,1),(.45,.6),(2,1),(2.45,.6)):
        if not voz_(A0+q*bt):bedput(lat,A0+q*bt,.34*g)
    for q,n_ in zip((0,1,1.5,2.5,3,3.5),(r+24,q_[0],q_[1],q_[2],q_[1],q_[0]-1)):   # pasitos de puntillas
        if not voz_(A0+q*bt):bedput(piz(m(n_)),A0+q*bt,.30,.25*(-1)**int(q*2));bedput(piz(m(n_)),A0+(q+.75)*bt,.07,-.5)
    if b_%2==1:
        for q,n_ in((2,q_[2]+12),(3,q_[1]+11)):
            if not voz_(A0+q*bt):bedput(camp(m(n_)),A0+q*bt,.13,.35)
# cumpleaños feliz (melodía de dominio público) debajo del canto
HB=[(0,.75,67),(.75,.25,67),(1,1,69),(2,1,67),(3,1,72),(4,2,71),(6,.75,67),(6.75,.25,67),(7,1,69),(8,1,67),(9,1,74),(10,2,72)];ub=(CU1-CU0)/12.2
for q,d_,n_ in HB:bedput(mar(m(n_+2),1.1),CU0+q*ub,.50);bedput(mar(m(n_-10),1.1),CU0+q*ub,.22,.4)
for q,r_ in((1,50),(4,57),(7,57),(10,50)):
    for z in(0,1,2):bedput(pz(m(r_+(0,7,7)[z]),.3),CU0+(q+z)*ub,.35 if z==0 else .2,-.3)
for k in range(int((o['13']-w['12'][4])/(bt/2))):   # conga del trencito
    bedput(norm(np.sin(2*np.pi*(170 if k%4==3 else 110)*t_(.16))*np.exp(-t_(.16)*22)),w['12'][4]+k*bt/2,.5 if k%4==3 else .25,.2)
bed=np.stack([lp(bed[:,c],7000) for c in(0,1)],1)
sil=np.clip((T-w['07'][0])/.1,0,1)*np.clip((w['07'][1]+.1-T)/.2,0,1);bed*=(1-.9*sil)[:,None]   # «Silencio.»
if os.environ.get('CAMA'):sf.write('out/cama.wav',norm(bed.reshape(-1)).reshape(-1,2)*.8,SR)
bed*=(0 if os.environ.get('SINMUS') else BED/np.sqrt(np.mean(bed**2)))
# --- ambiente y efectos
S_={n:(a,b) for a,b,n in TL['shots']};st=lambda n:S_[n][0]
def en(ns):
    e=np.zeros(N)
    for n in ns:e[int(S_[n][0]*SR):int(S_[n][1]*SR)]=1
    k=int(.03*SR);return np.convolve(e,np.ones(k)/k,'same')
CAL=en(['calle_frio','mascara','camina_banco','policia','torta_grito','polis_miran','torta_va','canta_c','aplauden','trencito','trencito2','vuelve','moneda2','otra_vez'])
wind=norm(bp(noise(D+.1),250,900))[:N]*(1+.5*np.sin(2*np.pi*.35*T));fx+=(wind*CAL*.030)[:,None]
fur=norm(lp(noise(D+.1),140))[:N]*en(['furgo','bolsa','rica']);fx+=(fur*.10)[:,None]
def pasos(a,b,r=3.0,g=.14):
    t=a
    while t<b:put(fx,step(),t,g,.15*(-1)**int(t*r));put(fx,norm(hp(noise(.08),2500)*np.exp(-t_(.08)*35)),t,g*.3);t+=1/r
pasos(*S_['camina_banco']);pasos(*S_['torta_va'],3.2,.12);pasos(*S_['vuelve'],3.2)
def dientes(a,d):
    for k in range(int(d*15)):put(fx,click(1.8),a+k/15,.05)
dientes(.05,.8);dientes(st('otra_vez'),.8)
put(fx,norm(bp(noise(.3),600,3000)*np.sin(np.pi*t_(.3)/.3)),w['01'][5]-.15,.10);put(fx,pop(),w['01'][5]+.2,.22)
put(fx,creak(),st('camina_banco')+1.0,.13)
def golpe(at,g=.26):
    put(mus,boom(46,1.3),at,g);[put(mus,np.sin(2*np.pi*m(n)*t_(.9))*np.exp(-t_(.9)*4),at,.045,p) for n,p in((50,-.5),(53,0),(56,.5))]
golpe(w['01'][10]);
for i in range(4):put(fx,norm(bp(noise(.12),500,2500)*np.sin(np.pi*t_(.12)/.12)),w['02'][7]-.12+i*.07,.09,-.5+i*.33)
golpe(w['02'][7],.2)
def festejo(a,d,g):
    for k in range(int(d*60)):put(fx,norm(bp(noise(.03),900,5000)*np.exp(-t_(.03)*120)),a+rng.random()*d,g*rng.uniform(.4,1),rng.uniform(-.7,.7))
def papel(a,g=.12):put(fx,norm(hp(noise(.25),1800)*np.exp(-t_(.25)*9)*(.5+.5*np.sin(2*np.pi*23*t_(.25)))),a,g)
papel(w['02'][10],.15);papel(w['02'][10]+.3,.1);festejo(w['02'][10]+.5,1.4,.05)
put(fx,bell(2093,.9),st('moneda')+.1,.10);put(fx,bell(2637,.7),st('moneda')+.2,.06);put(fx,pop(),w['03'][10],.12)
papel(st('plano_mesa')+.05,.2);put(fx,thump(),st('plano_mesa')+.5,.3)
tt=t_(.35);put(fx,np.sin(2*np.pi*(500*tt-380*tt**2))*np.sin(np.pi*tt/.35),w['04'][-1]-.05,.10)
for k in range(3):put(fx,thump(1.,55),st('pulga')+k*.42,.42)
for k in range(6):put(fx,click(.9),st('ocurre')+k*.36,.22)
for k in range(3):papel(w['06'][13]+.1+k*.18,.10)
t=t_(.12)
for k in range(5):put(fx,np.sin(2*np.pi*4300*t)*np.hanning(len(t))*(np.sin(2*np.pi*30*t)>0),w['07'][0]+.25+k*.16,.03)
[put(mus,bell(m(n),1.8),w['07'][4]+i*.07,.06,i*.2-.3) for i,n in enumerate((74,78,81,86))]
a,b=S_['policia'];ts=T-a;ph=2*np.pi*np.cumsum(np.where((ts*1.9)%1<.5,760,580))/SR;sir=lp(np.tanh(2*np.sin(ph)),2400)
put0(fx,sir[int(a*SR):int((b+.0)*SR)]*np.linspace(.5,1,int((b)*SR)-int(a*SR)),a,.045)
for d_ in(0,.25):t=t_(.5);put(fx,norm(bp(noise(.5),1400,3200)*np.exp(-t*5)+.6*np.sin(2*np.pi*(1500-500*t)*t)*np.exp(-t*6)),a+d_,.08,d_*3-.4)
for k in range(5):t=t_(.28);put(fx,norm(np.sin(2*np.pi*(420-240*t)*t)*np.sin(np.pi*t/.28)*(1+.5*np.sin(2*np.pi*28*t))),w['08'][10]+.1+k*.42,.07)
put(fx,pop(),st('cumple')+.05,.14)
t=t_(.4);put(fx,norm(np.sin(2*np.pi*2400*t)*np.sin(np.pi*t/.4)),st('torta_grito')-.25,.05)   # acople del megáfono
put(fx,thump(),w['09'][-1]+.4,.12)
for k in range(5):put(fx,norm(bp(noise(.08),2000,7000)*np.exp(-t_(.08)*40)),w['10'][-1]-.1+k*.07,.10,k*.2-.4)
festejo(st('aplauden')-.1,S_['trencito2'][1]-st('aplauden'),.075)
for a in(st('canta_l'),st('trencito')):t=t_(.5);put(fx,norm(np.tanh(2*np.sin(2*np.pi*(430+60*np.minimum(1,t*8))*t))*np.clip((.5-t)/.1,0,1)*np.minimum(1,t/.03)),a,.045,.4)   # espantasuegras
a=w['13'][14];put(fx,pop(),a-.05,.3);put(fx,boom(60,.6),a,.35);golpe(a,.14)
for k in range(5):put(fx,norm(bp(noise(.08),500,1800)*np.exp(-t_(.08)*35)),st('rica')+k*.17,.10)
put(fx,bell(1568,1.),w['13'][-1],.09);put(fx,bell(2093,.9),st('moneda2')+.1,.10)
golpe(w['14'][11],.13);put(fx,pop(),w['14'][13],.2)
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
        y=r[c:d];g.append((.16*(1.12 if q in('02','09') and d==sg[-1][1] else 1))/np.sqrt((y[y>y.max()*.15]**2).mean()))
    tot=.16/np.sqrt(np.mean(z[np.abs(z)>.03]**2));g=np.clip(g,tot*.6,tot*4);mid=[(sg[i][1]+sg[i+1][0])/2 for i in range(len(sg)-1)]
    xs=[0];ys=[g[0]]
    for i,c in enumerate(mid):xs+=[c-2,c+2];ys+=[g[i],g[i+1]]
    xs.append(n);ys.append(g[-1]);return z*np.interp(np.arange(len(z))/h,xs,ys)
for i,q in enumerate(ks):   # nivela frase a frase
    a,b=int((o[q]-.03)*SR),int(((o[ks[i+1]]-.03) if i<len(ks)-1 else D0)*SR);z=v[a:b];m_=np.abs(z).max();z=compress(z/m_*.9);v[a:b]=nivela(z,q)
v0=v;v=np.zeros(N)
for i,q in enumerate(ks):
    a=int((o[q]-.03)*SR);b=int(((o[ks[i+1]]-.03) if i<len(ks)-1 else D0)*SR);p=int((mp(o[q])-.03)*SR);z=v0[a:b][:N-p];v[p:p+len(z)]+=z
V=np.stack([v,v],1)*.72;V=rev(V,.9,.07)
e=np.convolve(np.abs(v),np.ones(int(.12*SR))/int(.12*SR),'same');e=np.clip(e/.05,0,1);k=int(.1*SR);e=np.convolve(e,np.ones(k)/k,'same');bg=(rev(mus,1.2,.18)*.8+rev(fx,1.,.16)*.72)*(1-.5*e)[:,None]+rev(bed,1.3,.2)*(1-.12*e)[:,None]
x=V+bg*.95;x[-int(.06*SR):]*=np.linspace(1,0,int(.06*SR))[:,None]
x=np.stack([limit(x[:,c]/max(1,np.abs(x).max()/1.2)) for c in(0,1)],1);sf.write('out/mix_sinmusica.wav' if os.environ.get('SINMUS') else 'out/mix.wav',x,SR,subtype='PCM_24')
w={q:[mp(x) for x in w[q]] for q in w}
print('voz/fondo dB',{q:round(20*np.log10(np.sqrt(np.mean(V[int(w[q][0]*SR):int((w[q][-1]+.3)*SR)]**2))/np.sqrt(np.mean(bg[int(w[q][0]*SR):int((w[q][-1]+.3)*SR)]**2))),1) for q in w})
