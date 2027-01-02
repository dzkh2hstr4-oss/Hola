import bpy,math,random,sys
from mathutils import Vector
R=random.Random(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;col=sc.collection
def lin(h):
  h=h.lstrip('#');v=[int(h[i:i+2],16)/255 for i in(0,2,4)];return [x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in v]+[1]
MAT={}
def mat(name,c,rough=.6,metal=0,bump=0,bs=40,var=.0,vs=3,emit=0,coat=0,wave=None,trans=0):
  if name in MAT:return MAT[name]
  m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF')
  C=lin(c);b.inputs['Base Color'].default_value=C;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
  b.inputs['Coat Weight'].default_value=coat;b.inputs['Transmission Weight'].default_value=trans
  if emit:b.inputs['Emission Color'].default_value=C;b.inputs['Emission Strength'].default_value=emit
  tc=n.new('ShaderNodeTexCoord')
  if var:
    t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=vs;t.inputs['Detail'].default_value=6;l.new(tc.outputs['Object'],t.inputs['Vector'])
    if wave:
      mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=wave;l.new(tc.outputs['Object'],mp.inputs['Vector']);l.new(mp.outputs['Vector'],t.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7
    r.color_ramp.elements[0].color=[x*(1-var) for x in C[:3]]+[1];r.color_ramp.elements[1].color=[min(1,x*(1+var*.7)) for x in C[:3]]+[1]
    l.new(t.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color'])
  if bump:
    t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bs;t.inputs['Detail'].default_value=4;l.new(tc.outputs['Object'],t.inputs['Vector'])
    u=n.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02;l.new(t.outputs[0],u.inputs['Height']);l.new(u.outputs[0],b.inputs['Normal'])
  MAT[name]=m;return m
def obj(name,v,f,mats,mi=None,loc=(0,0,0),rot=(0,0,0),bev=0,seg=3,parent=None,smooth=True):
  me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);o=bpy.data.objects.new(name,me);col.objects.link(o)
  for m in(mats if isinstance(mats,list) else [mats]):me.materials.append(m)
  if mi:me.polygons.foreach_set('material_index',mi)
  o.location=loc;o.rotation_euler=rot;o.parent=parent
  if bev:
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.harden_normals=False
  if smooth and bev:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o.modifiers.new('w','WEIGHTED_NORMAL')
  me.update();return o
BF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def bv(x,y,z,sx,sy,sz):return [(x+a*sx/2,y+b*sy/2,z+c*sz/2) for c in(-1,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
def box(n,s,loc,m,bev=.02,rot=(0,0,0),p=None,seg=3):return obj(n,bv(0,0,0,*s),BF,m,None,loc,rot,bev,seg,p)
class Acc:
  def __init__(s):s.v=[];s.f=[];s.m=[]
  def b(s,x,y,z,a,b,c,m):
    k=len(s.v);s.v+=bv(x,y,z,a,b,c);s.f+=[tuple(i+k for i in q) for q in BF];s.m+=[m]*6
def sph(n,r,loc,m,sc_=(1,1,1),p=None,sub=4,rot=(0,0,0)):
  bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=32,ring_count=20,rotation=rot);o=bpy.context.object;o.name=n;o.scale=sc_;o.data.materials.append(m);bpy.ops.object.shade_smooth();o.parent=p;return o
def cyl(n,r,h,loc,m,rot=(0,0,0),p=None,v=32,bev=0,r2=None):
  bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r if r2 is None else r2,depth=h,location=loc,rotation=rot,vertices=v);o=bpy.context.object;o.data.materials.append(m);o.parent=p
  if bev:
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.limit_method='ANGLE'
  bpy.ops.object.shade_auto_smooth(angle=.7) if hasattr(bpy.ops.object,'shade_auto_smooth') else None
  return o
def tube(n,pts,r,m,p=None):
  c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
  for q,t in zip(s.bezier_points,pts):q.co=t;q.handle_left_type=q.handle_right_type='AUTO'
  o=bpy.data.objects.new(n,c);c.materials.append(m);col.objects.link(o);o.parent=p;return o
# ---------- materials
glass=mat('glass','#1f5fa8',.07,.0,coat=.6);glass2=mat('glass2','#5fa9ea',.1,.0,coat=.5);lit=mat('lit','#fff3d6',.4,emit=.25);curt=mat('curt','#e8f2fa',.5)
frame=mat('frame','#2b2c30',.4,.5);conc=mat('conc','#a9a39a',.85,0,.25,18,.14,1.3);steel=mat('steel','#8c9196',.32,.9,0);dark=mat('dark','#232529',.5,.3)
wood=mat('wood','#7a4a2c',.5,0,.15,30,.35,5,wave=(1,1,9));leaf=mat('leaf','#2f8a2c',.7,0,0,0,.35,6);leaf2=mat('leaf2','#58b038',.7,0,0,0,.3,6);bark=mat('bark','#5b4434',.9,0,.6,20,.2,6)
WALL=[mat('w1','#d06a38',.85,0,.25,22,.12,1.1),mat('w2','#edc88e',.85,0,.2,22,.10,1.1),mat('w3','#6fa5c9',.7,0,.15,22,.1,1),mat('w4','#e6e0d2',.75,0,.15,22,.08,1),mat('w5','#b5452f',.88,0,.3,22,.14,1.4),mat('w6','#35679a',.6,.1,.1,22,.1,1)]
def building(x,y,w,d,h,mi,rot=0,style=0,base=True):
  A=Acc();fh=3.1;nf=int(h/fh);bw=R.choice([1.7,2.0,2.3]);A.b(0,0,h/2,w-.5,d-.5,h,1)
  def face(n,wd,put):
    for f in range(nf):
      z=f*fh
      if f==0 and base:
        for i in range(n):
          u=-wd/2+(i+.5)*wd/n;put(u,1.45,wd/n-.25,2.5,2,.17)
        put(0,2.95,wd,.35,0,.34);continue
      put(0,z+.02,wd,.55 if style!=1 else .28,0,.28)
      for i in range(n):
        u=-wd/2+(i+.5)*wd/n;r=R.random();g=3 if r<.13 else 4 if r<.28 else 5 if r<.45 else 1
        ww=wd/n*(.66 if style==0 else .88);put(u,z+.28+(fh-.55)/2+.0,ww,fh-.6,g,.06)
        put(u,z+fh*.55,.05,fh-.6,2,.10);put(u,z+.5,ww+.1,.07,2,.2)
        if style==2 and i%2==0 and f%1==0:
          put(u,z+.25,wd/n*1.05,.14,0,1.0);put(u,z+.95,wd/n*1.0,.04,2,.98,1);
          for q in range(7):put(u-wd/n*.48+q*wd/n*.16,z+.62,.025,.66,2,.97,1)
      if style!=1:
        for i in range(n+1):put(-wd/2+i*wd/n,z+fh/2,wd/n*.34,fh,0,.24)
      else:
        for i in range(n+1):put(-wd/2+i*wd/n,z+fh/2,.09,fh,2,.16)
  def px(s):
    def p(u,z,a,c,m,dp,thin=0):
      dd=.03 if thin else dp;A.b(u,s*(d/2-.25+(dp-dd/2 if thin else dp/2)),z,a,dd,c,m)
    return p
  def py(s):
    def p(u,z,a,c,m,dp,thin=0):
      dd=.03 if thin else dp;A.b(s*(w/2-.25+(dp-dd/2 if thin else dp/2)),u,z,dd,a,c,m)
    return p
  for s in(-1,1):face(max(2,int(w/bw)),w,px(s));face(max(2,int(d/bw)),d,py(s))
  H=nf*fh;A.b(0,0,H+.3,w+.15,d+.15,.9,0);A.b(w*.15,0,H+1.6,w*.35,d*.35,2.2,0);A.b(-w*.25,d*.2,H+1.2,1.4,1.2,1.1,2);A.b(-w*.25,-d*.25,H+2.6,.08,.08,4,2)
  return obj('bld',A.v,A.f,[WALL[mi],glass,frame,lit,curt,glass2],A.m,(x,y,0),(0,0,rot),0,1,None,False)
def tower(x,y,r,h,mi):  # round tower: glass + slabs, believable version of the striped ones
  fh=3.3;n=int(h/fh);k=40;v=[];f=[];m=[]
  def ring(r0,z):
    s=len(v);v.extend((r0*math.cos(2*math.pi*i/k),r0*math.sin(2*math.pi*i/k),z) for i in range(k));return s
  def lat(a,b,mm):
    for i in range(k):
      j=(i+1)%k;f.append((a+i,a+j,b+j,b+i));m.append(mm if mm!=1 else R.choice([1,1,1,1,5,5,4,3]))
  for q in range(n):
    z=q*fh;t=1-.18*(q/n)**2;a=ring(r*t,z);b=ring(r*t+.35,z);c=ring(r*t+.35,z+.65);d=ring(r*t,z+.65);e=ring(r*t,z+fh)
    lat(a,b,0);lat(b,c,0);lat(c,d,0);lat(d,e,1)
  s=ring(r*.82,n*fh);f.append(tuple(s+i for i in range(k)));m.append(0)
  o=obj('tw',v,f,[WALL[mi],glass,frame,lit,curt,glass2],m,(x,y,0),smooth=False)
  A=Acc()
  for q in range(n):
    t=1-.18*(q/n)**2
    for i in range(k//2):
      a=4*math.pi*i/k;A.b(r*t*math.cos(a)*1.005,r*t*math.sin(a)*1.005,q*fh+fh/2,.12,.12,fh,0)
  obj('twf',A.v,A.f,frame,None,(x,y,0),smooth=False);cyl('roof',r*.5,2,(x,y,n*fh+1),WALL[mi]);cyl('ant',.08,7,(x,y,n*fh+5),steel);return o
def tree(x,y,s=1,rs=0):
  q=random.Random(rs);tube('tr',[(x,y,0),(x+.05*s,y,1.1*s),(x-.04*s,y+.05,2.1*s)],.085*s,bark)
  box('pl',(1.3*s,1.3*s,.42),(x,y,.21),conc,.03);A=[];V=[];F=[]
  for _ in range(int(3800)):
    c=q.choice([(0,0,2.7,.95),(.5,.2,2.35,.65),(-.5,-.1,2.4,.7),(.1,-.45,2.45,.6),(0,.3,3.2,.6)]);th=q.uniform(0,6.28);ph=math.acos(q.uniform(-1,1));r=c[3]*q.uniform(.72,1.02)
    p=Vector((c[0]+r*math.sin(ph)*math.cos(th),c[1]+r*math.sin(ph)*math.sin(th),c[2]+r*.85*math.cos(ph)))*s
    a=Vector((q.uniform(-1,1),q.uniform(-1,1),q.uniform(-1,1))).normalized();b=a.cross(Vector((q.uniform(-1,1),q.uniform(-1,1),q.uniform(-1,1)))).normalized();l=.11*s;k=len(V)
    V+=[p-a*l,p+b*l*.45,p+a*l,p-b*l*.45];F.append((k,k+1,k+2,k+3));A.append(0 if q.random()<.55 else 1)
  obj('lv',V,F,[leaf,leaf2],A,(x,y,0),smooth=False)
  for z in((0,0,2.7,.8),(.5,.2,2.35,.5),(-.5,-.1,2.4,.55),(0,.3,3.2,.45)):sph('core',z[3]*s,(x+z[0]*s,y+z[1]*s,z[2]*s),leaf)
def lamp(x,y,s=1):
  cyl('lb',.13,.5,(x,y,.25),dark,bev=.02);tube('lp',[(x,y,.3),(x,y,3.6),(x+.25*s,y,4.5),(x+1.1*s,y,4.75)],.05,dark);box('lh',(.75,.2,.07),(x+1.3*s,y,4.75),dark,.02);box('ll',(.6,.14,.02),(x+1.3*s,y,4.705),mat('led','#fff0d0',.4,emit=3),.0)
def bench(x,y,rot=0):
  e=bpy.data.objects.new('be',None);col.objects.link(e);e.location=(x,y,0);e.rotation_euler[2]=rot
  for i in range(5):box('s',(1.8,.085,.04),(0,-.2+i*.1,.46),wood,.008,p=e)
  for i in range(3):box('s',(1.8,.03,.085),(0,.27+i*.02,.62+i*.12),wood,.008,p=e)
  for sx in(-.7,.7):box('l',(.05,.5,.05),(sx,0,.42),dark,.01,p=e);box('l',(.05,.05,.44),(sx,-.2,.22),dark,.01,p=e);box('l',(.05,.05,.95),(sx,.26,.47),dark,.01,p=e)
def car(x,y,z,c,rot=0,s=1):
  e=bpy.data.objects.new('car',None);col.objects.link(e);e.location=(x,y,z);e.rotation_euler=(0,.03,rot);e.scale=(s,)*3
  p=mat('p'+c,c,.28,.2,coat=1);box('b',(4,1.75,.62),(0,0,.1),p,.16,p=e,seg=5);obj('cab',[(-1.25,-.78,.4),(1.0,-.78,.4),(1.0,.78,.4),(-1.25,.78,.4),(-.85,-.62,1.0),(.35,-.62,1.0),(.35,.62,1.0),(-.85,.62,1.0)],BF,glass,bev=.07,parent=e);box('rf',(1.25,1.28,.07),(-.25,0,1.02),p,.03,p=e)
  box('bp',(.12,1.7,.2),(2.0,0,-.08),steel,.04,p=e);box('bp',(.12,1.7,.2),(-2.0,0,-.08),steel,.04,p=e)
  for sy in(-.58,.58):sph('hl',.15,(1.97,sy,.17),mat('hl','#fff6e0',.2,emit=4),(.4,1,1),e);box('tl',(.05,.32,.12),(-2.01,sy,.18),mat('tl','#c01818',.3,emit=2),.01,p=e)
  for sx in(-1.3,1.3):
    for sy in(-.72,.72):cyl('th',.3,.22,(sx,sy,-.3),dark,p=e,bev=.03);cyl('tg',.22,.03,(sx,sy,-.42),mat('th','#7fdcff',.3,emit=7),p=e)

def empty(n,loc=(0,0,0),p=None,rot=(0,0,0)):
  e=bpy.data.objects.new(n,None);col.objects.link(e);e.location=loc;e.rotation_euler=rot;e.parent=p;return e
def fabric(n,c1,c2=None,sc=1,ax=2,den=False):
  m=mat(n,c1,.92,0,.5,260 if not den else 420,.12,8)
  if c2:
    nt=m.node_tree;b=nt.nodes['Principled BSDF'];tc=nt.nodes.new('ShaderNodeTexCoord');s=nt.nodes.new('ShaderNodeSeparateXYZ');mm=nt.nodes.new('ShaderNodeMath');mm.operation='MULTIPLY';mm.inputs[1].default_value=sc
    fr=nt.nodes.new('ShaderNodeMath');fr.operation='FRACT';r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';r.color_ramp.elements[0].color=lin(c1);r.color_ramp.elements[1].position=.5;r.color_ramp.elements[1].color=lin(c2)
    l=nt.links;l.new(tc.outputs['Object'],s.inputs[0]);l.new(s.outputs[ax],mm.inputs[0]);l.new(mm.outputs[0],fr.inputs[0]);l.new(fr.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color'])
  return m
skin=mat('skin','#c98a62',.55,0,.04,90,.05,4);skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.12;skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.05,.02,.01)
hair=mat('hair','#9a4a1f',.55,0,.4,30,.3,4,wave=(14,14,2));shirt=fabric('shirt','#2f8f80','#dcd5c4',9);den=fabric('den','#34508a',den=True);black=mat('blk','#14100f',.25,coat=1);white=mat('wht','#e9e4da',.5);yel=mat('yel','#d9a62b',.5);red=mat('rd','#b53a34',.7,0,.2,80);brass=mat('brass','#b8893a',.3,.9)
# ---------- robots: painted metal, seams, wear
def robot(x,y,c,rot,s=1):
  e=bpy.data.objects.new('rb',None);col.objects.link(e);e.location=(x,y,0);e.rotation_euler[2]=rot;e.scale=(s,)*3
  p=mat('r'+c,c,.36,.35,.05,8,.16,2.4,coat=.6);rb=mat('rub','#1d1d20',.8,0,.3,60)
  sph('wh',.3,(0,0,.3),rb,(1,1,1),e);cyl('hub',.315,.07,(0,0,.3),steel,(0,math.pi/2,0),e,bev=.01);box('ax',(.5,.34,.1),(0,0,.58),dark,.03,p=e)
  box('bd',(.82,.58,.86),(0,0,1.08),p,.1,p=e,seg=6);box('seam',(.83,.59,.012),(0,0,1.28),dark,.0,p=e);box('pan',(.46,.02,.3),(0,-.29,1.02),mat('pan','#3a3d42',.4,.7),.02,p=e)
  for i in range(5):box('vn',(.34,.02,.016),(0,-.302,.92+i*.05),dark,.004,p=e)
  for sx in(-.33,.33):
    for z in(.76,1.4):cyl('sc',.018,.01,(sx,-.292,z),steel,(math.pi/2,0,0),e,12)
  cyl('nk',.11,.16,(0,0,1.57),rb,p=e);
  for z in(1.53,1.57,1.61):cyl('nr',.125,.018,(0,0,z),steel,p=e,bev=.004)
  box('hd',(.72,.54,.5),(0,0,1.9),p,.13,p=e,seg=6);box('vs',(.56,.05,.25),(0,-.262,1.91),black,.055,p=e,seg=5)
  for sx in(-.12,.12):sph('ey',.055,(sx,-.285,1.91),mat('eye','#63e0e8',.3,emit=5),(1,.25,1.2),e)
  cyl('an',.012,.26,(.2,0,2.26),steel,p=e);sph('ab',.035,(.2,0,2.4),mat('ab','#d23b2f',.3,emit=1.5),p=e)
  for sx in(-1,1):
    sph('so',.13,(sx*.45,0,1.34),steel,p=e);tube('ar',[(sx*.5,0,1.32),(sx*.6,-.03,1.02),(sx*.56,-.16,.76)],.055,rb,e);box('gr',(.13,.14,.14),(sx*.55,-.19,.7),p,.035,p=e)
PEOPLE=[];SKYM=[]
# ---- smooth characters: lofted superellipse bodies, drawn anime eyes
def loft(n,rings,m,p=None,ex=2.6,k=36,loc=(0,0,0),rot=(0,0,0),ax='z',stripe=None,sub=1):
  """rings: (pos, a, b, offx, offy)"""
  v=[];f=[]
  for R_ in rings:
    z,a,b=R_[:3];ox,oy=(tuple(R_[3:5])+(0,0))[:2]
    for i in range(k):
      t=2*math.pi*i/k;c,s=math.cos(t),math.sin(t);x=ox+a*math.copysign(abs(c)**(2/ex),c);y=oy+b*math.copysign(abs(s)**(2/ex),s)
      v.append((x,y,z) if ax=='z' else (x,z,y))
  for r in range(len(rings)-1):
    for i in range(k):
      j=(i+1)%k;q=(r*k+i,r*k+j,(r+1)*k+j,(r+1)*k+i);f.append(q if ax=='z' else q[::-1])
  a=tuple(range(k))[::-1];b=tuple((len(rings)-1)*k+i for i in range(k));f+=[a,b] if ax=='z' else [a[::-1],b[::-1]]
  o=obj(n,v,f,m,None,loc,rot,parent=p,smooth=False);o.data.polygons.foreach_set('use_smooth',[True]*len(f))
  if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
  return o
def dome(z0,z1,prof,n=9):return [(z0+(z1-z0)*i/(n-1),)+prof(i/(n-1)) for i in range(n)]
# ---- the original blocky character, same design, better materials and detail
HEX=2.0
def hab(z):
  u=min(1,max(0,z/.35));e=(1-abs(2*u-1)**5.5)**(1/2.2) if 0<u<1 else 0
  return .172*e,.168*e
def hy(x,z,off=0):
  a,b=hab(z);return -(b*max(0,1-min(1,abs(x)/max(a,1e-4))**HEX)**(1/HEX)+off)
def decal(n,cx,cz,rx,rz,m,off,p,ex=2,org=None):
  v=[];f=[];k=36;org=org or (cx,cz)
  for r in range(5):
    for i in range(k):
      t=2*math.pi*i/k;c,s=math.cos(t),math.sin(t);q=r/4;x=cx+rx*q*math.copysign(abs(c)**(2/ex),c);z=cz+rz*q*math.copysign(abs(s)**(2/ex),s);v.append((x-org[0],hy(x,z,off),z-org[1]))
  for r in range(4):
    for i in range(k):j=(i+1)%k;f.append((r*k+i,(r+1)*k+i,(r+1)*k+j,r*k+j)[::-1])
  o=obj(n,v,f,m,None,(0,0,0),parent=p,smooth=False);o.data.polygons.foreach_set('use_smooth',[True]*len(f));return o
def stroke(n,pts,ws,m,off,p,org=(0,0),N=24):
  # smooth tapered brush stroke laid on the face
  from mathutils import geometry
  a,b,c,d=[Vector((q[0],q[1],0)) for q in pts];P=geometry.interpolate_bezier(a,b,c,d,N);v=[];f=[]
  for i,q in enumerate(P):
    t=(P[min(i+1,N-1)]-P[max(i-1,0)]).normalized();nn=Vector((-t.y,t.x,0));u=i/(N-1);w=ls3(ws,u)
    for s in(-1,-.33,.33,1):
      z=q+nn*w*s;v.append((z.x-org[0],hy(z.x,z.y,off+.0045*(1-s*s)),z.y-org[1]))
  for i in range(N-1):
    for s in range(3):k=i*4+s;f.append((k,k+1,k+5,k+4))
  o=obj(n,v,f,m,None,(0,0,0),parent=p,smooth=False);o.data.polygons.foreach_set('use_smooth',[True]*len(f));return o
def ls3(w,u):return w[0]+(w[1]-w[0])*u*2 if u<.5 else w[1]+(w[2]-w[1])*(u*2-1)
def lock(pts,rad,m,p,flat=.6):
  c=bpy.data.curves.new('lk','CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=5;c.resolution_u=8;s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1);c.use_fill_caps=True
  for q,t,r in zip(s.bezier_points,pts,rad):q.co=t;q.radius=r;q.handle_left_type=q.handle_right_type='AUTO'
  c.materials.append(m);o=bpy.data.objects.new('lk',c);col.objects.link(o);o.parent=p;return o
def tor(z):
  T=[(.50,.185,.118),(.56,.198,.126),(.66,.196,.124),(.78,.212,.132),(.88,.226,.138),(.94,.216,.132),(.985,.17,.11),(1.01,.10,.085)]
  for a,b in zip(T,T[1:]):
    if a[0]<=z<=b[0]:u=(z-a[0])/(b[0]-a[0]);return a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u
  return T[-1][1:]
def tpatch(n,x0,x1,z0,z1,m,p,off=.01,th=.01,back=False,rnd=.0):
  v=[];f=[];A=12;B=12;s=1 if back else -1
  for j in range(B+1):
    for i in range(A+1):
      u,w=i/A,j/B;x=x0+(x1-x0)*u;z=z0+(z1-z0)*w
      if rnd:
        dx=min(u,1-u)*abs(x1-x0);dz=min(w,1-w)*abs(z1-z0)
        if dx<rnd and dz<rnd:
          cx=(x0+rnd if u<.5 else x1-rnd);cz=(z0+rnd if w<.5 else z1-rnd);d=max(abs(x-cx),abs(z-cz));h=math.hypot(x-cx,z-cz)
          if h>1e-6:x=cx+(x-cx)*d/h;z=cz+(z-cz)*d/h
      a,b=tor(z);y=s*(b*max(0,1-min(1,abs(x)/a)**2.8)**(1/2.8)+off);v.append((x,y,z))
  for j in range(B):
    for i in range(A):k=j*(A+1)+i;q=(k,k+1,k+A+2,k+A+1);f.append(q if not back else q[::-1])
  o=obj(n,v,f,m,None,parent=p,smooth=False);o.data.polygons.foreach_set('use_smooth',[True]*len(f));q=o.modifiers.new('s','SOLIDIFY');q.thickness=th;q.offset=-1;q=o.modifiers.new('b','BEVEL');q.width=th*.45;q.segments=3;q.limit_method='ANGLE';q.angle_limit=1;return o
def cloth(n,c,kind):
  if n in MAT:return MAT[n]
  m=mat(n,c,.9);nt=m.node_tree;l=nt.links;n_=nt.nodes;b=n_['Principled BSDF'];tc=n_.new('ShaderNodeTexCoord');P=tc.outputs['Object']
  def math_(op,a,b_=None):
    q=n_.new('ShaderNodeMath');q.operation=op
    for i,x in enumerate((a,b_)):
      if x is None:continue
      if isinstance(x,(int,float)):q.inputs[i].default_value=x
      else:l.new(x,q.inputs[i])
    return q.outputs[0]
  s=n_.new('ShaderNodeSeparateXYZ');l.new(P,s.inputs[0]);X,Y,Z=s.outputs
  weave=math_('MULTIPLY',math_('SINE',math_('MULTIPLY',math_('ADD',X,Y),900)),math_('SINE',math_('MULTIPLY',Z,900)))
  mp=n_.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(26,26,3.2) if kind=='den' else (9,9,16);l.new(P,mp.inputs[0]);ns=n_.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1;ns.inputs['Detail'].default_value=3;l.new(mp.outputs[0],ns.inputs['Vector'])
  h=math_('ADD',math_('MULTIPLY',ns.outputs[0],1.0),math_('MULTIPLY',weave,.05));u=n_.new('ShaderNodeBump');u.inputs['Strength'].default_value=.75 if kind=='den' else .45;u.inputs['Distance'].default_value=.014;l.new(h,u.inputs['Height']);l.new(u.outputs[0],b.inputs['Normal'])
  C=lin(c);mx=n_.new('ShaderNodeMixRGB');mx.inputs[1].default_value=[v*(.66 if kind=='den' else .9) for v in C[:3]]+[1];mx.inputs[2].default_value=[min(1,v*(1.3 if kind=='den' else 1.08)) for v in C[:3]]+[1];r=n_.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.34;r.color_ramp.elements[1].position=.66;l.new(ns.outputs[0],r.inputs[0]);l.new(r.outputs[0],mx.inputs[0]);out=mx.outputs[0]
  if kind in('stripe','check'):
    f=math_('FRACT',math_('ADD',math_('MULTIPLY',Z,12 if kind=='stripe' else 13),.25));k=math_('GREATER_THAN',f,.52)
    if kind=='check':k=math_('MULTIPLY',k,math_('LESS_THAN',math_('MINIMUM',math_('ABSOLUTE',X),math_('ABSOLUTE',Y)),.058))
    m2=n_.new('ShaderNodeMixRGB');m2.inputs[2].default_value=lin('#f2e9d8');l.new(k,m2.inputs[0]);l.new(out,m2.inputs[1]);out=m2.outputs[0]
  l.new(out,b.inputs['Base Color']);return m
SK=mat('skinS','#dd9468',.5,0,.02,60,.03,3);SK.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.12
def kid(kind='boy',loc=(0,0,0),rot=0,simple=None):
  K=empty('K',loc,None,(0,0,rot));G={'root':K};B=empty('body',(0,0,0),K);G['body']=B;bo=kind=='boy';full=not simple
  if simple:top=arm=mat('ts'+simple[0],simple[0],.85,0,.25,200);bot=mat('bs'+simple[1],simple[1],.85);hr=mat('hs'+simple[2],simple[2],.5);SKN=mat('sk'+simple[3],simple[3],.5)
  elif bo:top=cloth('shT','#1f9c86','stripe');arm=cloth('shA','#1f9c86','check');bot=cloth('denB','#294c92','den');hr=mat('hairS','#c9601f',.5,0,.5,11,.25,5,wave=(9,9,1.5));SKN=SK
  else:top=arm=cloth('grT','#1f8a3c','plain');bot=cloth('jeB','#2b4f9a','den');hr=mat('hair2S','#4a2b1a',.5,0,.5,11,.2,5,wave=(9,9,1.5));SKN=SK
  hem=mat('hemS','#7f9fd8',.85,0,.3,300);teal=mat('tqS','#22a08c',.55);yl=mat('ylS','#f2c12e',.5,0,.08,60,coat=.2);ink=mat('ink','#1a1013',.45);stitch=mat('stc','#c98a35',.7)
  for sx,n in((-.117,'legR'),(.117,'legL')):
    l=empty(n,(sx,0,.53),B);G[n]=l;s=1 if sx>0 else -1
    box('leg',(.226,.232,.50),(0,0,-.20),bot,.022,p=l,seg=4)
    if bo and full:
      box('cf',(.238,.244,.035),(0,0,-.432),hem,.012,p=l);box('sm',(.004,.004,.42),(s*.106,-.114,-.2),stitch,0,p=l)
      if s>0:box('pt',(.085,.012,.082),(.02,-.118,-.235),yl,.005,(0,.1,0),l);box('pt2',(.064,.012,.045),(.023,-.122,-.248),red,.004,(0,.1,0),l)
      box('so',(.25,.35,.022),(0,-.04,-.516),white,.009,p=l);box('so2',(.246,.346,.018),(0,-.04,-.497),teal,.007,p=l);box('sh',(.234,.325,.05),(0,-.036,-.466),yl,.02,p=l,seg=4);box('sh2',(.226,.20,.045),(0,.015,-.442),yl,.02,p=l);box('tg',(.13,.1,.03),(0,-.115,-.433),white,.012,(.25,0,0),l)
      for q in range(2):box('lc',(.11,.012,.01),(0,-.10-.035*q,-.416-.009*q),teal,.004,p=l)
      for q in(-1,1):box('rs',(.006,.07,.022),(q*.118,-.06,-.462),red,.003,(.5,0,0),l)
    else:box('so',(.236,.242,.04),(0,0,-.50),yl if full else dark,.012,p=l)
  box('tor',(.462,.25,.47),(0,0,.755),top,.024,p=B,seg=4)
  if bo and full:
    box('pan',(.474,.262,.175),(0,0,.60),bot,.02,p=B);box('wb',(.478,.266,.022),(0,0,.688),hem,.007,p=B);box('bib',(.285,.022,.22),(0,-.131,.795),bot,.009,p=B);box('bt',(.29,.026,.02),(0,-.132,.902),hem,.007,p=B)
    box('pk',(.17,.018,.1),(0,-.145,.775),bot,.008,p=B);box('pkl',(.174,.021,.014),(0,-.146,.824),hem,.005,p=B);cyl('pen',.0095,.1,(.02,-.157,.815),yl,(0,.08,0),B,8);cyl('pet',.0095,.02,(.0155,-.157,.755),mat('woodp','#e8c392'),(math.pi,.08,0),B,8,0,.002)
    for sx in(-.112,.112):
      box('st',(.052,.016,.12),(sx,-.131,.945),bot,.006,p=B);box('s2',(.052,.262,.016),(sx,0,.995),bot,.006,p=B);box('s3',(.052,.016,.33),(sx,.131,.84),bot,.006,p=B);cyl('btn',.021,.016,(sx,-.145,.888),brass,(math.pi/2,0,0),B,bev=.004)
    box('bag',(.36,.13,.34),(0,.2,.83),red,.045,p=B,seg=4);box('bg2',(.27,.05,.17),(0,.275,.76),mat('bagd','#3a2024',.7),.02,p=B)
    for sx,m in((-.165,black),(.165,red)):tube('bs',[(sx,.15,.96),(sx,.08,1.025),(sx,-.02,1.022)],.022,m,B)
  elif full:
    for sx in(-.05,.05):box('hs',(.022,.016,.13),(sx,-.13,.90),white,.006,p=B)
    box('hs',(.11,.016,.022),(0,-.132,.865),white,.006,p=B);box('hem',(.47,.258,.035),(0,0,.54),cloth('grD','#187030','plain'),.01,p=B)
  for sx,n in((-1,'armR'),(1,'armL')):
    a=empty(n,(sx*.338,0,.93),B);e=empty(n+'e',(0,0,-.17),a);G[n]=a;G[n+'e']=e
    box('ua',(.20,.215,.245),(0,0,-.062),arm,.024,p=a,seg=4);box('fa',(.196,.21,.19),(0,0,-.055),arm,.022,p=e,seg=4)
    if bo and full:box('wr',(.206,.22,.022),(0,0,-.148),yl,.008,p=e)
    box('hn',(.182,.196,.11),(0,0,-.205),SKN,.026,p=e,seg=4)
  H=empty('head',(0,-.005,1.022),B);G['head']=H
  zz=[.35*(.5-.5*math.cos(math.pi*i/20)) for i in range(1,20)];loft('hd',[(z,)+hab(z) for z in zz],SKN,H,2,k=48)
  O=empty('open',(0,0,.19),H);C=empty('closed',(0,0,0),H);G['open']=O;G['closed']=C;gl=mat('glS','#ffffff',.2,emit=1.1);eye=mat('eyeB','#120c0c',.18,coat=1)
  for sx in(-.064,.064):
    s=1 if sx>0 else -1;g=(0,.19)
    decal('e0',sx,.19,.0205,.0285,eye,.002,O,2.1,g);decal('e5',sx+.006,.203,.0068,.0085,gl,.0032,O,2,g);decal('e6',sx-.007,.177,.003,.0035,gl,.0032,O,2,g)
    stroke('cl',[(sx-.027,.19),(sx-.014,.181),(sx+.014,.181),(sx+.027,.19)],(.002,.0036,.002),ink,.002,C)
    b=empty('brow'+('L' if s>0 else 'R'),(sx,0,.243),H);G['brow'+('L' if s>0 else 'R')]=b;stroke('br',[(sx-.03,.243),(sx-.01,.249),(sx+.01,.249),(sx+.03,.243)],(.003,.0042,.003),ink,.002,b,(sx,.243))
    decal('bl',sx+s*.03,.135,.021,.011,mat('blush','#e27a5c',.6),.0008,H)
  M={}
  def mg(k_):e=empty('m'+k_,(0,0,0),H);M[k_]=e;return e
  stroke('mo',[(-.056,.112),(-.025,.090),(.028,.090),(.058,.118)],(.002,.0042,.0022),ink,.002,mg('smile'));stroke('mo',[(-.036,.092),(-.014,.108),(.014,.108),(.036,.092)],(.002,.0042,.002),ink,.002,mg('sad'))
  e=mg('open');decal('m1',0,.092,.027,.027,ink,.002,e,org=(0,0));decal('m2',0,.083,.018,.013,mat('mi','#c2453f',.5),.003,e,org=(0,0));G['mouths']=M
  q=random.Random(3)
  if bo:
    box('hr',(.39,.375,.085),(0,.008,.348),hr,.03,p=H,seg=4);box('hb',(.385,.07,.26),(0,.158,.25),hr,.022,p=H)
    for sx in(-.183,.183):box('hs',(.04,.20,.13),(sx,.085,.275),hr,.016,p=H);box('hs2',(.036,.09,.07),(sx,-.09,.30),hr,.015,p=H)
    for i in range(7):box('fr',(.062,.042,.066+.012*(i%2)),(-.165+i*.055,-.172-.006*(i%2),.315),hr,.014,(.10,q.uniform(-.12,.12),q.uniform(-.06,.06)),H)
    if full:
      for i in range(13):x,y=q.uniform(-.15,.15),q.uniform(-.13,.13);cyl('sp',.03,.085,(x,y,.405),hr,(q.uniform(-.5,.2),q.uniform(-.4,.5),0),H,6,0,.003)
      for i in range(6):box('ch',(.11,.12,.03),(q.uniform(-.11,.11),q.uniform(-.1,.1),.393),hr,.012,(q.uniform(-.1,.1),q.uniform(-.12,.12),q.uniform(0,3)),H)
  else:
    cp=mat('capS','#d2232c',.5,0,.12,260,.04,6,coat=.2);box('cp',(.40,.385,.145),(0,.01,.375),cp,.055,p=H,seg=6);box('cs',(.404,.389,.018),(0,.01,.312),mat('capD','#9c1a22',.6),.008,p=H)
    box('bm',(.37,.19,.03),(0,-.255,.318),cp,.013,(.08,0,0),H,seg=4);cyl('bg',.055,.012,(0,-.186,.385),white,(math.pi/2,0,0),H,40,.004);sph('bt',.018,(0,.01,.45),cp,(1,1,.5),H)
    box('hb',(.36,.05,.17),(0,.165,.235),hr,.018,p=H)
    for sx in(-.18,.18):box('hs',(.034,.14,.15),(sx,.09,.24),hr,.013,p=H)
  S=empty('snow',(0,0,0),H);G['snow']=S;sn=snowmat()
  if full:
    me=bpy.data.metaballs.new('mb');me.resolution=me.render_resolution=.022;me.threshold=.3;mo=bpy.data.objects.new('sn'+kind+'_',me);col.objects.link(mo);me.materials.append(sn)
    for i in range(20):
      a=i*2.4;r=.165*math.sqrt(i/20);el=me.elements.new();el.co=(r*math.cos(a)*1.0,r*math.sin(a)*.9,.425-.5*r*r);el.radius=q.uniform(.07,.095)
    bpy.context.view_layer.update();mm=bpy.data.meshes.new_from_object(mo.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(mo);o=bpy.data.objects.new('sncap',mm);col.objects.link(o);o.parent=S;mm.polygons.foreach_set('use_smooth',[True]*len(mm.polygons))
    if not mm.materials:mm.materials.append(sn)
    cyl('ic',.011,.06,(.004,hy(0,.13)-.008,.118),icemat(),(math.pi,0,0),S,12,0,.002)
  return G
def face(G,m='smile',bz=0,br=0):
  for k_,e in G['mouths'].items():
    for o in e.children:o.hide_render=k_!=m
  for s,n in((1,'browL'),(-1,'browR')):G[n].rotation_euler[1]=-s*br;G[n].location[2]=.243+bz
def build_city():
  global L,A,PV
  # ---------- ground: real paving with joints
  A=Acc();S=1.2
  for i in range(-14,15):
    for j in range(-8,48):
      if abs(j)<48:A.b(i*S,j*S,-.06+R.uniform(-.004,.004),S-.022,S-.022,.12,R.choice([0,0,0,1,1,2]))
  PV=[mat('pv%d'%k,c,.55+.05*k,0,.35,14,.22,1.6) for k,c in enumerate(['#b9b2ad','#a8a19e','#c6c0ba'])]
  obj('pave',A.v,A.f,PV,A.m,bev=.008,seg=2);box('grd',(400,400,.1),(0,150,-.13),mat('grout','#3b3a3b',.95),0)
  for sx in(-3.45,3.45):
    for j in range(30):box('gut',(.28,1.18,.03),(sx,-2+j*1.2,.0),steel if j%5==0 else dark,.004)
  # ---------- city
  L=[(-15,12,11,11,26,0,2),(-15.5,25,12,12,40,3,1),(-15,39,11,12,31,4,0),(-15,54,12,14,52,2,1),(14.5,13,10,12,34,1,0),(15.5,27,12,12,24,4,2),(15,41,11,12,46,5,1),(15,56,11,14,36,0,0),(-27,70,14,14,60,1,0),(26,74,14,14,58,3,1),(-9,98,15,12,48,5,1),(10,104,15,12,62,1,0),(-32,45,14,14,64,2,1),(33,42,14,14,68,3,0)]
  L=[(x+(3.2 if x>0 else -3.2)*(1 if abs(x)>12 else 0),y,w,d,h*(.55 if x>0 and y<50 else .62 if y<50 else .8),m,s) for x,y,w,d,h,m,s in L]
  for x,y,w,d,h,m,s in L:building(x,y,w,d,h,m,0,s)
  tower(-5,128,8,86,3);tower(13,82,5.5,66,0);tower(-15,86,6,70,1);tower(28,120,9,95,2)
  # skybridge + awnings
  box('sb',(26,2.6,2.4),(0,47,14.5),glass2,.05);box('sb2',(26,2.9,.35),(0,47,13.2),WALL[3],.04);box('sb3',(26,2.9,.3),(0,47,15.8),WALL[3],.04)
  for x,y,c in((-12.2,9,'#a33a2c'),(-12.2,14,'#2f5d57'),(12.4,10,'#c9922e'),(12.4,16,'#35507a')):box('aw',(1.5,3.6,.08),(x,y,2.95),mat('a'+c,c,.8,0,.1,60),.02,(0,.28 if x<0 else -.28,0))
  for x,y,s,r in((-5.6,6.5,1.25,1),(5.7,8.5,1.3,2),(-5.6,13.5,1.35,3),(5.7,16,1.3,4),(-5.6,21,1.3,5),(5.7,24,1.4,6),(-5.6,30,1.3,7),(5.7,33,1.3,8)):tree(x,y,s,r)
  for x,y,s in((-4.2,9.8,1),(4.2,12,-1),(-4.2,19,1),(4.2,22,-1),(-4.2,29,1),(4.2,33,-1)):lamp(x,y,s)
  bench(-4.7,4.2,math.pi/2);bench(4.8,5.4,-math.pi/2);bench(4.8,13.5,-math.pi/2)
  cyl('bin',.24,.8,(-3.9,6.0,.4),dark,bev=.03);cyl('bin',.26,.06,(-3.9,6.0,.83),steel,bev=.02)
  car(-1.6,17,8.2,'#b23a2e',-1.45,1);car(2.2,27,10.6,'#3f7f8c',1.5,1);car(-3,36,13,'#c78b2b',-1.6,1);car(3.6,48,15.5,'#4f5b6b',1.55,1);car(-1,62,19,'#8d9a4a',-1.5,1)
  # ---------- background people give scale and life
  for i,(x,y,c,r) in enumerate([(-2.6,9,'#4f86c6',.4),(2.4,11.5,'#d2564a',3.3),(-1.2,16,'#8fae4b',.1),(1.3,20,'#e0b04f',3),(3.1,17,'#7a62b8',2.8),(-3.2,22,'#d0679a',0),(.2,29,'#3fa59a',3.1)]):
    g=kid('boy',(x,y,0),r,(c,['#2c3350','#3a2f45'][i%2],['#2a1a14','#8a4a20','#d2a24c'][i%3],['#e3a57c','#9a6242','#f0c19a'][i%3]));g['root'].scale=(1.3,1.3,1.3);p=i*1.3;PEOPLE.append((g,x,y,r,i))
def build_sky():
  global su,so,bg,ao,ar
  # ---------- sky, sun, haze
  w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=n['Background']
  tc=n.new('ShaderNodeTexCoord');sx=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sx.inputs[0]);r=n.new('ShaderNodeValToRGB');E=r.color_ramp.elements;E[0].color=lin('#d4eefc');E[0].position=.0;E[1].color=lin('#1560cf');E[1].position=.75
  e=E.new(.16);e.color=lin('#9fd2f7');e=E.new(.38);e.color=lin('#3d8fe8');l.new(sx.outputs[2],r.inputs[0])
  mp=n.new('ShaderNodeMapping');SKYM.append(mp);mp.inputs['Scale'].default_value=(1.5,1.5,4.2);l.new(tc.outputs['Generated'],mp.inputs[0]);ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.9;ns.inputs['Detail'].default_value=9;ns.inputs['Roughness'].default_value=.56;l.new(mp.outputs[0],ns.inputs['Vector'])
  cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.50;cr.color_ramp.elements[1].position=.68;l.new(ns.outputs[0],cr.inputs[0]);mx=n.new('ShaderNodeMixRGB');mx.inputs[2].default_value=lin('#ffffff');l.new(cr.outputs[0],mx.inputs[0]);l.new(r.outputs[0],mx.inputs[1]);l.new(mx.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.85
  su=bpy.data.lights.new('sun','SUN');su.energy=5.2;su.angle=.012;su.color=(1,.84,.64);so=bpy.data.objects.new('sun',su);col.objects.link(so);so.rotation_euler=(math.radians(52),0,math.radians(33))
  ar=bpy.data.lights.new('fill','AREA');ar.energy=45;ar.size=3;ar.color=(.9,.94,1);ao=bpy.data.objects.new('fill',ar);col.objects.link(ao);ao.location=(1.6,-3.5,2.4);ao.rotation_euler=(math.radians(62),0,math.radians(22))
def snowmat():
  m=mat('snow','#e6eff5',.75,0,.6,35);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.25;b.inputs['Subsurface Radius'].default_value=(.03,.05,.07);return m
def icemat():return mat('ice','#bfe3f2',.12,0,0,coat=.8)
def frostlumps(p,seed=1,n=150,big=1):
  q=random.Random(seed);sn=snowmat()
  import bmesh
  bm=bmesh.new()
  for i in range(n):
    u=q.random()*4;k=int(u);f=u-k;X0,Z0,X1,Z1=-.375,.945,.375,1.83
    x,z=[(X0+(X1-X0)*f,Z0),(X1,Z0+(Z1-Z0)*f),(X1-(X1-X0)*f,Z1),(X0,Z1-(Z1-Z0)*f)][k]
    r=q.uniform(.04,.085)*big;a=bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r)
    for v in a['verts']:
      v.co*=1;v.co=Vector((v.co.x*1.25,v.co.y*.75,v.co.z))+Vector((x+q.uniform(-.05,.05),q.uniform(-.03,.01),z+q.uniform(-.045,.045)))
  me=bpy.data.meshes.new('fl');bm.to_mesh(me);o=bpy.data.objects.new('fl',me);col.objects.link(o);rm=o.modifiers.new('r','REMESH');rm.mode='VOXEL';rm.voxel_size=.011;rm.use_smooth_shade=True;cs=o.modifiers.new('c','SMOOTH');cs.factor=.5;cs.iterations=9;me.materials.append(sn);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o.parent=p
  e=empty('icic',(0,0,0),p)
  for i in range(8):cyl('ici',q.uniform(.012,.022),q.uniform(.07,.2),(-.3+i*.085,-.075,1.72),icemat(),(math.pi,0,0),e,12,0,.002)
  return o,e
def freezer(loc=(0,0,0),rot=0,old=False):
  F=empty('F',loc,None,(0,0,rot));en=mat('enam'+('o' if old else ''),'#8f8c80' if old else '#e4dccb',.55 if old else .22,0,.25 if old else .03,16 if old else 6,.35 if old else .03,2.2,coat=0 if old else 1)
  inn=mat('inn','#b9d9e0',.35,0,.05,8);ch=mat('chrome','#c9cdd0',.15,1) if not old else mat('rust','#7d5a41',.7,.4,.4,40,.4,6)
  W2,D2,H2=.98,.84,1.98
  box('bk',(W2,.07,H2),(0,D2/2-.035,H2/2+.09),en,.05,p=F);box('tp',(W2,D2-.09,.1),(0,-.02,H2+.04),en,.045,p=F,seg=5);box('bt',(W2,D2-.09,.14),(0,-.02,.16),en,.03,p=F)
  for sx in(-1,1):box('sd',(.085,D2-.09,H2),(sx*(W2/2-.042),-.02,H2/2+.09),en,.035,p=F,seg=4);box('in',(.01,.66,1.72),(sx*.402,0,1.1),inn,.0,p=F);[box('rl',(.03,.5,.02),(sx*.39,.02,z),inn,.006,p=F) for z in(.55,.9,1.25,1.6)]
  box('ib',(.8,.01,1.72),(0,.345,1.1),inn,0,p=F);box('fl',(.8,.66,.02),(0,0,.24),inn,0,p=F);box('kg',(.86,.03,.09),(0,-.38,.075),dark,.01,p=F)
  for i in range(9):box('ks',(.8,.01,.005),(0,-.398,.045+i*.008),steel,0,p=F)
  for sx in(-.4,.4):
    for sy in(-.3,.3):cyl('ft',.03,.08,(sx,sy,.04),dark,p=F)
  P=empty('door',(-W2/2,-.40,0),F);D=empty('d2',(W2/2,0,0),P);t=.085
  box('d',(W2,t,.75),(0,-t/2,.595),en,.035,p=D,seg=4);box('d',(W2,t,.24),(0,-t/2,1.91),en,.035,p=D,seg=4)
  for sx in(-1,1):box('d',(.15,t,.86),(sx*(W2/2-.075),-t/2,1.38),en,.03,p=D,seg=4)
  for a,b in(((.72,.02,.03),(0,-t,.97)),((.72,.02,.03),(0,-t,1.79)),((.03,.02,.84),(-.35,-t,1.38)),((.03,.02,.84),(.35,-t,1.38))):box('tr',a,b,ch,.008,p=D)
  tube('hd',[(.42,-t,.98),(.42,-t-.07,1.02),(.42,-t-.075,1.2),(.42,-t-.07,1.38),(.42,-t,1.42)],.018,mat('hred','#9c2a26',.35,0,coat=1),D)
  for k in range(3):
    sf=empty('sf',(0,-t-.004,.50),D,(0,k*math.pi/3,0));box('s',(.30,.008,.022),(0,0,0),mat('sfb','#4f88ad',.35,coat=.6),.003,p=sf)
    for s in(-1,1):
      for w_ in(-1,1):box('s',(.07,.008,.018),(s*.105,0,w_*.024),mat('sfb','#4f88ad'),.003,(0,-s*w_*.8,0),sf)
  box('bd',(.2,.012,.045),(-.28,-t-.003,1.93),ch,.01,p=D)
  for z in(.5,1.8):cyl('hg',.022,.13,(-W2/2+.0,-.43,z),ch,p=F)
  fr=frostlumps(D,2);li=bpy.data.lights.new('fl','AREA');li.energy=9;li.size=.5;li.color=(.72,.9,1);lo=bpy.data.objects.new('fl',li);col.objects.link(lo);lo.parent=F;lo.location=(0,-.18,2.0)
  l2=bpy.data.lights.new('ff','AREA');l2.energy=2.5;l2.size=.7;l2.color=(.85,.94,1);o2=bpy.data.objects.new('ff',l2);col.objects.link(o2);o2.parent=F;o2.location=(0,-.47,1.0);o2.rotation_euler=(math.radians(118),0,0);return {'f2':l2,'root':F,'door':P,'d':D,'frost':fr[0],'ici':fr[1],'light':li}
def vines(F,n=9,per=60):
  out=[];q=random.Random(4)
  for g in range(n):
    V=[];Fc=[];A=[];side=-1 if g%2 else 1;z0=(g//2)*.42+.05
    for i in range(per):
      z=z0+q.uniform(0,.5);x=side*(.5+q.uniform(-.06,.07));y=q.uniform(-.5,-.15) if q.random()<.7 else q.uniform(-.2,.4)
      if z>1.95:x=side*q.uniform(.05,.5);z=2.08+q.uniform(-.02,.05);y=q.uniform(-.5,.3)
      p=Vector((x,y,z));l=q.uniform(.035,.07);a=Vector((side*q.uniform(.0,.6),q.uniform(-1,-.1),q.uniform(-1,.3))).normalized();b=a.cross(Vector((q.uniform(-.4,.4),1,q.uniform(-.4,.4)))).normalized();u=a.cross(b)*.25
      k=len(V);V+=[p,p+(a*.5+b*.55+u)*l,p+a*1.3*l,p+(a*.5-b*.55+u)*l,p+a*.6*l-u*l*.4];Fc+=[(k,k+1,k+4),(k+1,k+2,k+4),(k+2,k+3,k+4),(k+3,k,k+4)];A+=[q.choice([0,1])]*4
    pv=Vector((side*.5,-.3,z0));o=obj('vn',[v-pv for v in V],Fc,[leaf,leaf2],A,pv,smooth=False,parent=F);out.append(o)
    tube('st',[(side*.5,-.43,0),(side*.53,-.46,.6),(side*.49,-.44,1.3),(side*.52,-.45,1.95)],.012,bark,F) if g<2 else None
  return out
def room():
  global wallm,sunw
  wallm=mat('wall','#b98d43',.85,0,.25,45,.10,2);nt=wallm.node_tree;n=nt.nodes;l=nt.links;b=n['Principled BSDF']
  tc=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeSeparateXYZ');m1=n.new('ShaderNodeMath');m1.operation='MULTIPLY';m1.inputs[1].default_value=2.4;fr=n.new('ShaderNodeMath');fr.operation='FRACT';r=n.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';r.color_ramp.elements[0].color=lin('#f0a81f');r.color_ramp.elements[1].position=.5;r.color_ramp.elements[1].color=lin('#f7bd45')
  l.new(tc.outputs['Object'],s.inputs[0]);l.new(s.outputs[0],m1.inputs[0]);l.new(m1.outputs[0],fr.inputs[0]);l.new(fr.outputs[0],r.inputs[0])
  ag=n.new('ShaderNodeMixRGB');ag.name='AGE';ag.inputs[0].default_value=0;ag.inputs[2].default_value=lin('#6f685a');ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=2.5;mm=n.new('ShaderNodeMath');mm.operation='MULTIPLY';v=n.new('ShaderNodeValue');v.name='AGEV';v.outputs[0].default_value=0
  l.new(tc.outputs['Object'],ns.inputs[0]);l.new(ns.outputs[0],mm.inputs[0]);l.new(v.outputs[0],mm.inputs[1]);l.new(mm.outputs[0],ag.inputs[0]);l.new(r.outputs[0],ag.inputs[1]);l.new(ag.outputs[0],b.inputs['Base Color'])
  cream=mat('navyw','#1d4a86',.45,0,.05,12,.05,2,coat=.3);wh=mat('whw','#f4efe4',.45,coat=.3)
  WX=[(-4,-.72),(.28,1.72),(2.75,4)]
  for a,b in WX:box('wl',(b-a,.12,3.3),((a+b)/2,1.06,1.65),wallm,0)
  for a,b in((-.72,.28),(1.72,2.75)):
    m_=(a+b)/2;w_=b-a;box('wl',(w_,.12,.98),(m_,1.06,.49),wallm,0);box('wl',(w_,.12,.62),(m_,1.06,2.99),wallm,0)
    for x in(a,b,m_):box('wf',(.06 if x!=m_ else .035,.16,1.72),(x,1.04,1.83),wh,.012)
    for z in(.98,2.68,1.9):box('wf',(w_+.1,.16 if z!=.98 else .3,.06 if z!=1.9 else .035),(m_,1.04 if z!=.98 else .97,z),wh,.012)
  box('wn',(8,.04,.85),(0,.98,.42),cream,0);box('bb',(8,.07,.16),(0,.965,.08),wh,.015);box('cr',(8,.07,.06),(0,.965,.87),wh,.015);box('mo',(8,.16,.14),(0,.94,3.2),wh,.04)
  for i in range(14):box('pn',(.44,.03,.52),(-3.7+i*.57,.95,.48),cream,.02)
  W_=[mat('fl%d'%i,c,.32,0,.12,24,.3,3,coat=.35,wave=(1.2,14,14)) for i,c in enumerate(['#9c4f26','#8a4320','#ad5c2e','#7c3b1c'])];q=random.Random(2)
  for j in range(38):
    x=-4-q.random()
    while x<4:
      w=q.uniform(1,1.9);box('fb',(w-.008,.174,.04),(x+w/2,1.0-j*.18,-.02),q.choice(W_),.005,seg=1);x+=w
  box('sub',(9,9,.02),(0,-2,-.05),dark,0)
  gold=mat('goldr','#f0b92e',.8,0,.4,160);nav=mat('navr','#1b3f9a',.95,0,.7,160,.12,20)
  for r_,m_,h_ in((1.28,gold,.012),(1.22,nav,.016),(1.05,gold,.0175),(1.01,nav,.020)):cyl('rug',r_,h_,(-.45,-.85,h_/2),m_,v=72)
  for i in range(-4,5):
    for j in range(-4,5):
      x,y=i*.24+(.12 if j%2 else 0),j*.2
      if x*x+y*y<.8:box('dm',(.075,.075,.004),(-.45+x,-.85+y,.021),gold,0,(0,0,.785))
  # dark beamed ceiling with a ring lamp
  bm=mat('beam','#4a2616',.5,0,.15,30,.3,5,wave=(1,9,9));box('ce',(8.2,7.6,.1),(0,-2.6,3.34),mat('ceil','#6b3a22',.6,0,.1,20,.2,3),0)
  for i in range(8):box('bm',(8,.16,.17),(0,.7-i*.85,3.2),bm,.015)
  bpy.ops.mesh.primitive_torus_add(major_radius=.42,minor_radius=.03,location=(-.5,-.55,2.62),major_segments=64);o=bpy.context.object;o.data.materials.append(mat('ringg','#e9a92a',.25,.8));bpy.ops.object.shade_smooth()
  bpy.ops.mesh.primitive_torus_add(major_radius=.42,minor_radius=.018,location=(-.5,-.55,2.595),major_segments=64);o=bpy.context.object;o.data.materials.append(mat('ringl','#fff1c9',.3,emit=5));bpy.ops.object.shade_smooth()
  for a in(0,2.09,4.19):tube('wr',[(-.5+.42*math.cos(a),-.55+.42*math.sin(a),2.63),(-.5,-.55,3.15)],.006,mat('ringg','#e9a92a'))
  # front wall behind the camera, seen from inside the freezer
  box('fw',(8,.12,3.3),(0,-4.3,1.65),wallm,0);box('fwn',(8,.05,.9),(0,-4.22,.45),cream,0);box('fwc',(8,.08,.06),(0,-4.2,.9),wh,.01);box('rw',(.12,8,3.3),(3.3,-2,1.65),wallm,0);box('rwn',(.05,8,.9),(3.22,-2,.45),cream,0);box('door',(.95,.08,2.15),(2.35,-4.2,1.07),wood,.02);box('doorf',(1.1,.06,2.25),(2.35,-4.22,1.12),wh,.02);sph('kn',.05,(1.98,-4.13,1.05),brass)
  for x,z,c in((.1,1.85,'#2f8fd8'),(-.75,1.75,'#e2543a'),(.95,1.75,'#35a35c')):box('fr',(.62,.05,.5),(x,-4.2,z),wh,.02);box('ph',(.52,.06,.4),(x,-4.19,z),mat('ph'+c,c,.5,0,0,0,.4,5),0)
  # sofa
  sg=mat('sofa','#1f8a5a',.85,0,.3,120,.08,6);e=empty('sf',(.25,-3.65,0),None,(0,0,math.pi))
  box('s',(1.5,.8,.3),(0,0,.32),sg,.08,p=e,seg=5);box('s',(1.5,.24,.62),(0,.36,.62),sg,.1,p=e,seg=5)
  for x in(-.72,.72):box('s',(.22,.82,.42),(x,0,.42),sg,.09,p=e,seg=5)
  box('cu',(.38,.16,.36),(-.35,.16,.62),mat('cu','#f2b02e',.9,0,.3,160),.07,(.3,.1,0),e,5);box('cu',(.38,.16,.36),(.3,.16,.62),mat('cu2','#e2543a',.9,0,.3,160),.07,(.3,-.1,0),e,5)
  # toys
  for x,y,z,c,r in((-.15,.35,.08,'#e2372f',.3),(.06,.42,.08,'#2f7fe0',-.2),(-.04,.38,.235,'#f2c12e',.5),(.33,-.25,.08,'#35a35c',.9)):box('cb',(.15,.15,.15),(x,y,z),mat('cb'+c,c,.35,coat=.6),.015,(0,0,r))
  sph('ball',.13,(-1.75,-.1,.13),mat('balr','#e2372f',.3,coat=.8))
  # street outside
  for x,y,w,d,h,m_,st in((-5.5,17,7,7,9,0,0),(1.4,22,7,7,13,1,0),(8,17,6,7,8,4,0),(-1.8,38,9,8,20,2,1),(14,34,9,8,19,5,1),(-13,30,9,8,16,3,1)):building(x,y,w,d,h,m_,0,st).location[2]=-4
  # bookcase
  for x in(-3.05,-2.05):box('bc',(.05,.34,2.0),(x,.78,1.0),wood,.008)
  for i in range(6):box('bs',(1.02,.34,.04),(-2.55,.78,.06+i*.385),wood,.006)
  box('bkk',(1.0,.02,1.95),(-2.55,.94,1.0),wood,0);C=['#7c2f2b','#2f4f63','#c49a45','#40614a','#d8cbb0','#5b3f5e','#a85f35']
  for i in range(5):
    x=-3.0
    while x<-2.2:
      w=q.uniform(.03,.06);h=q.uniform(.2,.3);box('bo',(w-.003,.22,h),(x+w/2,.76,.08+i*.385+h/2),mat('bo'+str(q.randrange(7)),C[q.randrange(7)],.7,0,.1,60),.004,(0,q.uniform(-.03,.03),0),seg=1);x+=w
      if q.random()<.06:x+=.12
  sph('globe',.1,(-2.35,.72,2.17),mat('globe','#4b7f94',.3,0,0,0,.5,9,coat=.6))
  for x,z,w,h,c in((-1.5,1.95,.42,.55,'#2f8fd8'),(-1.05,2.2,.26,.32,'#e2543a'),(.50,2.45,.26,.3,'#35a35c')):box('fr',(w,.03,h),(x,.98,z),wood,.01);box('ph',(w-.08,.01,h-.08),(x,.96,z),mat('ph'+c,c,.5,0,0,0,.5,6),0)
  cyl('pot',.16,.3,(1.78,.45,.15),mat('terra','#a5603f',.85,0,.2,30),r2=.2,bev=.01)
  V=[];Fc=[]
  for i in range(26):
    a=q.uniform(0,6.28);L_=q.uniform(.5,1.0);up=q.uniform(.6,1.2);w=.07;k=len(V);pts=[Vector((math.cos(a)*L_*t*.6,math.sin(a)*L_*t*.45,.28+up*t-.5*t*t)) for t in(0,.25,.5,.75,1)];sd=Vector((-math.sin(a),math.cos(a),0))
    for j,p in enumerate(pts):ww=w*[.25,.9,1,.7,.05][j];V+=[p-sd*ww,p+sd*ww]
    Fc+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(4)]
  obj('plant',V,Fc,leaf,None,(1.78,.45,0),smooth=False)
  cyl('pot2',.2,.36,(-3.0,-.2,.18),mat('terra','#a5603f'),r2=.25,bev=.01);o=bpy.data.objects.new('plant2',bpy.data.objects['plant'].data);col.objects.link(o);o.location=(-3.0,-.2,.05);o.scale=(1.3,1.3,1.35)
  # left wall with a window the sun comes through
  box('lw',(.12,1.3,3.3),(-3.6,.4,1.65),wallm,0);box('lw',(.12,2.6,.9),(-3.6,-1.5,.45),wallm,0);box('lw',(.12,2.6,.6),(-3.6,-1.5,3.0),wallm,0);box('lw',(.12,2.5,3.3),(-3.6,-4.0,1.65),wallm,0);pass
  for y in(-2.75,-1.5,-.28):box('wf',(.09,.06,1.8),(-3.6,y,1.8),cream,.01)
  for z in(.9,1.8,2.68):box('wf',(.09,2.5,.06),(-3.6,-1.5,z),cream,.01)
def camset(fov=33):
  global cam,co
  cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);col.objects.link(co);sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.dof.use_dof=True
def look(p,t,lens,foc,f=2.0,roll=0):
  from mathutils import Quaternion
  q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y');co.location=p;co.rotation_mode='QUATERNION';co.rotation_quaternion=q@Quaternion((0,0,1),math.radians(roll));cam.lens=lens;cam.dof.focus_distance=foc;cam.dof.aperture_fstop=f
def haze():
  for m in MAT.values():
    nt=m.node_tree;out=nt.nodes['Material Output'];b=nt.nodes['Principled BSDF'];cd=nt.nodes.new('ShaderNodeCameraData');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=14;mr.inputs[2].default_value=330;mr.inputs[4].default_value=.88
    e=nt.nodes.new('ShaderNodeEmission');e.name='HZ';e.inputs[0].default_value=lin('#a8d2f4');e.inputs[1].default_value=.72;mx=nt.nodes.new('ShaderNodeMixShader');l=nt.links;l.new(cd.outputs['View Distance'],mr.inputs[0]);l.new(mr.outputs[0],mx.inputs[0]);l.new(b.outputs[0],mx.inputs[1]);l.new(e.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs[0])
def setup(spp,pct,thr=0,exp=0):
  sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=spp;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.06;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=3;cy.diffuse_bounces=2;cy.glossy_bounces=2;cy.sample_clamp_indirect=4;cy.caustics_reflective=False
  sc.render.resolution_x=720;sc.render.resolution_y=1280;sc.render.resolution_percentage=pct;sc.render.use_persistent_data=True
  if thr:sc.render.threads_mode='FIXED';sc.render.threads=thr
  sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=exp
