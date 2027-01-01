import json,sys,urllib.request,concurrent.futures as c
V='3fd30eb913954065b646080b329e9a08'
L={'1a':'[shouting] ¡No soy el primero que despierta!','1b':'[screaming] [terrified] ¡¡NO SOY EL PRIMERO QUE DESPIERTA!!',
'2a':'[serious] [low voice] Año dos mil ciento ochenta y nueve.','3a':'[scared] [low voice] Desperté solo. Y no recuerdo cómo llegué acá.',
'4a':'[whispering] [scared] Y la Tierra... ya no está.','4b':'[low voice] [shocked] Y la Tierra... ya no está.'}
def go(k):
    r=urllib.request.Request('https://api.fish.audio/v1/tts',json.dumps({'text':L[k],'reference_id':V,'format':'wav','temperature':.85,'top_p':.85}).encode(),{'Content-Type':'application/json','Authorization':'Bearer dummy','model':'s2.1-pro-free'})
    try: d=urllib.request.urlopen(r,timeout=90).read(); open(f'voz/{k}.wav','wb').write(d); return k,len(d)
    except urllib.error.HTTPError as e: return k,e.code,e.read()[:200]
with c.ThreadPoolExecutor(3) as p:
    for x in p.map(go,L): print(x)
