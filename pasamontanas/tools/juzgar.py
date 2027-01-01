import sys,glob,json,re,soundfile as sf,numpy as np,difflib,unicodedata
from faster_whisper import WhisperModel
S=sys.argv[1];L=json.load(open('lineas.json'));m=WhisperModel(sys.argv[2],device='cpu',compute_type='int8',cpu_threads=2)
n=lambda s:re.sub(r'[^a-zñáéíóúü ]','',re.sub(r'\[.*?\]','',s).lower().replace('20','veinte').replace('3','tres')).split()
out={}
for f in sorted(glob.glob(S+'/*.wav')) if len(sys.argv)<4 else sys.argv[3].split(','):
    k=f.split('/')[-1][:-4];s,i=m.transcribe(f,language='es',word_timestamps=True,condition_on_previous_text=False,beam_size=5)
    w=[(x.word.strip(),round(float(x.start),2),round(float(x.end),2)) for q in s for x in q.words];a,sr=sf.read(f);h=sr//50;e=np.array([np.sqrt((a[j:j+h]**2).mean()) for j in range(0,len(a)-h,h)]);q=e<e.max()*.035;g=[];st=None
    for j,z in enumerate(np.r_[q,False]):
        if z and st is None:st=j
        if not z and st is not None:
            if j-st>=6 and st>0 and j<len(q):g.append((round(st/50,2),round((j-st)/50,2)))
            st=None
    r=difflib.SequenceMatcher(None,n(L[k[:2]]),n(' '.join(x[0] for x in w))).ratio();out[k]=dict(r=r,w=w,g=g,d=len(a)/sr);print(k,round(r,2),round(len(a)/sr,2),' '.join(x[0] for x in w),g,flush=True)
json.dump(out,open(S+'/j_%s.json'%(k if len(sys.argv)>3 else 'all'),'w'),ensure_ascii=False)
