import sys
from shots import *
# preview.py part nparts outdir u...
p,n=int(sys.argv[1]),int(sys.argv[2]);us=[float(x) for x in sys.argv[3].split(',')];only=sys.argv[4].split(',') if len(sys.argv)>4 else None
settings(270,480,5);scn.render.threads_mode='FIXED';scn.render.threads=1;os.makedirs('pv',exist_ok=True)
L2=[x for x in LIST if not only or x[2].__name__ in only]
for k,(a,b,fn) in enumerate(L2):
    if k%n!=p: continue
    for u in us:
        f=min(int(round((a+(b-a)*u)*FPS)),round(b*FPS)-1)
        try: setup(f)
        except Exception as e: import traceback;traceback.print_exc();print('FAIL',fn.__name__);break
        scn.render.filepath=f'/root/work/pv/{LIST.index((a,b,fn)):02d}_{fn.__name__}_{int(u*100):02d}.jpg';bpy.ops.render.render(write_still=True)
