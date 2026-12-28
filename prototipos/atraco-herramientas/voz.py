# voz.py MOTOR(edge|fish): graba cada frase, corta silencios, ecualiza como el canal y saca los tiempos de cada palabra
import sys,re,json,os,subprocess,asyncio,ssl,urllib.request,concurrent.futures as cf
S='/tmp/claude-0/s/010197394194/scratchpad/';M=sys.argv[1];D=S+f'voz/{M}/';os.makedirs(D,exist_ok=True)
src=open('/home/user/Hola/prototipos/atraco-lowpoly.html').read()
durs=[float(x) for x in re.findall(r"\{name:'[^']*',dur:([\d.]+)",src)];assert len(durs)==7,durs
L=[]
for k,m in enumerate(re.findall(r"^\s*subs:(\[\[.*\]\]),?\s*$",src,re.M)):
    for a,b,t in re.findall(r"\[([\d.]+),([\d.]+),'([^']*)'",m): L.append((k,float(a),float(b),t))
SAY={'La contraseña era 1234.':'La contraseña era: uno, dos, tres, cuatro.','—Hola —dijo la cesta.':'Hola, dijo la cesta.','¡Aaaaah!':'¡Aaaah!','Yo solo quería cambiar un billete de 50.':'Yo solo quería cambiar un billete de cincuenta.','FIN':'Fin.'}
CTX=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
def edge(i,t):
    import edge_tts,edge_tts.communicate as c;c.SSL_CTX=CTX
    async def go():
        ws=[];f=open(D+f'{i}.mp3','wb')
        async for x in edge_tts.Communicate(t,'es-ES-AlvaroNeural',boundary='WordBoundary').stream():
            if x['type']=='audio': f.write(x['data'])
            elif x['type']=='WordBoundary': ws.append([x['text'],x['offset']/1e7,(x['offset']+x['duration'])/1e7])
        f.close();return ws
    return asyncio.run(go())
LEO='/home/user/Hola/prototipos/atraco-herramientas/leo/'  # tomas de grabar_leo.py
import unicodedata
norm=lambda t:''.join(c for c in unicodedata.normalize('NFD',t.lower()) if c.isalnum())
OIDO={}
if M=='fish':
    for q in range(4):OIDO.update(json.load(open(S+f'voz/oido{q}.json')))  # transcripciones de oir.py
ELEGIDA={}
def fish(i,t):  # la toma que mejor se entiende; a igualdad, la más corta
    import difflib,shutil
    c=[]
    for k in(1,2):
        p=f'{LEO}{i}_t{k}.mp3';x=pcm(p);h=''.join(w[0]for w in OIDO[f'{i}_t{k}']);h=h.replace('50','cincuenta').replace('1,2,3,4','unodostrescuatro').replace('1234','unodostrescuatro').replace('5','cinco')
        c.append((-round(difflib.SequenceMatcher(None,norm(t),norm(h)).ratio(),2),len(x),p,h))
    c.sort();ELEGIDA[i]=c[0][2].split('/')[-1][:-4];shutil.copy(c[0][2],D+f'{i}.mp3');print(i,-c[0][0],t,'|',c[0][3],flush=True)
EQ="highpass=f=70,equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=4500:t=q:w=1.5:g=2,acompressor=threshold=0.1:ratio=3:attack=5:release=80:makeup=1.6,"
import numpy as np
def pcm(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
def one(a):
    i,(k,s,e,t)=a;say=SAY.get(t,t);ws=(edge if M=='edge' else fish)(i,say);x=pcm(D+f'{i}.mp3')
    hop=160;r=np.array([np.sqrt((x[j:j+hop]**2).mean()) for j in range(0,len(x)-hop,hop)]);on=np.where(r>max(.004,r.max()*.02))[0];st=max(0,on[0]/100-.02);en=min(len(x)/16000,on[-1]/100+.08)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(st),'-t',str(en-st),'-i',D+f'{i}.mp3','-af',EQ+'loudnorm=I=-17:TP=-2:LRA=11','-ar','48000','-ac','1',D+f'{i}.wav'],check=True)
    return{'i':i,'sc':k,'plan':s,'text':t,'say':say,'dur':round(en-st,3),'st':st,'ws':ws}
with cf.ThreadPoolExecutor(4 if M=='edge' else 1) as ex: R=list(ex.map(one,enumerate(L)))
if M=='fish':
    for r in R:r['ws']=OIDO[ELEGIDA[r['i']]]
def wt(r):  # tiempos por palabra del subtítulo: directos si cuadran, si no proporcionales
    w=r['text'].replace('—','').split();n=len(w)
    if len(r['ws'])==n:return[[a,round(max(0,b[1]-r['st']),3)]for a,b in zip(w,r['ws'])]
    say=r['say'].split();q=[max(2,len(re.sub(r'\W','',a)))+(3 if a[-1] in'.,:?' else 0)for a in w];tot=sum(q);o=[];c=0
    for a,z in zip(w,q):o.append([a,round(r['dur']*c/tot,3)]);c+=z
    print('proporcional:',r['text'],[x[0]for x in r['ws']]);return o
GAP=.12;LATE=.75;EARLY=.6;lens=[];out=[]
for k in range(7):
    Q=[r for r in R if r['sc']==k]
    def fit(v):
        p=0;o=[]
        for r in Q:
            a=max(r['plan']*v-EARLY,p+GAP if o else .15);o.append(a);p=a+r['dur']
            if a-r['plan']*v>LATE:return None
        if p>durs[k]*v-.1:return None
        n=durs[k]*v-.1+GAP
        for j in range(len(Q)-1,-1,-1):o[j]=max(o[j],min(Q[j]['plan']*v,n-GAP-Q[j]['dur']));n=o[j]
        return o
    v=1.0
    while fit(v) is None:v+=.005
    lens.append(round(durs[k]*v,3));print('escena',k+1,'x%.3f'%v,lens[-1])
    for r,a in zip(Q,fit(v)):out.append({'e':k,'a':round(a,3),'d':r['dur'],'w':wt(r),**({'fin':1} if r['text']=='FIN' else {}),'i':r['i']})
tot=sum(lens);json.dump({'len':lens,'frases':out},open(D+'voz.json','w'),ensure_ascii=False)
inp=[];f='';acc=[sum(lens[:k])for k in range(7)]
for n,o in enumerate(out):
    ms=round((acc[o['e']]+o['a'])*1000);inp+=['-i',D+f"{o['i']}.wav"];f+=f'[{n}:a]adelay={ms}[a{n}];'
f+=''.join(f'[a{n}]'for n in range(len(out)))+f'amix=inputs={len(out)}:normalize=0,apad=whole_dur={tot},atrim=0:{tot}[m]'
subprocess.run(['ffmpeg','-v','error','-y']+inp+['-filter_complex',f,'-map','[m]','-ar','48000',D+'narracion.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',D+'narracion.wav','-ac','1','-b:a','56k',D+'narracion.mp3'],check=True)
import base64
for o in out:o.pop('i')
J=json.dumps({'len':lens,'frases':out,'audio':'data:audio/mpeg;base64,'+base64.b64encode(open(D+'narracion.mp3','rb').read()).decode()},ensure_ascii=False,separators=(',',':'))
a=src.index('/*VOZ*/');b=src.index('/*FINVOZ*/');open('/home/user/Hola/prototipos/atraco-lowpoly.html','w').write(src[:a]+'/*VOZ*/const VOZ='+J+';'+src[b:])
print('total',round(tot,2),'voz',round(sum(o['d']for o in out),1))
