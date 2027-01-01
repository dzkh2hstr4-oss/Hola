import json,sys,urllib.request,concurrent.futures as c
B='https://black-forest-labs-flux-1-schnell.hf.space/gradio_api'
def rq(u,d=None): return urllib.request.urlopen(urllib.request.Request(u,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'}),timeout=150).read()
def go(j):
    k,p,s=j
    try:
        e=json.loads(rq(B+'/call/infer',{'data':[p,s,False,768,1344,4]}))['event_id']
        t=rq(f'{B}/call/infer/{e}').decode()
        if 'event: complete' not in t: return k,t[-300:]
        u=json.loads(t.split('event: complete\ndata: ')[1].split('\n')[0])[0]['url']
        open(f'img/{k}.webp','wb').write(rq(u)); return k,'ok'
    except Exception as x: return k,repr(x)[:200]
J=json.load(open(sys.argv[1]))
with c.ThreadPoolExecutor(2) as p:
    for x in p.map(go,J): print(x,flush=True)
