import sys,bpy,json,os,time,random
bpy.ops.wm.read_factory_settings(use_empty=True)
from sets import *
import ui, numpy as np
TL=json.load(open('/root/work/tl.json'));FPS=24;ST={l['id']:l['s'] for l in TL['lines']};EN={l['id']:l['e'] for l in TL['lines']}
WD={l['id']:l['words'] for l in TL['lines']};ENV=TL['env'];TOT=TL['total']
scn=bpy.context.scene
# ---------------------------------------------------------------- render settings
scn.render.engine='CYCLES';cy=scn.cycles
def settings(w=720,h=1280,spp=5):
    scn.render.resolution_x=w;scn.render.resolution_y=h;cy.samples=spp;cy.use_denoising=True;cy.denoising_quality='FAST';cy.denoising_prefilter='FAST';cy.debug_bvh_type='STATIC_BVH'
    cy.use_adaptive_sampling=False;cy.max_bounces=1;cy.diffuse_bounces=1;cy.glossy_bounces=0;cy.transmission_bounces=0;cy.transparent_max_bounces=4
    cy.use_fast_gi=True;cy.ao_bounces=1;cy.ao_bounces_render=1;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=3;cy.sample_clamp_direct=12
    scn.render.use_persistent_data=True;scn.render.image_settings.file_format='JPEG';scn.render.image_settings.quality=95
settings()
world=bpy.data.worlds.new("w");scn.world=world;world.use_nodes=True;BG=world.node_tree.nodes["Background"];world.light_settings.distance=1.4
img=bpy.data.images.new("screen",ui.W,ui.H);_last=[None]
def screen(im):
    a=np.asarray(im.convert('RGBA'),np.float32)/255;h=hash(a.tobytes())
    if h!=_last[0]:
        p=f'/root/work/scr/{os.getpid()}_{abs(h)}.png';im.convert('RGB').save(p);old=TEX.image;TEX.image=bpy.data.images.load(p);_last[0]=h
        if old: bpy.data.images.remove(old)
        TEX.image.pixels[0]
P=protagonist();C=accomplice();E=ex();K=cop();M=Monster();ph=Phone(img);CU=Cubes();TEX=[n for n in ph.screen.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'][0]
A,R,B,W=room_p(),room_ex(),facade(),closet()
ACT=[P,C,E,K,M];OBJ=dict(P=P.root,C=C.root,E=E.root,K=K.root,M=M.root,ph=ph.root,cu=CU.root,A=A.o,R=R.o,B=B.o,W=W.o)
# extra props
tear=[sphere(mat("#8FDBFF",.08,spec=.9,emit=.25),P.H,(.1*s,-.235,.26),(.016,.012,.024),seg=14) for s in (-1,1)]
sweat=[sphere(mat("#9FE3FF",.08,spec=.9,emit=.25),x.H,(0,0,0),(.014,.01,.022),seg=12) for x in (C,C,C)]
pomf=empty(name='pomf');[sphere(mat("#FBF6EE",.9),pomf,(.045*math.cos(k*2.4)*math.sqrt(1-(1-2*(k+.5)/20)**2),.045*math.sin(k*2.4)*math.sqrt(1-(1-2*(k+.5)/20)**2),.045*(1-2*(k+.5)/20)),.032,seg=12) for k in range(20)]
ban=empty(P.H,(.06,-.02,.58),(0,.3,.4));[capsule(mat("#FFD43B",.5),.035,.02,.2,ban,(0,0,.02),(math.radians(70),0,k*2.1),seg=14) for k in range(3)]
maskE=empty(name='maske');[sphere(mat("#FFD166",.6),maskE,(.066*s,0,0),(.066,.025,.047)) for s in (-1,1)]
OBJ.update(pomf=pomf,ban=ban,maskE=maskE)
camd=bpy.data.cameras.new("cam");camd.sensor_width=36;camd.clip_start=.03;camd.clip_end=100;camd.dof.use_dof=True;co=link(bpy.data.objects.new("cam",camd));co.rotation_mode='QUATERNION';scn.camera=co
AMB=dict(A=((.26,.32,.72),.62),R=((.62,.44,.72),.55),B=((.36,.38,.85),.6),W=((.62,.1,.14),.4))
# ---------------------------------------------------------------- math
def cl(x,a=0,b=1): return max(a,min(b,x))
def sm(x,a=0,b=1): x=cl((x-a)/(b-a));return x*x*(3-2*x)
def lin(x,a=0,b=1): return cl((x-a)/(b-a))
def back(x,a=0,b=1,k=1.7): x=lin(x,a,b)-1;return 1+(k+1)*x**3+k*x*x
def mix(a,b,u): return tuple(p+(q-p)*u for p,q in zip(a,b)) if hasattr(a,'__len__') else a+(b-a)*u
def n1(t,s=0): return math.sin(t*1.7+s*2.1)*.5+math.sin(t*2.9+s*5.3)*.3+math.sin(t*5.1+s)*.2
def shk(t,f=34): return math.sin(t*f)
D=math.radians
# ---------------------------------------------------------------- state per frame
class S: pass
st=S()
def CAM(p0,p1,t0,t1,l0=35,l1=None,roll=0,ease='c',fs=1.6,foc=None,jit=.006,shake=0):
    u=st.u;l1=l0 if l1 is None else l1
    k={'c':u*.55+sm(u)*.45,'out':1-(1-u)**2.4,'in':u**2,'lin':u}[ease]
    p=V(mix(p0,p1,k));tg=V(mix(t0,t1,k));t=st.t
    p+=V((n1(t,1),n1(t,2),n1(t,3)))*jit;tg+=V((n1(t,4),0,n1(t,5)))*jit*.7
    if shake: p+=V((shk(t,61),shk(t,47),shk(t,53)))*shake;tg+=V((shk(t,43),0,shk(t,59)))*shake
    d=tg-p;q=d.to_track_quat('-Z','Y');r=mix(roll[0],roll[1],k) if hasattr(roll,'__len__') else roll
    co.location=p;co.rotation_quaternion=q@Quaternion((0,0,1),D(r));camd.lens=mix(l0,l1,k)
    camd.dof.focus_distance=(V(foc)-p).length if foc else d.length;camd.dof.aperture_fstop=fs
def SET(name,*who):
    on=set(who)|{name}
    if on!=getattr(st,'vis',None):
        for k,o in OBJ.items():
            if k not in('ban',): show(o,k in on)
        if 'P' in on: masked(st.pm)
        if 'K' in on: show(K.flash,False)
        show(ban,False);[show(x,False) for x in tear+sweat]
        if name in 'ARW': show(dict(A=A,R=R,W=W)[name].front,False)
        st.vis=on
    c,s=AMB[name];BG.inputs[0].default_value=(*c,1);BG.inputs[1].default_value=s*getattr(st,'amb',1)
def masked(m):
    show(P.curl,not m);show(P.nape,m);show(P.mask,m)
def front(s,on=True):show(s.front,on)
def blink(t,s=0):
    x=(t+s*1.37)%2.9;return sm(x,0,.07)*(1-sm(x,.09,.18))
def env(w):
    return ENV[w][min(st.f,len(ENV[w])-1)]
def act(w,**k):
    """Pose with life: blink, breathing, lipsync, head accents."""
    p=dict(P=P,C=C,E=E,K=K)[w];e=env(w);t=st.t;s='PCEK'.index(w)
    if 'blink' not in k:k['blink']=blink(t,s)
    k['mouth']=max(k.get('mouth',0),e*.95);k['wide']=k.get('wide',1)+(.25*math.sin(t*13+s) if e>.08 else 0)
    h=V(k.get('head',(0,0,0)));k['head']=tuple(h+V((-.09*e+.02*n1(t,s),.05*n1(t*1.6,s+3)*(1+2*e),.05*n1(t*1.1,s+6))))
    k['brow']=k.get('brow',0)+.5*e;hp=V(k.get('hips',(0,0,0)));k['hips']=tuple(hp+V((0,0,.006*math.sin(t*3.3+s))))
    k['stretch']=k.get('stretch',1)*(1+.012*e)
    p.pose(**k);return p
def chest(p,k,w):
    """world -> chest-relative for a (loc,rot,hips,hrot,spine) dict"""
    k=dict(dict(loc=(0,0,0),rot=(0,0,0),hips=(0,0,0),hrot=(0,0,0),spine=(0,0,0)),**k);hz=p.c['leg']+.04
    m=Matrix.Translation(k['loc'])@Euler(k['rot']).to_matrix().to_4x4()@Matrix.Translation(V((k['hips'][0],k['hips'][1],hz+k['hips'][2])))@Euler(k['hrot']).to_matrix().to_4x4()@Euler(k['spine']).to_matrix().to_4x4()
    v=m.inverted()@V(w);return (v.x,v.y,v.z-.44*p.T/.56)
def dirE(d,up=(0,-1,0),roll=0):
    """euler so that fingers (-Z) point along d and palm(-Y) as close as possible to up"""
    z=-V(d).normalized();y=-V(up);y=(y-z*y.dot(z)).normalized();x=y.cross(z)
    return Matrix((x,y,z)).transposed().to_euler()
PALM=dirE((0,-.3,1),(0,-1,0));PALML=dirE((.15,-.3,1),(0,-1,0));PALMR=dirE((-.15,-.3,1),(0,-1,0))
def RX(e,w='r'):
    return e
def grip(p,b,pp,rot,side,z=-.15):
    """hand behind the phone, fingers up the back, peeking at the edge"""
    m=Euler(rot).to_matrix();L=-1 if side=='l' else 1;wx=L*-1  # phone local x is mirrored for its holder
    b[side+'h']=chest(p,b,V(pp)+m@V((wx*.112,.078,z)));f=m@V((-wx*.12,0,1));u=m@V((0,-1,0));r=Euler(b.get('rot',(0,0,0))).to_matrix().inverted()
    b[side+'hr']=dirE(tuple(r@f),tuple(r@u));b[side+'curl']=.1
def taps(p,b,tip,d=(-.5,-.5,.72)):
    """right hand: index fingertip at world tip"""
    r=Euler(b.get('rot',(0,0,0))).to_matrix().inverted();e=dirE(d,(0,-.8,-.5));b['rhr']=e;M3=e.to_matrix()
    b['rh']=tuple(V(chest(p,b,tip))-M3@V((.045,0,-.222)));b['rpoint']=1;b['rcurl']=.95
def phone(loc,rot=(0,0,math.pi),g=0): ph.root.location=loc;ph.root.rotation_euler=rot;ph.g.location=(0,0,0)
# ---- recurring staging
BX=-.2
def Psit(y=1.5,**k):
    [show(x,False) for l in P.legs for x in l[:3]]  # under the blanket
    b=dict(loc=(BX,y,0),hips=(0,0,.1),spine=(-.12,0,0),lf=(-.11,-.66,.86),rf=(.11,-.66,.86),lfr=(-.7,0,0),rfr=(-.7,0,0),knee=(0,-.2,1));b.update(k);return b
def Phold(y=1.5,pz=1.47,tilt=-.25,tap=None,**k):
    """P sits with the phone in front; tap=world fingertip for the right hand"""
    b=Psit(y,**k);pp=V((BX+.0,y-.48,pz));phone(pp,(tilt,0,math.pi))
    grip(P,b,pp,(tilt,0,math.pi),'l')
    if tap is None: grip(P,b,pp,(tilt,0,math.pi),'r')
    else: taps(P,b,V(tap))
    return b
def scr(x,y,pp=(BX,1.02,1.47),tilt=-.25):
    """world position of a pixel of the held phone"""
    l=V(((x/ui.W-.5)*.184,-.004,(.5-y/ui.H)*.404));return Matrix.Translation(pp)@Euler((tilt,0,math.pi)).to_matrix().to_4x4()@l
def lampA(k=1,scrn=14): A.lampL.data.energy=22*k;A.scr.data.energy=scrn;A.scr.location=(BX,.95,1.5)
EBX=.85
def Esleep(**k):
    b=dict(loc=(EBX,.18,.9),rot=(-math.pi/2,0,0),head=(.25,0,.0),lh=(-.3,.04,-.38),rh=(.3,.04,-.38),blink=1,lf=(-.12,.02,.07),rf=(.12,.02,.07),mouth=.1+.06*math.sin(st.t*2.4));b.update(k)
    R.duvet.scale=(1,1,1+.05*math.sin(st.t*2.4));R.duvet.location=(EBX,.78,.68);return b
def Esit(**k):
    b=dict(loc=(EBX,1.55,0),hips=(0,0,.14),lf=(-.11,-.66,.86),rf=(.11,-.66,.86),lfr=(-.7,0,0),rfr=(-.7,0,0),knee=(0,-.2,1),lh=(-.3,-.3,-.25),rh=(.3,-.3,-.25),lcurl=.8,rcurl=.8);b.update(k)
    R.duvet.scale=(1,1,1);R.duvet.location=(EBX,.62,.68);return b
def Ccrawl(out=1,**k):
    """prone, head to -Y, sliding out from under the foot of the bed"""
    y=-.12-.62*out;feet=y+1.42
    b=dict(loc=(EBX-.1,feet,.24),rot=(math.pi/2,0,0),head=(-1.32,0,0),lh=(-.36,-.22,.42),rh=(.36,-.22,.42),lhr=(math.pi-.2,0,0),rhr=(math.pi-.2,0,0),lcurl=.05,rcurl=.05,spine=(-.2,0,0),lfr=(.8,0,0),rfr=(.8,0,0),lf=(-.1,.05,.07),rf=(.1,.05,.07));b.update(k);return b
def Pcr(**k):
    """P standing at the foot of the bed, leaning down to the left"""
    b=dict(loc=(-.25,-.55,0),rot=(0,0,D(62)),hrot=(.38,0,0),hips=(0,.12,-.1),head=(.25,0,0),lh=(-.32,-.2,-.18),rh=(.3,-.25,-.1));b.update(k);return b
def doors(l,r):
    for (j,sx),a in zip(R.doors,(l,r)): j.rotation_euler=(0,0,sx*a)
def rlight(key=210,lamp=34,red=0,blue=0,hall=0,rim=110,kc=(.86,.8,1)):
    R.key.data.energy=key;R.lampL.data.energy=lamp;R.red.data.energy=red;R.blue.data.energy=blue;R.hall.data.energy=hall;R.rim.data.energy=rim;R.key.data.color=kc
def nphone(up=1,z=.645): phone((-.3,1.84,z),(-R90+.0,0,.3))
SH=[]
def shots(ids,*fs,until=None):
    t0=0 if ids[0]=='a1' else ST[ids[0]];SH.append([ids,t0,fs])
