# Graba la narración con la voz Leo (Fish Audio, modelo gratuito). Necesita el entorno que tiene la clave de api.fish.audio.
import json,os,urllib.request,concurrent.futures as cf
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'leo');os.makedirs(D,exist_ok=True)
FRASES=[
 "Pedí un Uber para ir al gimnasio.",
 "Venía compartido. Con tres encapuchados.",
 "¿Y quién conduce? Preferí abrocharme.",
 "Esas bolsas no eran de yoga.",
 "Me puse el pasamontañas. Por educación.",
 "Primera parada: el banco.",
 "Yo solo quería cambiar un billete de cincuenta.",
 "El techo no tuvo la culpa.",
 "La contraseña era: uno, dos, tres, cuatro.",
 "Qué amarillo todo.",
 "Salimos con bolsas a juego. Ante todo, estilo.",
 "El coche estaba en doble fila. Huimos en bici.",
 "Mi cesta pesaba demasiado. Y se movía.",
 "Hola, dijo la cesta.",
 "¡Aaaah!",
 "Luego me cayó bien.",
 "Entonces llegó la policía. Toda.",
 "Y sus dos helicópteros.",
 "Rojo se cayó por la izquierda.",
 "Amarillo, por la derecha. Muy simétrico.",
 "Al menos el atardecer era bonito.",
 "El puente se estaba levantando.",
 "Frenar era una opción.",
 "No la nuestra.",
 "Negro sí frenó. Muy sensato.",
 "La policía también voló. Un poquito.",
 "Vale… ¿y ahora cómo se baja?",
 "El alien ya había pedido transporte.",
 "Llegó en dos minutos. Cinco estrellas.",
 "La bici no pagaba suplemento.",
 "Este tampoco llevaba conductor.",
 "Una semana después, él ya tenía cadena.",
 "Y gafas. De noche.",
 "El botín duró exactamente una noche.",
 "La policía también libraba.",
 "¿El gimnasio? Mañana.",
 "Fin."
]
def g(a):
    i,k=a;p=f'{D}/{i}_t{k}.mp3'
    if os.path.exists(p):return
    b=json.dumps({'text':FRASES[i],'reference_id':'a335d470fff248e8890dce6550a2874b','format':'mp3','latency':'normal'}).encode()
    r=urllib.request.Request('https://api.fish.audio/v1/tts',data=b,headers={'Authorization':'Bearer dummy','model':'s2.1-pro-free','Content-Type':'application/json'})
    for n in range(4):
        try:x=urllib.request.urlopen(r,timeout=180).read();break
        except Exception as e:
            if n==3:raise
            __import__('time').sleep(4*(n+1))
    open(p,'wb').write(x);print(i,k,len(x),flush=True)
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(g,[(i,k) for i in range(len(FRASES)) for k in (1,2)]))
print('LISTO',len(os.listdir(D)))
