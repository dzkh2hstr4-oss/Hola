import json,numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=44100;TL=json.load(open('tl.json'));TOT=TL['total'];N=int((TOT+.1)*SR);S={l['id']:l['s'] for l in TL['lines']}
CT={n:a for n,a,b in json.load(open('cuts.json'))};EN={n:b for n,a,b in json.load(open('cuts.json'))}
rg=np.random.default_rng(3)
def load(f,ch=1): 
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac",str(ch),"-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).copy();return a.reshape(-1,2) if ch==2 else a
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None,o=2):
    if lo:x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x)
    return x
nz=lambda d:rg.standard_normal(int(d*SR))
def sweep(f0,f1,d,c=1): t=T(d)/d;f=f0*(f1/f0)**(t**c);return np.sin(2*np.pi*np.cumsum(f)/SR)
def nrm(x,p=.9): return x/max(1e-9,np.abs(x).max())*p
def whoosh(d=.45,lo=300,hi=3500):
    x=nz(d);t=np.linspace(0,1,len(x));e=np.sin(np.pi*t**.7)**2;a=filt(x,lo,900);b=filt(x,900,hi);return nrm((a*(1-t)+b*t*.8)*e)
def pop(f=500): d=.09;return nrm(sweep(f,f*2.4,d)*np.exp(-T(d)*38))
def tick(): d=.03;return nrm(filt(nz(d),2500)*np.exp(-T(d)*260))
def ding(f=1568,d=.9): t=T(d);return nrm(sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in ((1,1,5),(2.01,.5,8),(3.02,.25,12)))*np.minimum(1,t*400))
def notif(): a=ding(1318,.9);b=ding(1760,1.0);o=np.zeros(int(1.2*SR));o[:len(a)]+=a;k=int(.12*SR);o[k:k+len(b)]+=b;return nrm(o)
def buzz(d=.5): t=T(d);return nrm(np.sign(np.sin(2*np.pi*155*t))*.5*(np.sin(2*np.pi*9*t)>-.4)+filt(nz(d),hi=400)*.5)
def step(): d=.13;return nrm(filt(nz(d),hi=500)*np.exp(-T(d)*45)+sweep(130,60,d)*np.exp(-T(d)*35)*.7)
def thud(d=.5,f=95): return nrm(sweep(f,32,d)*np.exp(-T(d)*8)+filt(nz(d),hi=700)*np.exp(-T(d)*22)*.7)
def shot(): d=.28;return nrm(np.tanh(3*(nz(d)*np.exp(-T(d)*42)+filt(nz(d),hi=900)*np.exp(-T(d)*16)+sweep(210,45,d)*np.exp(-T(d)*20)*1.6)))
def boom(d=1.6): return nrm(np.tanh(2*(filt(nz(d),hi=420)*np.exp(-T(d)*3.2)*2+sweep(90,26,d)*np.exp(-T(d)*3)*1.6+nz(d)*np.exp(-T(d)*26)*.7)))
def creak(d=.8): t=T(d);f=260+130*np.sin(t*5)+40*np.sin(t*23);x=np.sin(2*np.pi*np.cumsum(f)/SR);p=(np.sin(2*np.pi*np.cumsum(28+22*t/d)/SR)>.3);return nrm(filt(np.sign(x)*p*(.5+.5*rg.random(len(t))),300,3000)*np.sin(np.pi*t/d)**.5)
def growl(d=1.3,f=58): t=T(d);v=f*(1+.1*np.sin(t*9)+.05*rg.standard_normal(len(t)).cumsum()/200);x=np.cumsum(v)/SR;y=np.sign(np.sin(2*np.pi*x))+.6*np.sign(np.sin(2*np.pi*x*1.49));y*=1+.6*np.sin(2*np.pi*27*t);return nrm(filt(np.tanh(y+filt(nz(d),hi=900)*.8),45,1100)*np.sin(np.pi*np.minimum(t/d,1)**.6)**.6)
def gulp(): a=sweep(420,95,.2)*np.hanning(int(.2*SR));b=sweep(150,330,.11)*np.hanning(int(.11*SR))*.6;return nrm(np.concatenate([a,np.zeros(1800),b]))
def chomp(): d=.22;return nrm(filt(nz(d),900,6000)*np.exp(-T(d)*50)+sweep(170,50,d)*np.exp(-T(d)*20)*1.3)
def burp(): d=.5;t=T(d);return nrm(filt(np.sign(np.sin(2*np.pi*np.cumsum(95-35*t/d+12*np.sin(t*70))/SR)),70,800)*np.hanning(len(t)))
def boing(d=.5): t=T(d);return nrm(np.sin(2*np.pi*np.cumsum(190+260*t+70*np.sin(2*np.pi*13*t)*np.exp(-t*3))/SR)*np.exp(-t*5))
def siren(d): t=T(d);f=np.where((t*1.9)%1<.5,660,880).astype(float);f=filt(f,hi=14)if 0 else f;return filt(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.5+np.sin(2*np.pi*np.cumsum(f)/SR),300,1500)
def crickets(d): t=T(d);return filt(np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*31*t)>0)*((t*1.3)%1<.45),3000)
def clatter(n=26,d=1.4):
    o=np.zeros(int((d+.2)*SR))
    for k in range(n):
        p=rg.random()**1.3*d;f=rg.uniform(500,1700);x=np.sin(2*np.pi*f*T(.06))*np.exp(-T(.06)*70)*rg.uniform(.3,1)*(1-p/d*.6);i=int(p*SR);o[i:i+len(x)]+=x
    return nrm(o)
def sweepup(d=1.0): return nrm(whoosh(d,200,5000)*np.linspace(0,1,int(d*SR))**2)
hb=nrm(np.concatenate([sweep(75,40,.14)*np.hanning(int(.14*SR)),np.zeros(int(.09*SR)),sweep(65,36,.14)*np.hanning(int(.14*SR))*.7]))
fx=np.zeros((N,2));
def put(x,t,g=.5,pan=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];fx[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.4;fx[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.4
# movement whooshes on energetic cuts
for nme,g in dict(s2=.1,s4=.1,s7=.12,s11=.2,s15=.12,s17=.1,s19=.16,s21=.1,s25=.2,s31=.08,s33=.1,s37=.14,s38=.22,s40=.16,s45=.1,s51=.1,s54=.2,s57=.14,s60=.1,s62=.18,s64=.14,s67=.24,s75=.14,s81=.16,s83=.12).items(): put(whoosh(.4),CT[nme]-.16,g,rg.uniform(-.5,.5))
for k in range(4): put(tick(),.1+k*.42,.16)
put(ding(880,.3),.02,.1)
put(tick(),CT['s5']+.02,.2);put(whoosh(.3,800,6000),CT['s6'],.16);put(pop(300),CT['s7']+.38,.4);put(pop(360),CT['s7']+.44,.3);put(ding(2093,.5),CT['s8']+.2,.14)
put(sweepup(1.3),CT['s10']-1.3,.18);put(pop(620),CT['s10']+.06,.55);put(ding(1046,1.1),CT['s10']+.08,.3);put(thud(.6),CT['s10']+.1,.4)
put(pop(900),CT['s12']+.3,.4);put(buzz(.45),CT['s14']+.4,.22);put(notif(),CT['s14']+.42,.5)
put(whoosh(.35,400,2500),CT['s16']+.25,.28);put(pop(260),CT['s16']+.62,.35);put(whoosh(.55,250,5000),CT['s18']-.1,.42)
t=CT['s18']+.15
while t<EN['s19']: put(step(),t,.22,rg.uniform(-.3,.3));put(filt(nz(.08),1500)*np.exp(-T(.08)*50)*.3,t+.05,.2);t+=.44
put(boing(.35),CT['s20']+.12,.16);t=CT['s21']+.1
while t<EN['s21']: put(step(),t,.2);t+=.48
snore=lambda:nrm(filt(nz(.8),120,520)*np.hanning(int(.8*SR))*(1+.8*np.sin(2*np.pi*24*T(.8))))
put(snore(),CT['s22']+.0,.16);put(snore(),CT['s23']+.9,.1);put(whoosh(.5,150,1500),CT['s24']+.05,.3);put(boing(.4),CT['s24']+.2,.2);put(boing(.5),CT['s25']+.0,.3);put(step(),CT['s25']+.42,.4)
put(pop(700),CT['s30']+.05,.2);put(pop(800),CT['s32']+.05,.2);put(crickets(1.0),CT['s37']+.35,.05)
put(whoosh(.3),CT['s38']-.02,.3);put(whoosh(.25),CT['s39']+.1,.16,-.5);put(whoosh(.25),CT['s40']+.15,.16,.5)
for k in range(3): put(ding(1200+k*130,.14),CT['s41']+.12+k*.16,.12)
t=CT['s41']+.75
while t<CT['s42']: put(np.sin(2*np.pi*425*T(.35))*np.hanning(int(.35*SR))**.2,t,.1);t+=.7
put(creak(.7),CT['s43']+.15,.16);put(thud(.25,160),CT['s43']+.97,.35);put(thud(.2,200),CT['s44'],.15)
t=CT['s45']
while t<CT['s53']-.1: put(hb,t,.42 if t<CT['s52'] else .6);t+=.82 if t<CT['s49'] else .62
put(creak(.9),CT['s50']+.1,.14);put(growl(1.1,44),CT['s52']+.35,.24);put(sweepup(1.1),CT['s53']-1.1,.3)
put(growl(2.3,62),CT['s53'],.34);put(boom(1.2),CT['s53'],.4);put(growl(1.2,50),CT['s56']+.2,.2)
for k in range(5): put(tick(),CT['s56']+.1+k*.2,.16)
put(growl(1.3,70),CT['s58']+.1,.26);put(whoosh(.5),CT['s59']-.05,.35);put(chomp(),CT['s59']+.64,.85);put(gulp(),CT['s60']+.12,.75);put(burp(),CT['s60']+.62,.4);put(pop(420),CT['s60']+.68,.4)
put(creak(.25),CT['s62'],.2);put(thud(.3,180),CT['s62']+.12,.5);put(growl(1.2,55),CT['s64']+.3,.25);put(growl(1.3,75),CT['s65'],.4);put(whoosh(.9,200,2500),CT['s65'],.4);put(thud(.6),CT['s65']+1.35,.6);put(chomp(),CT['s66']+.68,.85);put(gulp(),CT['s66']+.98,.6)
t=CT['s67']
while t<EN['s67']: put(step(),t,.34,.3);t+=.185
put(growl(1.2,66),CT['s67']+.1,.3);put(whoosh(.7,200,4000),CT['s68']+.1,.45);put(whoosh(1.2,150,1800),CT['s69'],.4);put(nrm(sweep(1500,300,.65)*np.hanning(int(.65*SR))**.3),CT['s70'],.13)
put(thud(.5,140),CT['s70']+.6,.8);put(clatter(14,.5),CT['s70']+.62,.3)
put(siren(CT['s76']-CT['s69'])*np.minimum(1,T(CT['s76']-CT['s69'])/3)[:int((CT['s76']-CT['s69'])*SR)],CT['s69'],.045,-.3);d=EN['s80b']-CT['s76'];put(siren(d)*np.linspace(1,.2,int(d*SR)),CT['s76'],.018,-.4)
put(thud(.4,170),CT['s71'],.85);put(creak(.2),CT['s71']+.05,.1)
k=np.ceil(CT['s72']*11)
while k/11<CT['s74']+.15: put(shot(),k/11,.42 if k/11<S['h2'] else .3,rg.uniform(-.2,.2));k+=1
for q in range(5): put(growl(.3,90),CT['s73']+q*.24,.2)
put(boom(1.9),CT['s74']+.2,.95);put(clatter(60,2.2),CT['s74']+.6,.3);put(nrm(filt(nz(.5),2000)*np.exp(-T(.5)*9)),CT['s74']+.2,.25)
for a in (.15,.6,1.05): put(step(),CT['s76']+a,.25)
put(whoosh(.2),CT['s77']+.1,.12,-.5);put(whoosh(.2),CT['s77']+.85,.12,.5);put(pop(900),CT['s78']+.75,.5)
for q in range(5): put(step(),CT['s80b']+q*.23,.28,-.2-q*.1)
put(clatter(6,.5),CT['s80b']+.1,.12);put(pop(300),CT['s81']+.15,.3);put(clatter(6,.3),CT['s81']+.12,.16);put(tick(),CT['s82']+.55,.5);put(ding(1318,.6),CT['s82']+.6,.28);put(crickets(2.0),CT['s83'],.035)
# ---------------- voices
vo=np.zeros((N,2));env=np.zeros(N)
def ir(d,w): x=nz(d)*np.exp(-T(d)*(6.9/d));x=filt(x,200,5000);x[0]=0;return x/np.sqrt((x**2).sum())*w
room=ir(.35,.10);clos=ir(.18,.2);big=ir(1.1,.28)
G=dict(N=1.0,P=.95,C=.95,E=.92,M=1.1,K=1.0)
for l in TL['lines']:
    x=np.load(f"v/{l['id']}.npy").astype(float);x=filt(x,75);sp=l['sp']
    if sp=='M':
        y=resample_poly(x,112,100)[:int(len(x)*1.12)];z=resample_poly(x,135,100);m=max(len(y),len(z));q=np.zeros(m);q[:len(y)]+=y;q[:len(z)]+=.55*z;x=np.tanh(q/np.abs(q).max()*2.4)
    x=x/np.sqrt(np.mean(x[np.abs(x)>.02*np.abs(x).max()]**2))*.13
    a=np.abs(x);e=np.maximum(filt(a,hi=12,o=1),1e-4);x=x*np.minimum(1.5,(.085/e)**.35)   # gentle leveller
    x=x+.25*filt(x,3000,9000)*.8
    r=big if sp=='M' else clos if l['id'][0] in 'ef' and sp!='N' else room if sp!='N' else None
    w=np.concatenate([x,np.zeros(len(r)-1)]) if r is not None else x
    if r is not None: w=w+fftconvolve(x,r)[:len(w)]
    pan=dict(N=0,P=-.1,C=.12,E=.08,M=0,K=-.08)[sp];i=int(l['s']*SR);w=w[:N-i]*G[sp];vo[i:i+len(w),0]+=w*(1-pan);vo[i:i+len(w),1]+=w*(1+pan);env[i:i+len(x)]=1
mu=load('music.wav',2)[:N];mu=np.pad(mu,((0,N-len(mu)),(0,0)));mu=mu/np.sqrt(np.mean(mu**2))
L=filt(mu[:,0],40)*.9;R_=filt(mu[:,1],40)*.9;mu=np.stack([L,R_],1)
d=np.convolve(env,np.hanning(int(.22*SR))/np.hanning(int(.22*SR)).sum(),'same')
mu=mu*(.045*(1-.42*d))[:,None]      # low bed, ducked under speech
fx*=.34;fx*=(1-.25*d)[:,None]
m=vo+mu+fx;f=int(.5*SR);m[-f:]*=np.linspace(1,0,f)[:,None]
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2)))
k=env>0;print('voz',db(vo[k]),'musica bajo voz',db(mu[k]),'fx bajo voz',db(fx[k]))
m=np.tanh(m*1.1)
import wave
def w(n,x):
    q=wave.open(n,'wb');q.setnchannels(2);q.setsampwidth(2);q.setframerate(SR);q.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());q.close()
w('mix_raw.wav',m)
subprocess.run("ffmpeg -v error -y -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=9 -ar 48000 mix.wav",shell=True)
