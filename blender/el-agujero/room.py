import sys
from lib import *
import lib
HX,HY,HR=0,-.45,.46;DZ=3.1;RH=2.75
def coll(n):c=bpy.data.collections.new(n);return c
def grab(n,before):
  c=coll(n)
  for o in set(bpy.data.objects)-before:
    for k in list(o.users_collection):k.objects.unlink(o)
    c.objects.link(o)
  return c
def inst(c,z,n='i'):e=bpy.data.objects.new(n,None);e.instance_type='COLLECTION';e.instance_collection=c;e.location=(0,0,z);col.objects.link(e);return e
def jag(a):return HR+.035*math.sin(a*5+1)+.025*math.sin(a*11)+.02*math.sin(a*23+2)
def slab(z0,z1,mats,k=72):
  X0,X1,Y0,Y1=-2.6,2.6,-3.4,1.7;v=[];f=[];m=[]
  def outer(a):
    c,s=math.cos(a),math.sin(a);t=min((X1-HX)/c if c>1e-6 else (X0-HX)/c if c<-1e-6 else 1e9,(Y1-HY)/s if s>1e-6 else (Y0-HY)/s if s<-1e-6 else 1e9);return HX+c*t,HY+s*t
  an=sorted(set([2*math.pi*i/k for i in range(k)]+[math.atan2(y-HY,x-HX)%(2*math.pi) for x in(X0,X1) for y in(Y0,Y1)]));k=len(an)
  for z in(z1,z0):
    for a in an:v.append((HX+jag(a)*math.cos(a),HY+jag(a)*math.sin(a),z))
    for a in an:v.append((*outer(a),z))
  for i in range(k):
    j=(i+1)%k;f+=[(i,k+i,k+j,j),(2*k+j,3*k+j,3*k+i,2*k+i),(i,j,2*k+j,2*k+i)];m+=[0,1,2]
  return obj('slab',v,f,mats,m,smooth=False)
def paper_text(s,size,p,z=0,c=None,x=0,y=-.005):
  cv=bpy.data.curves.new('t','FONT');cv.font=FONT;cv.body=s;cv.size=size;cv.align_x='CENTER';cv.align_y='CENTER';cv.space_line=.95;cv.extrude=.0006;cv.offset=.0012;cv.materials.append(c or mat('pen','#1b2a6b',.6));o=bpy.data.objects.new('t',cv);col.objects.link(o);o.parent=p;o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,0);return o
FONT=bpy.data.fonts.load('/tmp/claude-0/s/463259725042/scratchpad/ag/hand.ttf')
def bedroom():
  B0=set(bpy.data.objects);q=random.Random(5)
  yel1,yel2=lin('#f0a81f'),lin('#f8c04a');wallm=mat('wall','#f0a81f',.8,0,.15,45);nt=wallm.node_tree;n=nt.nodes;l=nt.links;tc=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeSeparateXYZ');ad=n.new('ShaderNodeMath');m1=n.new('ShaderNodeMath');m1.operation='MULTIPLY';m1.inputs[1].default_value=2.6;fr=n.new('ShaderNodeMath');fr.operation='FRACT';r=n.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';r.color_ramp.elements[0].color=yel1;r.color_ramp.elements[1].position=.5;r.color_ramp.elements[1].color=yel2
  l.new(tc.outputs['Object'],s.inputs[0]);l.new(s.outputs[0],ad.inputs[0]);l.new(s.outputs[1],ad.inputs[1]);l.new(ad.outputs[0],m1.inputs[0]);l.new(m1.outputs[0],fr.inputs[0]);l.new(fr.outputs[0],r.inputs[0]);l.new(r.outputs[0],n['Principled BSDF'].inputs['Base Color'])
  blue=mat('bluep','#1d4a96',.45,0,.05,12,.05,2,coat=.3);wh=mat('whw','#f4efe4',.45,coat=.3);brk=mat('brk','#6e4630',.9,0,.6,18,.3,7);ceil=mat('ceilw','#5b3a2a',.7,0,.15,22,.15,3)
  W_=[mat('fl%d'%i,c,.34,0,.12,24,.3,3,coat=.35,wave=(1.2,14,14)) for i,c in enumerate(['#a4552a','#914825','#b56433','#83401f'])]
  slab(-.35,-.045,[brk,ceil,brk])
  for j in range(29): # planks, snapped off round the hole
    y=1.6-j*.18;x=-2.5-q.random();dy=abs(y-HY)
    while x<2.5:
      w=q.uniform(.9,1.7);a,b=x,min(x+w,2.5);x+=w;hw=math.sqrt(max(0,(HR-.02)**2-min(dy,HR-.02)**2)) if dy<HR-.02 else 0
      if hw and a<HX+hw and b>HX-hw:
        for p0,p1 in((a,HX-hw+q.uniform(-.05,.07)),(HX+hw-q.uniform(-.05,.07),b)):
          if p1-p0>.05:box('fb',(p1-p0-.006,.174,.045),((p0+p1)/2,y,-.022),q.choice(W_),.006,(0,q.uniform(-.02,.02),0),seg=1)
      else:box('fb',(b-a-.006,.174,.045),((a+b)/2,y,-.022),q.choice(W_),.006,seg=1)
  for i in range(11): # splinters
    a=q.uniform(0,6.28);r_=HR+q.uniform(.06,.2);box('sp',(q.uniform(.05,.14),.018,.014),(HX+r_*math.cos(a),HY+r_*math.sin(a),.01),q.choice(W_),.004,(0,q.uniform(-.2,.2),q.uniform(0,3)),seg=1)
  # walls
  WX0,WX1,WZ0,WZ1=.72,1.72,1.08,2.14;Y=1.56
  for a,b in((-2.5,WX0),(WX1,2.5)):box('wl',(b-a,.12,RH),((a+b)/2,Y,RH/2),wallm,0)
  box('wl',(1,.12,WZ0),(1.22,Y,WZ0/2),wallm,0);box('wl',(1,.12,RH-WZ1),(1.22,Y,(RH+WZ1)/2),wallm,0)
  for x in(-2.46,2.46):box('sw',(.12,5.2,RH),(x,-.9,RH/2),wallm,0);box('sp',(.17,5.2,.72),(x,-.9,.36),blue,0);box('sc',(.2,5.2,.05),(x,-.9,.74),wh,.01);box('sb',(.2,5.2,.13),(x,-.9,.065),wh,.012)
  box('fw',(5,.12,RH),(0,-3.3,RH/2),wallm,0);box('fp',(5,.17,.72),(0,-3.3,.36),blue,0);box('fc',(5,.2,.05),(0,-3.3,.74),wh,.01);box('door',(.9,.1,2.05),(-1.1,-3.22,1.02),wood,.02)
  box('bp',(5,.17,.72),(0,Y,.36),blue,0);box('bc',(5,.2,.05),(0,Y,.74),wh,.01);box('bb',(5,.2,.13),(0,Y,.065),wh,.012);box('cm',(5,.2,.1),(0,Y,RH-.05),wh,.03)
  for i in range(8):box('bpn',(.46,.19,.46),(-2.15+i*.61,Y-.005,.43),blue,.02)
  for x in(WX0,1.22,WX1):box('wf',(.06 if x!=1.22 else .035,.18,WZ1-WZ0+.06),(x,Y,(WZ0+WZ1)/2),wh,.012)
  for z in(WZ0,1.62,WZ1):box('wf',(1.1,.18 if z!=WZ0 else .32,.06 if z!=1.62 else .035),(1.22,Y if z!=WZ0 else Y-.06,z),wh,.012)
  box('nsk',(1.5,.02,1.5),(1.22,2.3,1.62),mat('nsky','#14255f',.9,emit=.55),0);sph('moon',.17,(1.42,2.22,1.86),mat('moon','#fff4cf',.9,emit=3))
  for i in range(22):sph('st',.008,(q.uniform(.5,1.9),2.25,q.uniform(1.1,2.3)),mat('star','#ffffff',.9,emit=4))
  for i in range(5):box('nb',(.24,.05,q.uniform(.25,.6)),(.62+i*.28,2.24,1.0),mat('nbl','#0b1434',.9),.0)
  for i in range(12):box('nw',(.035,.01,.05),(.56+.28*q.randrange(5)+q.choice((-.05,.05)),2.21,1.02+.09*q.randrange(3)),mat('nwi','#ffd66b',.9,emit=2.5),0)
  for s in(-1,1): # curtains
    for k in range(4):loft('cu',[(.72,.05,.035),(1.4,.05,.045),(2.2,.04,.03),(2.27,.045,.04)],mat('curt_','#d8402f',.85,0,.3,150),None,2,k=16,loc=(1.22+s*(.55+k*.075),Y-.14,0))
  cyl('rod',.016,1.75,(1.22,Y-.14,2.29),brass,(0,math.pi/2,0))
  # bed
  bw=mat('bedw','#e8e1d3',.4,0,.05,10,coat=.5);du=mat('duvet','#2b62c4',.9,0,.45,14,.06,3);du2=mat('duv2','#f2c12e',.9,0,.3,60)
  X=-1.72
  box('bd',(1.22,.1,1.05),(X,1.38,.52),bw,.05,seg=5);box('bd',(1.22,.1,.55),(X,-.72,.30),bw,.05,seg=5)
  for s in(-1,1):box('bd',(.07,2.0,.2),(X+s*.57,.33,.30),bw,.03)
  box('mt',(1.06,1.98,.24),(X,.33,.44),white,.09,seg=5);o=box('dv',(1.16,1.42,.2),(X,.03,.56),du,.09,seg=6);box('df',(1.18,.3,.215),(X,.70,.565),du2,.09,seg=6)
  for s in(-.27,.27):box('pl',(.48,.34,.16),(X+s,1.12,.65),white,.075,(.25,0,s*.15),seg=6)
  for i in range(7):sph('ds',.035,(X-.45+.3*(i%4),-.45+.32*(i%3),.655),du2,(1,1,.18))
  # bedside lamp
  box('nt',(.42,.4,.5),(-.82,1.28,.25),wood,.02);box('nd',(.36,.02,.16),(-.82,1.075,.36),mat('wd2','#8d5a35',.45),.01);sph('nk',.018,(-.82,1.055,.36),brass)
  cyl('lb',.07,.02,(-.82,1.28,.51),brass);cyl('ls',.014,.26,(-.82,1.28,.63),brass);cyl('lsh',.17,.2,(-.82,1.28,.84),mat('shade','#ffcf7a',.8,emit=2.6),r2=.10)
  li=bpy.data.lights.new('lamp','POINT');li.energy=34;li.color=(1,.70,.38);li.shadow_soft_size=.12;lo=bpy.data.objects.new('lamp',li);col.objects.link(lo);lo.location=(-.82,1.16,1.08)
  ml=bpy.data.lights.new('moonl','AREA');ml.energy=46;ml.size=.95;ml.color=(.45,.62,1);mo=bpy.data.objects.new('moonl',ml);col.objects.link(mo);mo.location=(1.22,1.42,1.62);mo.rotation_euler=(math.radians(-62),0,math.radians(18))
  fl=bpy.data.lights.new('filll','AREA');fl.energy=30;fl.size=2.2;fl.color=(.62,.72,1);fo=bpy.data.objects.new('filll',fl);col.objects.link(fo);fo.location=(.6,-2.6,2.5);fo.rotation_euler=(math.radians(42),0,math.radians(10))
  # fairy lights
  P=[(-2.35+i*.47,Y-.1,2.42-.13*abs(math.sin(i*math.pi/2+.0))-.0) for i in range(7)];tube('fw',P,.006,dark)
  for i,(c,e_) in enumerate([('#ffd23a',5),('#ff6b4a',5),('#5ad1ff',5),('#8cff7a',4)]*5):
    x=-2.3+i*.145
    if x<.52:sph('fb',.022,(x,Y-.11,2.36-.1*abs(math.sin((x+2.35)/.47*math.pi/2))),mat('fb'+c,c,.5,emit=e_),(1,1,1.3))
  # desk with the plate, shelf, drawings, toys
  box('dk',(.72,1.1,.05),(2.0,-.05,.70),wood,.015)
  for y in(-.52,.42):box('dl',(.05,.05,.68),(1.70,y,.34),wood,.01);box('dl',(.05,.05,.68),(2.3,y,.34),wood,.01)
  box('sf',(.24,1.1,.035),(2.28,-.05,1.45),wood,.008);y=-.56;C=['#c8382f','#2f62c9','#f2b02e','#35a35c','#f4efe4','#7a4fc0']
  while y<.15:w=q.uniform(.03,.055);h=q.uniform(.18,.27);box('bk',(.17,w-.003,h),(2.28,y,1.47+h/2),mat('bk'+str(k:=q.randrange(6)),C[k],.6),.004,(q.uniform(-.03,.03),0,0),seg=1);y+=w
  sph('gl',.1,(2.28,.33,1.58),mat('globe','#2f8fd8',.3,0,0,0,.5,9,coat=.6))
  cyl('cup',.045,.11,(2.15,.34,.78),mat('cupr','#c8382f',.3,coat=.8))
  for i,c in enumerate(['#f2b02e','#35a35c','#2f62c9']):cyl('pc',.007,.16,(2.14+.018*i,.335+.012*i,.87),mat('pc'+c,c,.5),(.12*(i-1),.1,0))
  for x,z,w,h,c in((-.30,1.55,.30,.38,'#2f8fd8'),(.12,1.82,.26,.2,'#35a35c'),(-2.0,1.55,.34,.26,'#e2543a')):box('dr',(w,.012,h),(x,Y-.07,z),white,.003,(0,q.uniform(-.06,.06),0));box('dp',(w*.7,.016,h*.55),(x,Y-.072,z-.01),mat('dp'+c,c,.7,0,0,0,.3,8),.006)
  cv=bpy.data.curves.new('b8','FONT');cv.body='8';cv.size=.62;cv.align_x='CENTER';cv.align_y='CENTER';cv.extrude=.035;cv.bevel_depth=.045;cv.bevel_resolution=5;cv.materials.append(mat('gold8','#f2b52a',.12,.95));o=bpy.data.objects.new('b8',cv);col.objects.link(o);o.location=(.28,1.25,1.28);o.rotation_euler=(math.pi/2,0,0);tube('bs',[(.28,1.25,.98),(.31,1.24,.7),(.27,1.25,.35),(.3,1.25,.1)],.004,white);box('bw',(.1,.1,.1),(.3,1.25,.05),red,.02)
  for x,y,z,c,r in((-.95,-.95,.08,'#e2372f',.3),(-1.13,-.80,.08,'#2f7fe0',-.2),(-1.03,-.9,.235,'#f2c12e',.5),(1.15,.95,.08,'#35a35c',.9)):box('cb',(.15,.15,.15),(x,y,z),mat('cb'+c,c,.35,coat=.6),.015,(0,0,r))
  sph('ball',.14,(.95,1.1,.14),mat('balr','#e2372f',.3,coat=.8))
  gold=mat('goldr','#f0b92e',.8,0,.4,160);nav=mat('navr','#1b3f9a',.95,0,.7,160,.12,20)
  for r_,m_,h_ in((.62,gold,.010),(.57,nav,.014),(.40,gold,.0155),(.36,nav,.018)):cyl('rug',r_,h_,(1.3,-1.75,h_/2),m_,v=56)
  return grab('ROOM',B0)
def sandwich(p=None):
  e=empty('sw',(0,0,0),p);br=mat('bread','#dc9440',.55,0,.35,22,.22,7,coat=.15);cr=mat('crumb','#fbe6b8',.9,0,.6,60)
  loft('b',[(-.15,.02,.01,0,.022),(-.143,.05,.024,0,.022),(-.11,.066,.036,0,.022),(.0,.07,.040,0,.022),(.095,.068,.039,0,.022)],br,e,2.3,ax='y');loft('t',[(-.15,.02,.01,0,.075),(-.143,.05,.026,0,.078),(-.11,.066,.042,0,.08),(.0,.07,.047,0,.082),(.095,.068,.045,0,.082)],br,e,2.3,ax='y')
  box('c',(.115,.004,.042),(0,.097,.022),cr,.0015,p=e);box('c',(.115,.004,.052),(0,.097,.083),cr,.0015,p=e)
  for i in range(7):sph('l',.032,(-.066+.022*i,-.1+.03*i,.049+.004*(i%2)),mat('lett','#5cc23a',.5),(1.1,1.1,.22),e)
  for s in(-1,1):box('l',(.02,.22,.012),(s*.07,-.02,.05),mat('lett','#5cc23a'),.005,(0,s*.5,0),e)
  box('h',(.135,.215,.011),(0,-.01,.057),mat('ham','#f0808a',.5),.005,p=e);box('q',(.14,.20,.008),(0,-.012,.046),mat('chs','#ffc93a',.45),.003,p=e)
  for i in range(3):cyl('pk',.026,.011,(-.036+i*.036,.085,.0665),mat('pick','#6f9a2c',.35,coat=.6),p=e,bev=.003)
  return e
def plate(p=None):
  e=empty('pt',(0,0,0),p);w=mat('chin','#f7f5ef',.15,coat=1);loft('p',[(0,.085,.085),(.006,.10,.10),(.02,.15,.15),(.026,.165,.165),(.030,.163,.163),(.024,.147,.147),(.012,.10,.10),(.011,.05,.05)],w,e,2,k=48)
  bpy.ops.mesh.primitive_torus_add(major_radius=.153,minor_radius=.0035,location=(0,0,.0275),major_segments=56,minor_segments=8);o=bpy.context.object;o.data.materials.append(mat('prim','#2f62c9',.2,coat=1));o.parent=e;return e
