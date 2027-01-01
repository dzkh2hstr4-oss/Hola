# varias tomas por frase, mismas palabras que lineas.json con puntuación marcada
import json,urllib.request,concurrent.futures as c,sys
V='3fd30eb913954065b646080b329e9a08';O=sys.argv[1]
L={"01":"Son las tres de la mañana, y pedís una pizza.",
"02":"Tocan el timbre. Abrís... [surprised] ¡Y el repartidor sos vos!",
"03":"Y te dice: [whispering] No te comas la pizza.",
"04":"Y vos: [confused] ¿Eh? ... ¿Y por qué no?",
"05":"Y te dice: [embarrassed] Porque yo me la comí.",
"06":"Y por el pasillo viene otro vos, en calzones, gritando: [shouting] ¡No le creas! ... ¡La trampa es la gorra!",
"07":"Se abre el ascensor... [surprised] ¡Y hay como veinte más!",
"08":"[low voice] Todos te miran. ... Todos con hambre.",
"09":"Así que hacés lo único lógico, hermano: [excited] ¡le pegás un mordisco!",
"10":"[low voice] Y de repente... se apaga todo.",
"11":"Y ahora estás vos en el pasillo. Con la gorra. Y con la pizza.",
"12":"Respirás hondo... y tocás el timbre."}
def go(a):
    k,n=a
    for _ in range(3):
        try:
            r=urllib.request.Request('https://api.fish.audio/v1/tts',json.dumps({'text':L[k],'reference_id':V,'format':'wav','temperature':[.6,.7,.7,.8,.9][n],'top_p':.8,'normalize':True}).encode(),{'Content-Type':'application/json','Authorization':'Bearer dummy','model':'s2.1-pro-free'})
            open(f'{O}/{k}_{n}.wav','wb').write(urllib.request.urlopen(r,timeout=50).read());return 1
        except Exception as e:x=repr(e)
    print(k,n,x);return 0
with c.ThreadPoolExecutor(5) as p:print(sum(p.map(go,[(k,n) for n in range(5) for k in L])))
