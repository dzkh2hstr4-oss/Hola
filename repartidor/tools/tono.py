import sys,json,urllib.request,concurrent.futures as c,numpy as np,soundfile as sf,os
V='3fd30eb913954065b646080b329e9a08'
def tts(a):
    f,t,temp=a
    if os.path.exists(f):return
    for _ in range(3):
        try:
            r=urllib.request.Request('https://api.fish.audio/v1/tts',json.dumps({'text':t,'reference_id':V,'format':'wav','temperature':temp,'top_p':.8}).encode(),{'Content-Type':'application/json','Authorization':'Bearer dummy','model':'s2.1-pro-free'});d=urllib.request.urlopen(r,timeout=50).read();open(f,'wb').write(d);return
        except Exception as e:x=e
    print(f,x)
def f0(a,sr):
    h=int(.01*sr);w=int(.045*sr);o=[];pk=np.sqrt((a**2).mean())
    for i in range(0,len(a)-w,h):
        s=a[i:i+w]*np.hanning(w)
        if np.sqrt((s**2).mean())<pk*.12:o.append(0);continue
        r=np.correlate(s,s,'full')[w-1:];lo,hi=int(sr/320),int(sr/65);k=lo+np.argmax(r[lo:hi]);o.append(sr/k if r[k]>.45*r[0] else 0)
    return np.array(o)
def fin(f):   # semitonos del cierre respecto a la mediana de la frase y pendiente
    a,sr=sf.read(f);a=a if a.ndim==1 else a.mean(1);p=f0(a,sr);v=np.where(p>0)[0];md=np.median(p[v]);e=p[v[-22:]];st=12*np.log2(e/md);return round(float(np.median(st[-8:])),1),round(float(np.median(st[-8:])-np.median(st[:8])),1)
if __name__=='__main__':
    O=sys.argv[1];J=[]
    for i in range(6):
        J+=[(f'{O}/01_{i}.wav','Son las tres de la mañana y pedís una pizza.',.7),(f'{O}/01_{i+6}.wav','[calm] Son las tres de la mañana y pedís una pizza. ...',.7),(f'{O}/01_{i+12}.wav','[serious] Son las tres de la mañana. Y pedís una pizza.',.75)]
    with c.ThreadPoolExecutor(6) as p:list(p.map(tts,J))
    import glob
    for f in sorted(glob.glob(O+'/*.wav')):print(f.split('/')[-1],round(sf.info(f).duration,2),fin(f))
    print('actuales');[print(k,fin(f'voz/{k:02d}.wav')) for k in range(1,13)]
