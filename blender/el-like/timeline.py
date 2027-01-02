"""Trim voices, place on a timeline, compute envelopes (24 fps) and word captions."""
import json,numpy as np,subprocess,re,difflib
from lines import L
W=json.load(open('words.json'));SR=44100;FPS=24
EXTRA={"h1":.75,"c1":.0}
def load(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
T=.25;out=[];voices={}
norm=lambda w:re.sub(r'[^\wáéíóúñü]','',w.lower())
for i,s,c,tt,p in L:
    a=load(f'v/{i}.wav');n=SR//100
    e=np.sqrt(np.convolve(a**2,np.ones(n)/n,'same'));th=max(e.max()*.03,1e-3);nz=np.where(e>th)[0]
    a0=max(0,nz[0]-int(.03*SR));a1=min(len(a),nz[-1]+int(.08*SR));b=a[a0:a1].copy()
    f=int(.008*SR);b[:f]*=np.linspace(0,1,f);b[-f:]*=np.linspace(1,0,f)
    np.save(f'v/{i}.npy',b);d=len(b)/SR;off=a0/SR
    # caption words: our text, timed by whisper alignment
    cw=c.split();ww=[x for x in W[i]['w'] if norm(x[0])]
    ts=[None]*len(cw);A=[norm(x) for x in cw];B=[norm(x[0]) for x in ww]
    for m in difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks():
        for k in range(m.size): ts[m.a+k]=(ww[m.b+k][1]-off,ww[m.b+k][2]-off)
    k=0
    while k<len(cw):
        if ts[k] is None:
            j=k
            while j<len(cw) and ts[j] is None:j+=1
            t0=ts[k-1][1] if k else 0;t1=ts[j][0] if j<len(cw) else d
            for q in range(k,j): ts[q]=(t0+(t1-t0)*(q-k)/(j-k),t0+(t1-t0)*(q-k+1)/(j-k))
            k=j
        else:k+=1
    words=[dict(w=w,s=round(T+max(0,x[0]),3),e=round(T+min(d,x[1]),3)) for w,x in zip(cw,ts)]
    for x,y in zip(words,words[1:]): x['e']=y['s'] if y['s']-x['e']<.35 else x['e']+.1
    out.append(dict(id=i,sp=s,s=round(T,3),e=round(T+d,3),words=words));T+=d+p+EXTRA.get(i,0)
tot=T;N=int(tot*FPS)+1
env={k:[0]*N for k in "NPCEMK"}
for l in out:
    b=np.load(f"v/{l['id']}.npy");pk=np.percentile(np.abs(b),99)
    for f in range(N):
        t=f/FPS-l['s']
        if 0<=t<len(b)/SR: env[l['sp']][f]=round(float(min(1,np.sqrt(np.mean(b[int(t*SR):int((t+1/FPS)*SR)+1]**2))/pk*2.2)),3)
json.dump(dict(total=tot,frames=N,lines=out,env=env),open('tl.json','w'),ensure_ascii=False)
print(tot,N);print(' '.join(f"{l['id']}:{l['s']:.2f}" for l in out))
