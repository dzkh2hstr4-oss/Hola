import sys;src=open('mix.py').read().split('# --- música')[0].replace("D=TL['dur']","D=3.25");exec(src)
V0=np.load('out/hookvoz.npy');G=(.03,.30,.57,1.02,1.34,1.66)
for i,g in enumerate(G):
    t=t_(.3);k=norm(np.sin(2*np.pi*(95*t+30*(1-np.exp(-t*40))/40))*np.exp(-t*16)+.6*bp(noise(.3),180,1400)*np.exp(-t*34)+.12*hp(noise(.3),2500)*np.exp(-t*70));put(fx,k,g,.62 if i<3 else .5,(-.1,.1)[i%2]);put(fx,clack(.6),g+.015,.13,.3)
tt=T;r=np.sin(2*np.pi*np.cumsum(48*2**(tt/2.5*1.2))/SR)*np.clip(tt/.5,0,1)*(tt<2.14);mus+=(np.tanh(2.2*r)*.045)[:,None]
t=t_(1.1);hi=sum(np.sin(2*np.pi*f*t+f) for f in(1244.5,1318.5,1396.9))*np.linspace(0,1,len(t))**2;put(mus,norm(hi)*.05,1.05)
t=t_(.45);put(fx,norm(bp(noise(.45),500,2600)*np.sin(np.pi*t/.45)**2),1.36,.07)
put(mus,boom(40,.9),2.56,.62);t=t_(.62);put(mus,norm(sum(np.tanh(2*np.sin(2*np.pi*f*t)) for f in(110,116.5,155.6,220,233)))*np.exp(-t*2.5),2.56,.15)
put(fx,whoosh(.25),2.42,.15)
v=hp(V0,80);v=compress(v/np.abs(v).max()*.9);v*=.19/np.sqrt(np.mean(v[np.abs(v)>.03]**2));V=rev(np.stack([v,v],1)*.72,.9,.08)
e=np.convolve(np.clip(np.abs(v)/.05,0,1),np.ones(4800)/4800,'same');bg=(rev(mus,1.2,.2)+rev(fx,1.4,.2))*(1-.45*e)[:,None]*.75;x=V+bg
c=int(3.125*SR);x[c:]*=np.exp(-np.arange(N-c)/SR*80)[:,None]
x=np.stack([limit(x[:,c]/max(1,np.abs(x).max()/1.3)) for c in(0,1)],1);sf.write('out/hookmix.wav',x,SR,subtype='PCM_24')
for a,b in((.12,.87),(.95,2.03),(2.2,2.95)):print(round(20*np.log10(np.sqrt(np.mean(V[int(a*SR):int(b*SR)]**2))/np.sqrt(np.mean(bg[int(a*SR):int(b*SR)]**2))),1))
