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
glass=mat('glass','#3f6480',.07,.0,coat=.6);glass2=mat('glass2','#50758c',.1,.0,coat=.5);lit=mat('lit','#f0bf80',.4,emit=.55);curt=mat('curt','#a9a496',.7)
frame=mat('frame','#2b2c30',.4,.5);conc=mat('conc','#a9a39a',.85,0,.25,18,.14,1.3);steel=mat('steel','#8c9196',.32,.9,0);dark=mat('dark','#232529',.5,.3)
wood=mat('wood','#7a4a2c',.5,0,.15,30,.35,5,wave=(1,1,9));leaf=mat('leaf','#45692f',.7,0,0,0,.35,6);leaf2=mat('leaf2','#5d7d35',.7,0,0,0,.3,6);bark=mat('bark','#5b4434',.9,0,.6,20,.2,6)
WALL=[mat('w1','#b9785a',.85,0,.25,22,.12,1.1),mat('w2','#d6c6a8',.85,0,.2,22,.10,1.1),mat('w3','#8fa0a5',.7,0,.15,22,.1,1),mat('w4','#c9c8c4',.75,0,.15,22,.08,1),mat('w5','#8c5344',.88,0,.3,22,.14,1.4),mat('w6','#5f7178',.6,.1,.1,22,.1,1)]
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
        u=-wd/2+(i+.5)*wd/n;r=R.random();g=3 if r<.05 else 4 if r<.14 else 5 if r<.45 else 1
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
# ---------- ground: real paving with joints
A=Acc();S=1.2
for i in range(-14,15):
  for j in range(-8,48):
    if abs(j)<48:A.b(i*S,j*S,-.06+R.uniform(-.004,.004),S-.022,S-.022,.12,R.choice([0,0,0,1,1,2]))
PV=[mat('pv%d'%k,c,.55+.05*k,0,.35,14,.22,1.6) for k,c in enumerate(['#7d7a78','#726f6f','#888380'])]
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
# ---------- hero
def fabric(n,c1,c2=None,sc=1,ax=2,den=False):
  m=mat(n,c1,.92,0,.5,260 if not den else 420,.12,8)
  if c2:
    nt=m.node_tree;b=nt.nodes['Principled BSDF'];tc=nt.nodes.new('ShaderNodeTexCoord');s=nt.nodes.new('ShaderNodeSeparateXYZ');mm=nt.nodes.new('ShaderNodeMath');mm.operation='MULTIPLY';mm.inputs[1].default_value=sc
    fr=nt.nodes.new('ShaderNodeMath');fr.operation='FRACT';r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';r.color_ramp.elements[0].color=lin(c1);r.color_ramp.elements[1].position=.5;r.color_ramp.elements[1].color=lin(c2)
    l=nt.links;l.new(tc.outputs['Object'],s.inputs[0]);l.new(s.outputs[ax],mm.inputs[0]);l.new(mm.outputs[0],fr.inputs[0]);l.new(fr.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color'])
  return m
skin=mat('skin','#c98a62',.55,0,.04,90,.05,4);skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.12;skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.05,.02,.01)
hair=mat('hair','#9a4a1f',.55,0,.4,30,.3,4,wave=(14,14,2));shirt=fabric('shirt','#2f8f80','#dcd5c4',9);den=fabric('den','#34508a',den=True);black=mat('blk','#14100f',.25,coat=1);white=mat('wht','#e9e4da',.5);yel=mat('yel','#d9a62b',.5);red=mat('rd','#b53a34',.7,0,.2,80);brass=mat('brass','#b8893a',.3,.9)
K=bpy.data.objects.new('kid',None);col.objects.link(K);K.location=(.0,.2,0);K.rotation_euler[2]=-.06
for sx in(-.118,.118):
  box('leg',(.215,.23,.46),(sx,0,.30),den,.035,p=K);box('cuff',(.232,.248,.06),(sx,0,.115),mat('cuff','#7b92bd',.9,0,.4,300),.018,p=K)
  box('sh',(.225,.33,.085),(sx,-.045,.06),yel,.035,p=K);box('so',(.24,.35,.03),(sx,-.045,.016),white,.012,p=K);box('tp',(.18,.06,.04),(sx,-.2,.06),mat('tq','#2f8f80',.6),.012,p=K)
  for q in range(3):box('lc',(.12,.014,.012),(sx,-.13-.025*q,.105-.004*q),white,.004,p=K)
box('tor',(.46,.25,.46),(0,0,.755),shirt,.04,p=K);box('pant',(.468,.258,.17),(0,0,.60),den,.03,p=K);box('bib',(.29,.02,.24),(0,-.135,.775),den,.012,p=K);box('pk',(.17,.016,.11),(0,-.15,.755),den,.01,p=K)
for sx in(-.115,.115):
  box('st',(.055,.018,.15),(sx,-.134,.925),den,.008,p=K);box('st2',(.055,.27,.02),(sx,0,.99),den,.008,p=K);cyl('btn',.019,.012,(sx,-.15,.87),brass,(math.pi/2,0,0),K,bev=.003)
box('patch',(.075,.012,.07),(.14,-.121,.36),red,.005,(0,.15,0),K);box('bag',(.36,.16,.4),(0,.2,.78),red,.05,p=K)
# arms
box('aL',(.17,.19,.40),(.325,0,.765),shirt,.035,(0,-.08,0),K);box('hL',(.16,.18,.13),(.345,0,.515),skin,.035,(0,-.08,0),K)
box('aR',(.17,.19,.25),(-.325,-.01,.85),shirt,.035,(0,.05,0),K);box('fR',(.165,.33,.165),(-.33,-.2,.755),shirt,.035,(.12,0,0),K);box('hR',(.15,.13,.15),(-.33,-.41,.735),skin,.035,(.12,0,0),K)
box('photo',(.2,.012,.25),(-.33,-.5,.83),mat('paper','#eee7d8',.8),.003,(-.35,0,.1),K)
# head
Hd=bpy.data.objects.new('hd',None);col.objects.link(Hd);Hd.parent=K;Hd.location=(0,-.01,1.0);Hd.rotation_euler=(.05,0,-.05)
cyl('nk',.085,.08,(0,0,.0),skin,p=Hd);box('head',(.385,.345,.355),(0,0,.2),skin,.085,p=Hd,seg=6)
for sx in(-.08,.08):
  sph('ew',.041,(sx,-.168,.215),mat('eyew','#f4efe8',.2,coat=1),(1,.28,1.25),Hd);sph('ey',.0275,(sx+.005,-.178,.208),black,(1,.3,1.25),Hd);sph('gl',.0075,(sx+.015,-.1875,.226),mat('gl','#ffffff',.1,emit=1.5),(1,.4,1),Hd)
  tube('br',[(sx-.04,-.177,.283+(-.012 if sx<0 else .014)),(sx,-.181,.29),(sx+.04,-.177,.283+(.014 if sx<0 else -.012))],.0075,hair,Hd)
tube('mo',[(-.038,-.1755,.092),(0,-.178,.108),(.038,-.1755,.092)],.0055,mat('mouth','#4a1f18',.5),Hd)
sph('no',.016,(0,-.178,.155),skin,(1.1,.8,.8),Hd)
box('hr',(.42,.38,.10),(0,.012,.385),hair,.045,p=Hd,seg=4);box('hb',(.415,.11,.27),(0,.15,.27),hair,.04,p=Hd)
for sx in(-.197,.197):box('hs',(.05,.25,.17),(sx,.05,.30),hair,.022,p=Hd)
q=random.Random(3)
for i in range(7):box('fr',(.075,.06,.095),(-.168+i*.056,-.168+.004*(i%2),.345+q.uniform(-.012,.012)),hair,.022,(.12,q.uniform(-.18,.18),0),Hd)
for i in range(16):cyl('sp',.035,.10,(q.uniform(-.16,.16),q.uniform(-.13,.14),.445),hair,(q.uniform(-.45,.25),q.uniform(-.5,.5),0),Hd,8,0,.006)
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
robot(-1.12,.95,'#a8566b',.42,1);robot(1.12,1.05,'#bd7a2a',-.42,1.03)
# ---------- background people give scale and life
for i,(x,y,c,r) in enumerate([(-2.6,10,'#57708f',.3),(2.3,12.5,'#8b4b3f',3.3),(-1.4,18,'#6f7a4a',.1),(1.0,21,'#b59a62',3),(3.1,18,'#4b4f63',2.8),(-3.2,24,'#9a5d73',0),(.2,31,'#476b66',3.1)]):
  e=bpy.data.objects.new('p',None);col.objects.link(e);e.location=(x,y,0);e.rotation_euler[2]=r;e.scale=(1.25,)*3;t=mat('t'+c,c,.9,0,.3,200)
  for sx in(-1,1):box('l',(.2,.22,.5),(sx*.11,0,.28),den if i%2 else dark,.03,(sx*.28,0,0),e);box('a',(.15,.18,.5),(sx*.31,0,.76),t,.03,(-sx*.35,0,0),e)
  box('b',(.45,.25,.48),(0,0,.76),t,.04,p=e);box('h',(.36,.33,.34),(0,0,1.2),skin,.08,p=e);box('hh',(.39,.36,.14),(0,.01,1.36),hair if i%3 else black,.04,p=e)
# ---------- sky, sun, haze
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=n['Background']
tc=n.new('ShaderNodeTexCoord');sx=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sx.inputs[0]);r=n.new('ShaderNodeValToRGB');E=r.color_ramp.elements;E[0].color=lin('#e9d3b4');E[0].position=.0;E[1].color=lin('#2f6a9e');E[1].position=.75
e=E.new(.16);e.color=lin('#c9d3cf');e=E.new(.38);e.color=lin('#6f9fc0');l.new(sx.outputs[2],r.inputs[0])
mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.5,1.5,4.2);l.new(tc.outputs['Generated'],mp.inputs[0]);ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.9;ns.inputs['Detail'].default_value=9;ns.inputs['Roughness'].default_value=.56;l.new(mp.outputs[0],ns.inputs['Vector'])
cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.50;cr.color_ramp.elements[1].position=.68;l.new(ns.outputs[0],cr.inputs[0]);mx=n.new('ShaderNodeMixRGB');mx.inputs[2].default_value=lin('#f6ead9');l.new(cr.outputs[0],mx.inputs[0]);l.new(r.outputs[0],mx.inputs[1]);l.new(mx.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.85
su=bpy.data.lights.new('sun','SUN');su.energy=5.2;su.angle=.012;su.color=(1,.84,.64);so=bpy.data.objects.new('sun',su);col.objects.link(so);so.rotation_euler=(math.radians(52),0,math.radians(33))
ar=bpy.data.lights.new('fill','AREA');ar.energy=45;ar.size=3;ar.color=(.9,.94,1);ao=bpy.data.objects.new('fill',ar);col.objects.link(ao);ao.location=(1.6,-3.5,2.4);ao.rotation_euler=(math.radians(62),0,math.radians(22))
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);col.objects.link(co);sc.camera=co
def look(p,t,lens):
  co.location=p;co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.lens=lens
cam.sensor_fit='VERTICAL';cam.sensor_height=36
look((.25,-4.1,1.0),(.03,1,1.55),30);cam.dof.use_dof=True;cam.dof.focus_distance=4.1;cam.dof.aperture_fstop=1.8
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=int(sys.argv[2]) if len(sys.argv)>2 else 24;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.04;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=5;cy.diffuse_bounces=2;cy.glossy_bounces=3
sc.render.resolution_x=720;sc.render.resolution_y=1280;sc.render.resolution_percentage=int(sys.argv[3]) if len(sys.argv)>3 else 60
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.42
vl=sc.view_layers[0];vl.use_pass_mist=True;w.mist_settings.start=12;w.mist_settings.depth=150;w.mist_settings.falloff='LINEAR'
sc.render.use_persistent_data=True
for m in MAT.values():
  nt=m.node_tree;out=nt.nodes['Material Output'];b=nt.nodes['Principled BSDF'];cd=nt.nodes.new('ShaderNodeCameraData');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=14;mr.inputs[2].default_value=190;mr.inputs[3].default_value=0;mr.inputs[4].default_value=.88
  e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=lin('#c5cdca');e.inputs[1].default_value=.72;mx=nt.nodes.new('ShaderNodeMixShader');l=nt.links;l.new(cd.outputs['View Distance'],mr.inputs[0]);l.new(mr.outputs[0],mx.inputs[0]);l.new(b.outputs[0],mx.inputs[1]);l.new(e.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs[0])
if __name__=='__main__':
  import time;t=time.time();sc.render.filepath=sys.argv[1];bpy.ops.render.render(write_still=True);print('T',time.time()-t,len(bpy.data.objects))
