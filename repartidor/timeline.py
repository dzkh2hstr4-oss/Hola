import json,re,wave,numpy as np
L=json.load(open('lineas.json'));A=json.load(open('tools/asr.json'));FPS=24
o={'01':.15,'02':3.1,'03':7.85,'04':10.4,'05':12.38,'06':14.56,'07':21.15,'08':24.0,'09':26.4,'10':30.2,'11':33.5,'12':37.2}
DUR=39.8;w={};sub=[];SR=44100;mixv=np.zeros(int(DUR*SR)+SR*3)
def rd(k):
    f=wave.open(f'voz/{k}.wav');a=np.frombuffer(f.readframes(-1) if f.getnframes()<1e8 else f.readframes(10**7),np.int16)/32768.;a=a.reshape(-1,f.getnchannels()).mean(1);return np.interp(np.arange(0,len(a)/f.getframerate(),1/SR),np.arange(len(a))/f.getframerate(),a)
for k,t in L.items():
    W=re.sub(r'\[.*?\]','',t).split();a=[list(x) for x in A[k][1]]
    a=a[:len(W)];assert len(a)==len(W),(k,len(a),len(W),W,a)
    w[k]=[round(o[k]+x[1],3) for x in a]
    for i,(x,y) in enumerate(zip(W,a)):
        e=o[k]+(a[i+1][1] if i+1<len(a) else y[2]+.18);sub.append([w[k][i],min(e,w[k][i]+.9),x])
    v=rd(k)
    i=int(o[k]*SR);mixv[i:i+len(v)]+=v
n=int(DUR*FPS);h=SR//FPS;e=np.array([np.sqrt((mixv[i*h:(i+1)*h]**2).mean()) for i in range(n)]);e=np.clip((e/np.percentile(e[e>.01],85)-.12)/.9,0,1);e=(np.r_[e[0],e[:-1]]*.25+e*.75)
np.save('out/voz.npy',mixv[:int(DUR*SR)].astype(np.float32))
shots=[(0,1.42,'sentado'),(1.42,2.0,'movil'),(2.0,2.85,'sofa_cu'),(2.85,4.1,'timbre'),(4.1,5.75,'abre'),(5.75,7.05,'sosvos'),(7.05,7.75,'reac'),(7.75,10.4,'susurro'),(10.4,12.35,'ehh'),(12.35,14.5,'confiesa'),(14.5,16.45,'corre'),(16.45,18.2,'corre2'),(18.2,19.8,'nolecreas'),(19.8,21.05,'gorra'),(21.05,24.0,'ascensor'),(24.0,26.4,'miran'),(26.4,28.75,'agarra'),(28.75,30.1,'mordisco'),(30.1,33.3,'apagon'),(33.3,34.9,'ahora_w'),(34.9,37.1,'ahora_c'),(37.1,38.4,'respira'),(38.4,DUR,'timbre')]
EXT=[(2.85,.42),(10.4,.25),(12.35,.35),(14.5,.4),(24.0,.15),(26.4,.2),(37.1,.35)]   # aire tras cada punto
json.dump(dict(ext=EXT,dur=DUR,o=o,w=w,sub=sub,env=[round(float(x),3) for x in e],shots=shots,bell0=3.05,bell=39.1,reac=7.08,on=33.35),open('timeline.json','w'),ensure_ascii=False)
print(n,'fotogramas')
