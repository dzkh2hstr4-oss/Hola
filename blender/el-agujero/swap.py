# same narrator for the notes: swap those lines inside their original time slots
import json,numpy as np
s=open('../ce/pick.py').read();i=s.index("out=[];TL=[]");exec(s[:i].replace("from lines import L","from lines import L,V"))
T=json.load(open('tl.json'));vo=np.load('voice.npy').copy();LL=T['lines'];P={l[0]:l for l in L}
for j,l in enumerate(LL):
  if l['s']!='K':continue
  nxt=LL[j+1]['a'] if j+1<len(LL) else T['total'];slot=nxt-l['a']-.08;B=None
  for k in(0,1):
    for tp in(1.0,1.08,1.18):
      x=trim(load(f"v/{l['id']}_{k}.wav",tempo=tp));d=len(x)/SR
      if d<=slot:break
    x=x/np.sqrt((x**2)[np.abs(x)>.01].mean())*.13
    y=np.interp(np.arange(0,len(x),SR/16000),np.arange(len(x)),x).astype(np.float32);y=np.r_[np.zeros(4000,np.float32),y,np.zeros(4000,np.float32)]
    w=[(a.start-.25,a.end-.25,a.word.strip()) for g in m.transcribe(y,language='es',word_timestamps=True,beam_size=1)[0] for a in g.words];sc=difflib.SequenceMatcher(None,n(l['text']),n(' '.join(a[2] for a in w))).ratio()
    if d<=slot and(B is None or sc>B[0]):B=(sc,x,w,d,tp,k)
  sc,x,w,d,tp,k=B;cw=l['text'].split();off=0 if l['id']=='21' else min(.15,max(0,(slot-d)*.3))
  if len(w)==len(cw):q=[(a,b) for a,b,_ in w]
  else:c=np.cumsum([0]+[len(z)+2 for z in cw]);q=[(d*c[z]/c[-1],d*c[z+1]/c[-1]) for z in range(len(cw))]
  a=int(l['a']*SR);vo[a:int(nxt*SR)]=0;p=a+int(off*SR);x=np.tanh(x*1.1);vo[p:p+len(x)]=x[:len(vo)-p];t=l['a']+off
  l['words']=[[round(t+max(0,u),2),round(t+v,2),z] for (u,v),z in zip(q,cw)];l['b']=round(t+d,3);print(l['id'],round(sc,2),'slot',round(slot,2),'dur',round(d,2),tp,' '.join(z[2] for z in w))
np.save('voice2.npy',vo);json.dump(T,open('tl2.json','w'),ensure_ascii=False)
