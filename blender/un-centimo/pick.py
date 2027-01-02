import numpy as np,subprocess,json,difflib,re,unicodedata
from lines import L
from faster_whisper import WhisperModel
SR=44100;m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
def load(f,sr=SR,tempo=1):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-af",f"atempo={tempo}",'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
n=lambda s:re.sub(r'[^a-z ]','',unicodedata.normalize('NFD',s.lower().replace('8','ocho')).encode('ascii','ignore').decode()).split()
def trim(x):
  e=np.convolve(np.abs(x),np.ones(441)/441,'same');i=np.where(e>.012*max(1,e.max()/.3))[0];return x[max(0,i[0]-900):i[-1]+2600]
out=[];TL=[];t=.0
for i,s,c,_,p in L:
  B=None
  for k in(0,1):
    x=trim(load(f"v/{i}_{k}.wav",tempo=1.06 if s=="N" else 1.0));x/=np.sqrt((x**2)[np.abs(x)>.01].mean())/.13
    y=np.interp(np.arange(0,len(x),SR/16000),np.arange(len(x)),x).astype(np.float32);y=np.r_[np.zeros(4000,np.float32),y,np.zeros(4000,np.float32)]
    seg=list(m.transcribe(y,language='es',word_timestamps=True,beam_size=1)[0]);w=[(a.start-.25,a.end-.25,a.word.strip()) for g in seg for a in g.words];sc=difflib.SequenceMatcher(None,n(c),n(' '.join(a[2] for a in w))).ratio();d=len(x)/SR
    f0=0
    score=sc-.02*abs(d-len(c)/15.5)
    if B is None or score>B[0]:B=(score,sc,x,w,d,k)
  _,sc,x,w,d,k=B;x=np.tanh(x*1.1)
  # map caption words on recognised word times
  cw=c.split();N=len(cw);A=[z for z in w];T=[]
  if len(A)==N:T=[(a,b) for a,b,_ in A]
  else:
    l=np.cumsum([0]+[len(q)+2 for q in cw]);T=[(d*l[j]/l[-1],d*l[j+1]/l[-1]) for j in range(N)]
  TL.append(dict(id=i,s=s,a=round(t,3),b=round(t+d,3),text=c,words=[[round(t+max(0,a),2),round(t+b,2),q] for (a,b),q in zip(T,cw)]));out+=[x,np.zeros(int(p*SR),np.float32)];print(i,s,k,round(sc,2),round(t,2),round(d,2),' '.join(a[2] for a in w));t+=len(x)/SR+int(p*SR)/SR
json.dump(dict(total=t,lines=TL),open('tl.json','w'),ensure_ascii=False);np.save('voice.npy',np.concatenate(out));print('TOTAL',t)
