# reaprovecha la imagen de la versión en castellano: copia, alarga o rehace cada plano -> plan.json
import json,math,os,shutil
A=json.load(open('tl_es.json'));B=json.load(open('timeline.json'));F=24
TALK={'jefe','soyyo','pregunta','nadie','genio','torta_grito','rica'}
EV={'mascara':[('01',2,2),('01',5,5)],'llora':[('08',12,10)],'cumple':[('08',18,16)],'megafono':[('09',2,1),('09',4,3)],'polis_miran':[('09',11,10)],'furgo':[('13',4,4),('13',6,6)],'bolsa':[('13',14,14)],'otra_vez':[('14',13,13)],'plano_reves':[('04',-3,8)],'cuatro':[('02',4,4)],'miran':[('02',7,7)],'mala_idea':[('01',11,11)]}
P=[];c=dict(copia=0,alarga=0,nuevo=0)
fr=lambda a,b:[f for f in range(0,1+math.ceil(b*F)) if a<=(f+.5)/F<b]
for (a,b,n),(x,y,_) in zip(A['shots'],B['shots']):
    fa,fb=fr(a,b),fr(x,y);full=n in TALK or len(fb)>1.3*len(fa);d=0
    for l,i,j in EV.get(n,[]):d=max(d,abs((A['w'][l][i]-a)-(B['w'][l][j]-x)))
    full=full or d>.25
    for q,f in enumerate(fb):
        k='nuevo' if full else 'copia' if q<len(fa) else 'alarga';c[k]+=1;P.append([f,k,fa[0]+q,n])
    print(n,len(fa),len(fb),'NUEVO' if full else '',round(d,2),end=' | ')
json.dump(P,open('plan.json','w'));print('\n',c,[p[0] for p in P]==list(range(len(P))))
