# varias tomas por frase, mismas palabras que lineas.json con puntuación marcada
import json,urllib.request,concurrent.futures as c,sys
V='add8e296fc944be2a8b2a233d79232cf';O=sys.argv[1]
L=json.load(open('lineas.json'))
def go(a):
    k,n=a
    for _ in range(3):
        try:
            r=urllib.request.Request('https://api.fish.audio/v1/tts',json.dumps({'text':'[excited] '+L[k],'reference_id':V,'format':'wav','temperature':[.6,.7,.7,.8,.9][n],'top_p':.8,'normalize':True}).encode(),{'Content-Type':'application/json','Authorization':'Bearer dummy','model':'s2.1-pro-free'})
            open(f'{O}/{k}_{n}.wav','wb').write(urllib.request.urlopen(r,timeout=50).read());return 1
        except Exception as e:x=repr(e)
    print(k,n,x);return 0
with c.ThreadPoolExecutor(5) as p:print(sum(p.map(go,[(k,n) for n in range(4) for k in L])))
