import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; DUR = 110.466667; N = int(SR*DUR)
rng = np.random.default_rng(3)
OUT = "/tmp/claude-0/s/062106279584/scratchpad/tren/sfx"
import os; os.makedirs(OUT, exist_ok=True)
def t_(d): return np.arange(int(SR*d))/SR
def bp(x, lo, hi, o=4): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=4): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=4): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def env(n, a, r, shape=3.0):
    e = np.ones(n); na = max(1,int(a*SR)); nr = max(1,int(r*SR))
    e[:na] = np.linspace(0,1,na); e[-nr:] *= np.linspace(1,0,nr)**shape; return e
def pink(n):
    w = rng.standard_normal(n); f = np.fft.rfft(w); k = np.arange(len(f)); k[0]=1
    return np.fft.irfft(f/np.sqrt(k), n)
ir_n = int(SR*2.2); IR = rng.standard_normal(ir_n)*np.exp(-np.arange(ir_n)/SR*3.2); IR = lp(IR, 6000); IR /= np.abs(IR).sum()**0.5*30
def verb(x, wet=0.35): return x*(1-wet) + fftconvolve(x, IR)[:len(x)]*wet*8
def norm(x, peak): m = np.abs(x).max(); return x/m*peak if m>0 else x
def place(track, x, at):
    i = int(at*SR); j = min(N, i+len(x)); track[i:j] += x[:j-i]
# ---------- BED: drone + rain + wind ----------
t = np.arange(N)/SR
sw = 0.55 + 0.45*np.sin(2*np.pi*t/23.0 - 1.2)               # slow swell
drone = np.zeros(N)
for f, a in ((55,1.0),(55.4,0.8),(82.4,0.45),(58.27,0.22),(110,0.25),(164.8,0.08)):
    ph = rng.uniform(0,2*np.pi); drone += a*np.sin(2*np.pi*f*t + ph + 0.3*np.sin(2*np.pi*0.07*t))
drone = lp(drone + 0.15*np.sign(drone)*np.abs(drone)**0.5, 400) * sw
shimmer = (np.sin(2*np.pi*880*t)+0.7*np.sin(2*np.pi*932.3*t))*(0.5+0.5*np.sin(2*np.pi*0.25*t))
tension = np.zeros(N)
for a,b in ((51.4,58.3),(59.6,72.9),(75.5,79.3),(86.9,100.7)):
    i,j = int(a*SR), int(b*SR); tension[i:j] = env(j-i, 2.0, 2.0, 1.5)
shimmer = verb(shimmer*tension, 0.6)
rain = hp(pink(N), 900); rain = lp(rain, 9000)
drops = np.zeros(N); idx = rng.integers(0, N-200, 9000)
for i in idx: drops[i:i+60] += rng.uniform(0.2,1)*np.exp(-np.arange(60)/8)*rng.choice([-1,1])
rain = rain + bp(drops, 1500, 7000)*0.6
wind = bp(pink(N), 150, 700, 2) * (0.5+0.5*np.sin(2*np.pi*t/17.0))**2
fade = np.ones(N); fade[:int(2.5*SR)] = np.linspace(0,1,int(2.5*SR)); fade[-int(2.5*SR):] = np.linspace(1,0,int(2.5*SR))
bed = (norm(drone,1)*0.55 + norm(shimmer,1)*0.10 + norm(rain,1)*0.22 + norm(wind,1)*0.20) * fade
# ---------- SFX ----------
fx = np.zeros(N)
def boom(d=3.0):
    tt=t_(d); f=45*np.exp(-tt*0.6)+28; x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*1.4)
    x += lp(rng.standard_normal(len(tt)),250)*np.exp(-tt*6)*0.6; return verb(norm(x,1),0.3)
def whoosh(d=1.1):
    n=int(d*SR); x=pink(n); out=np.zeros(n)
    for k in range(0,n,480):
        fc=300+2500*np.sin(np.pi*k/n)**2; seg=x[k:k+480]; out[k:k+480]=seg
    out=bp(out,250,3000)*np.sin(np.pi*np.arange(n)/n)**2; return norm(out,1)
def beep():
    x=np.zeros(int(SR*0.9))
    for k in (0,0.22):
        tt=t_(0.12); b=np.sign(np.sin(2*np.pi*1046*tt))*env(len(tt),0.003,0.03,1); b=lp(b,4000)
        place_local(x,b,k)
    return verb(norm(x,1),0.25)
def place_local(x,y,at): i=int(at*SR); x[i:i+len(y)]+=y[:len(x)-i]
def whistle(d=2.4):
    tt=t_(d); bend=1+0.025*np.minimum(tt/0.25,1)-0.03*np.maximum(tt-d+0.5,0)
    x=sum(a*np.sin(2*np.pi*f*np.cumsum(bend)/SR) for f,a in ((440,1),(554,0.8),(659,0.7),(880,0.25)))
    x+=bp(rng.standard_normal(len(tt)),800,3000)*0.35
    x*=env(len(tt),0.12,0.6,1.2); x=lp(x,3500); return verb(norm(x,1),0.55)
def clunk():
    tt=t_(0.5); x=np.sin(2*np.pi*120*tt)*np.exp(-tt*25)+bp(rng.standard_normal(len(tt)),800,4000)*np.exp(-tt*60)*0.8
    return verb(norm(x,1),0.3)
def light_on():
    tt=t_(1.2); click=bp(rng.standard_normal(len(tt)),1500,6000)*np.exp(-tt*80)
    hum=(np.sin(2*np.pi*100*tt)+0.4*np.sin(2*np.pi*200*tt))*env(len(tt),0.02,0.6,1)*0.25
    return verb(norm(click+hum,1),0.35)
def screech(d=2.2):
    tt=t_(d); f=2400+300*np.sin(2*np.pi*7*tt)+200*rng.standard_normal(len(tt)).cumsum()/SR
    x=np.sin(2*np.pi*np.cumsum(f)/SR)*0.6+np.sin(2*np.pi*np.cumsum(f*1.5)/SR)*0.3
    x+=bp(rng.standard_normal(len(tt)),2000,7000)*0.5; x*=env(len(tt),0.15,0.6,1.5); x=lp(x,7000)
    rumble=lp(rng.standard_normal(len(tt)),120)*3*env(len(tt),0.1,0.8,1)
    return verb(norm(x,1)*0.7+norm(rumble,1)*0.6,0.4)
def train_rumble(d=4.0):
    tt=t_(d); x=lp(pink(len(tt)),180)*(1+0.5*np.sin(2*np.pi*3.2*tt))*env(len(tt),2.5,1.0,1)
    return norm(x,1)
def car_door():
    tt=t_(0.9); latch=bp(rng.standard_normal(len(tt)),1000,5000)*np.exp(-tt*70)
    swing=bp(rng.standard_normal(len(tt)),200,900)*env(len(tt),0.05,0.5,2)*0.4
    return verb(norm(latch+swing,1),0.3)
def creak(d=2.0):
    tt=t_(d); f=180+60*np.sin(2*np.pi*0.6*tt)+25*np.sin(2*np.pi*11*tt)
    pulses=(np.sin(2*np.pi*np.cumsum(f)/SR)>0.92).astype(float)
    x=bp(pulses,300,3000)*env(len(tt),0.1,0.5,1.5); return verb(norm(x,1),0.45)
def vibrate():
    x=np.zeros(int(SR*2.2))
    for k in (0,0.9):
        tt=t_(0.55); b=np.sign(np.sin(2*np.pi*150*tt))*env(len(tt),0.01,0.05,1); b=lp(b,1200)
        place_local(x,b,k)
    return norm(x,1)
def heartbeat(a,b,bpm0=58,bpm1=72):
    tr=np.zeros(N); tm=a
    while tm<b:
        frac=(tm-a)/(b-a); bpm=bpm0+(bpm1-bpm0)*frac
        for off,amp in ((0,1),(0.28,0.7)):
            tt=t_(0.25); x=np.sin(2*np.pi*48*tt)*np.exp(-tt*22)*amp
            place(tr,lp(x,150),tm+off)
        tm+=60/bpm
    i,j=int(a*SR),int(b*SR); tr[i:j]*=env(j-i,1.5,1.5,1); return tr
def riser(d=2.0):
    tt=t_(d); f=200+1800*(tt/d)**2; x=np.sin(2*np.pi*np.cumsum(f)/SR)*0.4+hp(pink(len(tt)),1500)*(tt/d)**2
    x*= (tt/d)**2; return norm(x,1)
def ticks(a,b):
    tr=np.zeros(N); tm=a
    while tm<b:
        tt=t_(0.05); x=bp(rng.standard_normal(len(tt)),2000,6000)*np.exp(-tt*150); place(tr,x,tm); tm+=0.5
    return tr
# placements (time, sound, gain)
for at in (9.83,14.80,23.50,28.43,41.07,64.07,86.93,89.43,93.33): place(fx, whoosh(), at-0.55); 
fx *= 0.22
for at in (21.13,31.90,81.47): place(fx, beep()*0.30, at+0.05)
place(fx, whistle()*0.42, 33.05)
for at in (35.37,37.37): place(fx, clunk()*0.45, at)
place(fx, train_rumble()*0.35, 39.0)
place(fx, screech()*0.30, 42.6)
place(fx, car_door()*0.40, 45.77)
for at in (51.43,57.70,77.47,97.40): place(fx, boom()*0.60, at)
for at in (59.60,62.18,62.82): place(fx, light_on()*0.35, at)
place(fx, vibrate()*0.40, 68.53)
place(fx, creak()*0.30, 72.93)
place(fx, riser()*0.25, 75.45)
fx += heartbeat(59.6,72.9)*0.55 + heartbeat(86.9,100.7,60,78)*0.55
fx += ticks(100.77,105.9)*0.12
place(fx, boom(4.0)*0.35, 106.2)
sf.write(f"{OUT}/bed.wav", np.stack([bed, np.roll(bed, 240)],1).astype(np.float32), SR)
sf.write(f"{OUT}/fx.wav", np.stack([fx, fx],1).astype(np.float32), SR)
print("SFXDONE")
