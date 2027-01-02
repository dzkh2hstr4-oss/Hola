from faster_whisper import WhisperModel
import soundfile as sf,json,sys,os
from lines import L
m=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8",cpu_threads=4)
W=json.load(open("words.json")) if os.path.exists("words.json") else {}
import subprocess,numpy as np
def load(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
tot=0
for i,s,c,t,p in L:
    if len(sys.argv)>1 and i not in sys.argv: continue
    seg,_=m.transcribe(load(f"v/{i}.wav"),language="es",word_timestamps=True)
    w=[(x.word.strip(),round(x.start,2),round(x.end,2)) for g in seg for x in g.words]
    d,sr=sf.read(f"v/{i}.wav");W[i]=dict(w=w,d=len(d)/sr);tot+=len(d)/sr+p
    print(i,s,round(len(d)/sr,2),' '.join(x[0] for x in w),'||',c if ' '.join(x[0] for x in w)!=c else '=')
json.dump(W,open("words.json","w"),ensure_ascii=False);print(tot)
