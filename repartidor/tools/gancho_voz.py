import json,urllib.request,concurrent.futures as c
V='3fd30eb913954065b646080b329e9a08'
L={'a':'[shouting] [scared] ¡No abras! [whispering] El que está tocando la puerta... [scared] sos vos.','b':'[screaming] ¡NO ABRAS! [low voice] El que está afuera... sos vos.','c':'[shouting] ¡No abras, hermano! [whispering] El que está golpeando la puerta... sos vos.','d':'[shouting] ¡No abras! [scared] El que está golpeando... ¡sos vos!'}
def go(a):
    k,t=a
    r=urllib.request.Request('https://api.fish.audio/v1/tts',json.dumps({'text':t,'reference_id':V,'format':'wav','temperature':.85,'top_p':.85}).encode(),{'Content-Type':'application/json','Authorization':'Bearer dummy','model':'s2.1-pro-free'})
    try:open(f'hook/{k}.wav','wb').write(urllib.request.urlopen(r,timeout=50).read());return k,'ok'
    except Exception as e:return k,repr(e)
with c.ThreadPoolExecutor(4) as p:print(list(p.map(go,L.items())))
