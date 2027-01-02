import sys
from shots import *
# full.py part nparts threads [frames...]
p,n,th=map(int,sys.argv[1:4]);scn.render.threads_mode='FIXED';scn.render.threads=th;os.makedirs('fr',exist_ok=True)
N=int(TOT*FPS);fr=[int(x) for x in sys.argv[4:]] or None
if fr is None:
    # contiguous chunks per shot, interleaved across workers, so a shot stays in one process
    fr=[]
    for k,(a,b,fn) in enumerate(LIST):
        if k%n==p: fr+=range(round(a*FPS),min(N,round(b*FPS)))
for f in fr:
    o=f'/root/work/fr/{f:05d}.jpg'
    if os.path.exists(o) and len(sys.argv)<5: continue
    t0=time.time();k,nm=setup(f);scn.render.filepath='/root/work/fr/tmp%d.jpg'%p;bpy.ops.render.render(write_still=True);os.replace(scn.render.filepath,o);print('F',f,nm,round(time.time()-t0,2),flush=True)
