import soundfile as sf,numpy as np,json,soxr
a,sr=sf.read('hook/d.wav');D=3.25;SR=48000;o=np.zeros(int(D*SR))
for s,e,at in((0,.75,.12),(1.27,2.35,.95),(2.72,3.45,2.2)):
    x=soxr.resample(a[int(s*sr):int(e*sr)],sr,SR);n=240;x[:n]*=np.linspace(0,1,n);x[-n*4:]*=np.linspace(1,0,n*4);o[int(at*SR):int(at*SR)+len(x)]+=x
np.save('out/hookvoz.npy',o);n=78;h=SR//24;e=np.array([np.sqrt((o[i*h:(i+1)*h]**2).mean()) for i in range(n)]);e=np.clip(e/np.percentile(e,88),0,1)
w=[('¡No',.12,.34),('abras!',.34,.93),('El',.98,1.1),('que',1.1,1.22),('está',1.22,1.42),('golpeando…',1.42,2.15),('¡sos',2.26,2.56),('vos!',2.56,3.08)]
T=json.load(open('timeline.json'));T.update(dur=D,sub=[[s,b,x] for x,s,b in w],env=[round(float(x),3) for x in e],shots=[(0,.95,'mirilla1'),(.95,2.15,'adentro'),(2.15,D,'mirilla2')]);json.dump(T,open('hook/timeline.json','w'),ensure_ascii=False)
