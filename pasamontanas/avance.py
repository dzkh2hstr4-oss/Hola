# avance provisional: usa la imagen ya hecha donde el plano argentino aún no está
import json,os,sys
ES=json.load(open('tl_es.json'))['shots'];P=json.load(open('plan.json'));S={}
for p in P:S.setdefault(p[3],[]).append(p)
L={n:round(b*24)-round(a*24) for a,b,n in ES};end=S[sys.argv[1]][-1][0]+1
for n,v in S.items():
    for i,(f,k,o,_) in enumerate(v):
        if f>=end:continue
        q=v[0][2]+(round(i*(L[n]-1)/max(1,len(v)-1)) if k=='nuevo' else min(i,L[n]-1))
        a=f'out/fa/{f:05d}.jpg';a=a if os.path.exists(a) else f'out/f/{q:05d}.jpg'
        os.symlink(os.path.abspath(a),f'out/fp/{f:05d}.jpg')
print(end)
