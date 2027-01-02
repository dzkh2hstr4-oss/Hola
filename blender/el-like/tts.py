import json,urllib.request,os,sys,concurrent.futures as cf
from lines import L,V
def go(a):
    i,s,c,t,p=a;f=f"v/{i}.wav"
    if os.path.exists(f) and i not in sys.argv: return i,'skip'
    b=json.dumps(dict(text=t,reference_id=V[s],format="wav",sample_rate=44100,temperature=.7,top_p=.7)).encode()
    for k in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request("https://api.fish.audio/v1/tts",b,{"model":"s2.1-pro-free","content-type":"application/json","user-agent":"curl/8"}),timeout=120).read()
            open(f,"wb").write(r);return i,len(r)
        except Exception as e: err=str(e)
    return i,err
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(go,L): print(*r,end='; ')
