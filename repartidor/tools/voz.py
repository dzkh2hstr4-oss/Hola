import json,urllib.request,concurrent.futures as c,sys
V='3fd30eb913954065b646080b329e9a08'
L=json.load(open('lineas.json'))
def go(a):
    k,t=a
    for n in range(3):
        try:
            r=urllib.request.Request('https://api.fish.audio/v1/tts',json.dumps({'text':t,'reference_id':V,'format':'wav','temperature':.85,'top_p':.85}).encode(),{'Content-Type':'application/json','Authorization':'Bearer dummy','model':'s2.1-pro-free'})
            open(f'voz/{k}.wav','wb').write(urllib.request.urlopen(r,timeout=60).read());return k,'ok'
        except Exception as e: x=repr(e)
    return k,x
K=sys.argv[1:] or L
with c.ThreadPoolExecutor(4) as p:
    for x in p.map(go,[(k,L[k]) for k in K]):print(x)
