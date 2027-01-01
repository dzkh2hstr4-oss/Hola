# elige tomas, coloca las frases y saca tiempos de palabras, boca y planos -> timeline.json, out/voz.npy, voz/
import json,re,difflib,unicodedata,sys,os,numpy as np,soundfile as sf
S=os.environ.get('TK','/tmp/claude-0/s/898665057788/scratchpad');FPS=24;SR=44100
PICK={'01':2,'02':3,'03':0,'04':3,'05':3,'06':3,'07':1,'08':2,'09':1,'10':3,'11':0,'12':1,'13':3,'14':2}
GAP={'01':.50,'02':.45,'03':.45,'04':.50,'05':.40,'06':.65,'07':.60,'08':.55,'09':.60,'10':.50,'11':.55,'12':.60,'13':.60,'14':1.0}
L=json.load(open('lineas.json'))
if os.path.exists(S+'/pm'):
    J={**json.load(open(S+'/pma/j_all.json')),**json.load(open(S+'/pmb/j_all.json'))};T={}
    for k,n in PICK.items():
        a,sr=sf.read(f'{S}/pm/{k}_{n}.wav');a=a if a.ndim==1 else a.mean(1);sf.write(f'voz/{k}.wav',a,sr,subtype='PCM_16');T[k]=dict(w=J[f'{k}_{n}']['w'],g=J[f'{k}_{n}']['g'],d=len(a)/sr)
    json.dump(T,open('tools/asr.json','w'),ensure_ascii=False)
T=json.load(open('tools/asr.json'));nm=lambda s:re.sub(r'[^a-z0-9ñ]','',unicodedata.normalize('NFD',s.lower().replace('ñ','~')).encode('ascii','ignore').decode().replace('~','n')).replace('20','veinte')
t0=.12;o={};w={};sub=[];V=[]
for k,tx in L.items():
    W=re.sub(r'\[.*?\]','',tx).split();A=[list(x) for x in T[k]['w']]
    for g,d in T[k]['g']:   # las pausas empujan la palabra siguiente
        e=g+d
        for i,x in enumerate(A):
            if i and g-.25<=x[1]<e-.03 and x[2]>e+.06:x[1]=round(e-.02,2);A[i-1][2]=min(A[i-1][2],g+.05)
    st=[None]*len(W);en=[None]*len(W)
    for a,b,n in difflib.SequenceMatcher(None,[nm(x) for x in W],[nm(x[0]) for x in A]).get_matching_blocks():
        for q in range(n):st[a+q],en[a+q]=A[b+q][1],A[b+q][2]
    for i in range(len(W)):   # huecos: reparte
        if st[i] is None:
            j=i
            while j<len(W) and st[j] is None:j+=1
            lo=en[i-1] if i else 0;hi=st[j] if j<len(W) else T[k]['d']-.05
            c=[x for x in A if lo-.02<=x[1]<hi-.01]
            for q in range(i,j):
                if len(c)==j-i:st[q],en[q]=c[q-i][1],c[q-i][2]
                else:st[q]=lo+(hi-lo)*(q-i)/(j-i);en[q]=lo+(hi-lo)*(q-i+1)/(j-i)
    if k=='03':st[10:]=[3.56,4.36,4.56,4.72];en[10:]=[3.8,4.54,4.7,5.0]
    o[k]=round(t0,3);w[k]=[round(t0+x,3) for x in st]
    for i,x in enumerate(W):sub.append([w[k][i],round(min(t0+(st[i+1] if i+1<len(W) else en[i]+.2),w[k][i]+.9),3),x])
    a,sr=sf.read(f'voz/{k}.wav');a=np.interp(np.arange(0,len(a)/sr,1/SR),np.arange(len(a))/sr,a);V.append((t0,a));t0+=T[k]['d']+GAP[k]
DUR=round(t0*FPS)/FPS;mixv=np.zeros(int(DUR*SR)+SR)
for a,v in V:i=int(a*SR);mixv[i:i+len(v)]+=v
n=round(DUR*FPS);h=SR//FPS;e=np.array([np.sqrt((mixv[int(i*SR/FPS):int(i*SR/FPS)+h]**2).mean()) for i in range(n)]);e=np.clip((e/np.percentile(e[e>.01],85)-.12)/.9,0,1);e=np.r_[e[0],e[:-1]]*.25+e*.75
np.save('out/voz.npy',mixv[:int(DUR*SR)].astype(np.float32))
P=[('calle_frio','01',-1),('mascara','01',2),('camina_banco','01',6),('mala_idea','01',10),('cuatro','02',0),('miran','02',6),('jefe','02',9),('moneda','03',0),('soyyo','03',9),('plano_mesa','04',0),('plano_reves','04',6),('pulga','05',0),('pregunta','05',7),('ocurre','06',0),('nadie','06',9),('silencio','07',0),('genio','07',1),('policia','08',0),('llora','08',5),('cumple','08',11),('megafono','09',0),('torta_grito','09',6),('polis_miran','09',9),('torta_va','10',0),('velitas','10',6),('canta_l','11',0),('canta_r','11',3),('canta_c','11',6),('aplauden','12',0),('trencito','12',4),('trencito2','12',9),('furgo','13',0),('bolsa','13',10),('rica','13',17),('vuelve','14',0),('moneda2','14',6),('otra_vez','14',11)]
st=[0 if i<0 else round(w[k][i]-.07,3) for _,k,i in P];sh=[(a,b,n) for a,b,(n,_,_) in zip(st,st[1:]+[DUR],P)]
json.dump(dict(dur=DUR,o=o,w=w,sub=sub,env=[round(float(x),3) for x in e],shots=sh),open('timeline.json','w'),ensure_ascii=False)
if __name__=='__main__':
    print(DUR,n,'fotogramas');print(' '.join(f'{c}:{b-a:.1f}' for a,b,c in sh));print(w['03'],w['09'])
