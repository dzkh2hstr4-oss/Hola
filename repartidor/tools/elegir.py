# copia las tomas elegidas, ajusta pausas y guarda los tiempos de cada palabra
import sys,json,numpy as np,soundfile as sf
S=sys.argv[1];J=json.load(open(S+'/j_all.json'));PICK={'01':1,'02':0,'03':3,'04':3,'05':3,'06':3,'07':1,'08':3,'09':1,'10':0,'11':4,'12':4};MAX={'05':.28,'07':.36};out={}
for k,n in PICK.items():
    q=J[f'{k}_{n}'];a,sr=sf.read(f'{S}/{k}_{n}.wav');a=a if a.ndim==1 else a.mean(1);w=[list(x) for x in q['w']]
    for g,d in q['g']:
        e=g+d
        for i,x in enumerate(w):
            if x[1]<e-.03 and x[2]>e+.06 and x[1]>=g-.25 and i>0:x[1]=round(e-.02,2);w[i-1][2]=min(w[i-1][2],g+.05)
    if k in MAX:
        g,d=q['g'][0];c=d-MAX[k]
        if c>0:
            i=int((g+.08)*sr);j=i+int(c*sr);a=np.r_[a[:i],a[j:]];w=[[t,round(s-c,2) if s>g+.05 else s,round(e-c,2) if e>g+.1 else e] for t,s,e in w]
    sf.write(f'voz/{k}.wav',a,sr,subtype='PCM_16');out[k]=[len(a)/sr,w];print(k,round(len(a)/sr,2),' '.join(f'{t}@{s}' for t,s,e in w))
json.dump(out,open('tools/asr.json','w'),ensure_ascii=False)
