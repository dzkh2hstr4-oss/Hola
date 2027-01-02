import json,urllib.request,sys,concurrent.futures as cf,subprocess,difflib,re,unicodedata
import numpy as np
from lines import L,V
from faster_whisper import WhisperModel
SR=44100
def get(a):
  i,s,c,t,p,k=a
  b=json.dumps(dict(text=t,reference_id=V[s],format="wav",sample_rate=SR,temperature=.75,top_p=.75)).encode()
  for _ in range(4):
    try:
      r=urllib.request.urlopen(urllib.request.Request("https://api.fish.audio/v1/tts",b,{"model":"s2.1-pro-free","content-type":"application/json","user-agent":"curl/8","authorization":"Bearer dummy"}),timeout=90).read();open(f"v/{i}_{k}.wav","wb").write(r);return i,k,len(r)
    except Exception as e:err=repr(e)+getattr(e,'read',lambda:b'')().decode()[:100]
  return i,k,err
only=sys.argv[1:]
with cf.ThreadPoolExecutor(5) as ex:
  R=list(ex.map(get,[(*l,k) for l in L for k in (0,1) if not only or l[0] in only]))
print([r for r in R if isinstance(r[2],str)][:3])
