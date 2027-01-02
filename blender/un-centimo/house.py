from lib import *
import lib
D0='/tmp/claude-0/s/463259725042/scratchpad/ce/tx/'
def tex(n,png,w,h,emit=0,p=None,loc=(0,0,0),rot=(0,0,0),rough=.6):
  m=bpy.data.materials.new('tx'+png);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(png if '/' in png else D0+png+'.png',check_existing=True)
  if emit:nt.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit;b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=.25
  else:nt.links.new(i.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough
  o=obj(n,[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],m,None,loc,rot,0,3,p,False);u=o.data.uv_layers.new()
  for k,c in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[k].uv=c
  return o
RH=2.7;HX,HZ,HR=1.42,1.08,.34;OX0,OX1,OZ0,OZ1=.98,1.86,.68,1.5;Y=1.56
def jag(a):return HR+.03*math.sin(a*5+1)+.03*math.sin(a*9+2)+.018*math.sin(a*21)
def jagwall(m1,m2,k=84):
  v=[];f=[];m=[];an=sorted(set([2*math.pi*i/k for i in range(k)]+[math.atan2(z-HZ,x-HX)%(2*math.pi) for x in(OX0,OX1) for z in(OZ0,OZ1)]));k=len(an)
  def out(a):
    c,s=math.cos(a),math.sin(a);t=min((OX1-HX)/c if c>1e-6 else (OX0-HX)/c if c<-1e-6 else 9,(OZ1-HZ)/s if s>1e-6 else (OZ0-HZ)/s if s<-1e-6 else 9);return HX+c*t,HZ+s*t
  for y,g in((Y-.06,0),(Y-.035,.035),(Y+.06,.02)):
    for a in an:r=min(jag(a)+(0 if g else .035),.99);v.append((HX+r*math.cos(a),y,HZ+r*math.sin(a)))
    for a in an:x,z=out(a);v.append((x,y,z))
  for i in range(k):
    j=(i+1)%k;f+=[(i,j,k+j,k+i),(4*k+j,4*k+i,5*k+i,5*k+j),(2*k+i,2*k+j,j,i),(4*k+i,4*k+j,2*k+j,2*k+i)];m+=[0,1,1,1]
  return obj('jw',v,f,[m1,m2],m,smooth=False)
def phone_(names):
  e=empty('phone');box('ph',(.176,.018,.346),(0,0,0),mat('phb','#14161b',.25,.6,coat=.6),.014,p=e,seg=5);P={}
  for n in names:P[n]=tex('s'+n,n,.162,.324,1.05,e,(0,-.0102,0))
  return e,P
def house():
  q=random.Random(5);wall=mat('wT','#2f6f78',.85,0,.16,45,.06,1.5);pan=mat('wP','#e9dfcb',.5,0,.05,10,coat=.25);ce=mat('ceT','#b9b6ac',.9,0,.15,20);brk=mat('brT','#a5492f',.9,0,.5,20,.3,9);mor=mat('mor','#9a8f84',.95,0,.5,30);oak=[mat('ok%d'%i,c,.38,0,.1,24,.28,3,coat=.3,wave=(1.2,14,14)) for i,c in enumerate(['#8a5a34','#7b4e2c','#98663d'])]
  for j in range(28):
    y=1.6-j*.18;x=-2.5-q.random()
    while x<2.5:w=q.uniform(.9,1.7);a,b=x,min(x+w,2.5);x+=w;box('fb',(b-a-.005,.175,.045),((a+b)/2,y,-.022),q.choice(oak),.005,seg=1)
  box('ce',(5.2,5.4,.06),(0,-.9,RH+.03),ce,0)
  # back wall: window at x .3, opening for the secret hollow
  WX0,WX1,WZ0,WZ1=-.02,.68,1.05,2.1
  def W(a,b,c,d):box('wl',(b-a,.12,d-c),((a+b)/2,Y,(c+d)/2),wall,0)
  W(-2.5,WX0,0,RH);W(WX0,WX1,0,WZ0);W(WX0,WX1,WZ1,RH);W(WX1,OX0,0,RH);W(OX1,2.5,0,RH);W(OX0,OX1,0,OZ0);W(OX0,OX1,OZ1,RH)
  intact=box('wi',(OX1-OX0,.12,OZ1-OZ0),((OX0+OX1)/2,Y,(OZ0+OZ1)/2),wall,0);broken=jagwall(wall,brk)
  for i in range(3): # hollow
    pass
  nb=mat('nb','#5c4a40',.95,0,.6,16,.3,5);box('n',(1,.05,1),(HX,2.16,1.1),nb,0);box('n',(.05,.56,1),(OX0-.03,1.88,1.1),nb,0);box('n',(.05,.56,1),(OX1+.03,1.88,1.1),nb,0);box('n',(1,.56,.05),(HX,1.88,OZ0+.03),nb,0);box('n',(1,.56,.05),(HX,1.88,OZ1+.02),nb,0)
  for x in(-2.46,2.46):box('sw',(.12,5.2,RH),(x,-.9,RH/2),wall,0);box('sb',(.2,5.2,.16),(x,-.9,.08),pan,.012);box('cm',(.2,5.2,.1),(x,-.9,RH-.05),pan,.03)
  box('fw',(5,.12,RH),(0,-3.3,RH/2),wall,0);box('bb',(5,.2,.16),(0,Y,.08),pan,.012);box('cm',(5,.2,.1),(0,Y,RH-.05),pan,.03)
  for x in(WX0,(WX0+WX1)/2,WX1):box('wf',(.06 if x!=(WX0+WX1)/2 else .03,.18,WZ1-WZ0+.06),(x,Y,(WZ0+WZ1)/2),pan,.012)
  for z in(WZ0,1.58,WZ1):box('wf',(.8,.18 if z!=WZ0 else .3,.06 if z!=1.58 else .03),((WX0+WX1)/2,Y if z!=WZ0 else Y-.06,z),pan,.012)
  sky=mat('skT','#101d3d',.9,emit=.7);box('sk',(1.6,.02,1.7),(.33,2.5,1.6),sky,0)
  for i in range(6):
    h=q.uniform(.35,.9);x=-.3+i*.26;box('bl',(.23,.05,h),(x,2.44,.9+h/2),mat('blT','#070d1c',.9),0)
    for k in range(5):box('bw',(.035,.01,.045),(x+q.choice((-.06,0,.06)),2.41,1.0+q.randrange(6)*h/7),mat('bwT','#ffc65c',.9,emit=2.4),0)
  RAIN=[(cyl('r',.0022,.10,(0,0,-50),mat('rn','#a9c9f5',.1,emit=.8),(0,.08,0),None,5),q.uniform(-.02,.68),q.random(),q.uniform(2.2,3.2),q.uniform(1.66,2.1)) for i in range(46)]
  DRP=[(sph('dr',.007,(0,0,-50),mat('dr','#cfe2ff',.05,coat=1,emit=.15),(1,.4,1.6),sub=1),q.uniform(.02,.64),q.random(),q.uniform(.05,.3)) for i in range(26)]
  for s in(-1,1):
    for k in range(3):loft('cu',[(.85,.05,.035),(1.4,.05,.045),(2.15,.04,.03),(2.24,.045,.04)],mat('cuT','#c9772b',.9,0,.3,150),None,2,k=14,loc=(.33+s*(.42+k*.07),Y-.14,0))
  cyl('rod',.014,1.3,(.33,Y-.14,2.26),brass,(0,math.pi/2,0))
  # bed
  X=-1.45;wd=mat('wdT','#5b3520',.4,0,.12,26,.3,4,wave=(1,8,8),coat=.3);du=mat('duT','#b8452f',.9,0,.45,14,.08,3);sh=mat('shT','#f1ece0',.9,0,.3,40)
  box('bd',(1.34,.1,1.1),(X,1.44,.55),wd,.04,seg=4);box('bd',(1.34,.1,.5),(X,-.72,.30),wd,.04,seg=4)
  bars=[box('bd',(.07,2.1,.13),(X+s*.63,.36,.38),wd,.02) for s in(-1,1)]
  box('mt',(1.2,2.04,.22),(X,.36,.48),white,.08,seg=5)
  for s in(-.3,.3):box('pl',(.52,.34,.15),(X+s,1.17,.66),sh,.07,(.25,0,s*.1),seg=6)
  DU=box('dv',(1.3,1.42,.20),(X,.02,.60),du,.09,seg=6);DL=box('dvl',(1.28,1.5,.42),(X,.05,.70),du,.16,seg=8);box('ds',(1.31,.16,.205),(X,.70,.605),sh,.08,seg=6)
  # nightstand, lamp, clock
  NX=-.52;box('nt',(.46,.42,.54),(NX,1.26,.27),wd,.02);box('nd',(.38,.02,.18),(NX,1.045,.38),mat('wdT2','#74482c',.4),.01);sph('nk',.018,(NX,1.03,.38),brass)
  cyl('lb',.06,.02,(NX-.13,1.36,.55),brass);cyl('ls',.012,.24,(NX-.13,1.36,.67),brass);LS=cyl('lsh',.14,.17,(NX-.13,1.36,.86),mat('shT2','#ffc98a',.8,emit=2.0),r2=.085)
  ck=empty('ck',(NX+.13,1.19,.625),None,(0,0,0));box('c',(.24,.10,.125),(0,0,0),mat('ckb','#1a1012',.3,coat=.5),.025,p=ck);C1=tex('c1','c259',.205,.091,1.6,ck,(0,-.0515,0));C2=tex('c2','c300',.205,.091,1.6,ck,(0,-.0515,0))
  # picture over the secret, door with locks, shelf, rug, chair
  pic=empty('pic',(HX,Y-.075,1.12));box('pf',(.56,.04,.66),(0,0,0),wd,.015,p=pic);box('pc',(.46,.045,.56),(0,-.002,0),mat('pcT','#e6d5ad',.8,0,0,0,.2,4),.004,p=pic);sph('ps',.09,(.05,-.02,.08),mat('pcs','#d8572f',.8),(1,.1,1),pic);box('pm',(.44,.05,.16),(0,-.003,-.19),mat('pcm','#35707a',.8),.004,p=pic)
  box('door',(.09,.95,2.1),(2.38,-1.2,1.05),mat('doT','#7a3b22',.45,0,.12,26,.2,4,coat=.3),.02)
  for z in(.55,1.5):box('dp',(.10,.62,.62 if z>1 else .5),(2.365,-1.2,z),mat('doT2','#8f4a2c',.45),.03)
  for y,z,s in((-.70,2.12,(.14,.1,.12)),(-1.70,2.12,(.14,.1,.12))):box('df',(.13,.09,2.2),(2.40,y,1.1),pan,.012)
  box('df',(.13,1.1,.1),(2.40,-1.2,2.16),pan,.012);sph('kn',.045,(2.29,-.84,1.0),brass)
  LK=[]
  for k,z in enumerate((1.16,1.32,1.48)):
    e=empty('lk',(2.315,-.86,z));box('l',(.035,.13,.10),(0,0,0),steel,.012,p=e);b=box('b',(.03,.20,.035),(-.015,.06,0),brass,.008,p=e);cyl('kh',.016,.05,(-.02,-.03,0),brass,(0,math.pi/2,0),e);LK.append(b)
  box('sf',(.9,.24,.04),(-1.45,1.40,1.72),wd,.008);x=-1.85
  while x<-1.25:w=q.uniform(.03,.06);h=q.uniform(.18,.27);box('bk',(w-.003,.17,h),(x,1.40,1.74+h/2),mat('bkT%d'%(k:=q.randrange(5)),['#c98a2b','#2f5f8f','#a33a2c','#4f7f4a','#e8dfc8'][k],.6),.004,(0,q.uniform(-.03,.03),0),seg=1);x+=w
  cyl('pot',.06,.10,(-1.12,1.40,1.79),mat('potT','#d9cbb0',.6),r2=.075)
  for i in range(9):sph('lf',.05,(-1.12+.07*math.cos(i*2.4),1.38+.05*math.sin(i*2.4),1.88+.016*i),leaf2,(.5,.3,1.4),None,1,(.3*math.sin(i),.6*math.cos(i*2.4),0))
  for r_,m_,h_ in((.85,mat('ruA','#d8a24a',.95,0,.6,160),.012),(.76,mat('ruB','#8f2f2a',.95,0,.7,160,.1,20),.016),(.5,mat('ruA','#d8a24a'),.018),(.44,mat('ruB','#8f2f2a'),.020)):cyl('rug',r_,h_,(.55,-.55,h_/2),m_,v=56)
  box('ar',(.7,.7,.3),(2.0,.55,.28),mat('soT','#4b6b3f',.9,0,.4,120),.08,seg=5);box('ar',(.2,.7,.75),(2.3,.55,.5),mat('soT','#4b6b3f'),.08,seg=5)
  # lights
  def al(n,t,e,c,loc,rot=(0,0,0),size=1):
    l=bpy.data.lights.new(n,t);l.energy=e;l.color=c
    if t=='AREA':l.size=size
    else:l.shadow_soft_size=size
    o=bpy.data.objects.new(n,l);col.objects.link(o);o.location=loc;o.rotation_euler=rot;return l
  R_=math.radians;LI={'lamp':al('lamp','POINT',26,(1,.62,.3),(NX-.13,1.22,1.06),size=.1),'moon':al('moon','AREA',55,(.42,.62,1),(.33,1.42,1.58),(R_(-62),0,R_(10)),.7),'fill':al('fill','AREA',26,(.45,.62,1),(.6,-2.7,2.45),(R_(42),0,R_(10)),2.2),'niche':al('niche','POINT',2.2,(1,.75,.45),(HX,1.80,1.42),size=.05)}
  return dict(intact=intact,broken=broken,DU=DU,DL=DL,LS=LS,C1=C1,C2=C2,pic=pic,LK=LK,RAIN=RAIN,DRP=DRP,LI=LI,X=X,NX=NX,bars=bars,brk=brk,wall=wall)
def adult():
  G=kid('boy',simple=('#8f3b2e','#27344f','#2b1a12','#dc9a70'));B=G['body'];H=G['head'];hr=bpy.data.materials['hs#2b1a12'];cr=mat('crT','#f1ebdd',.8,0,.3,200);kn=mat('knT','#74291f',.9,0,.5,120)
  for s in(-1,1):box('co',(.13,.05,.055),(s*.07,-.105,1.005),cr,.012,(0,s*.35,0),B)
  box('hm',(.475,.262,.05),(0,0,.545),kn,.016,p=B)
  for s,n in((-1,'armR'),(1,'armL')):box('cf',(.207,.222,.05),(0,0,-.14),kn,.016,p=G[n+'e'])
  for n in('legL','legR'):box('sh',(.25,.35,.07),(0,-.045,-.49),mat('snT','#8a5630',.5,0,.1,60),.025,p=G[n],seg=4)
  q=random.Random(8)
  for i in range(16):cyl('sp',.035,.075,(q.uniform(-.15,.15),q.uniform(-.14,.13),.398),hr,(q.uniform(-.5,.3),q.uniform(-.5,.5),0),H,6,0,.006)
  bd=mat('bdT','#4a3022',.9,0,.8,90,.3,30)
  for i in range(9):x=-.15+i*.0375;box('bd',(.041,.03,.052+.03*abs(i-4)/4),(x,-(.172*math.sqrt(max(.05,1-(x/.20)**2)))+.006,.040+.018*abs(i-4)/4),bd,.012,(.05,0,x*2.2),H)
  for s in(-1,1):box('bs',(.022,.11,.11),(s*.172,-.02,.10),bd,.010,p=H)
  return G
