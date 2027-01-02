import sys,os,time,json
from house import *
OUT=sys.argv[1];FR=[int(x) for x in sys.argv[2].split(',')];SPP,PCT,THR=map(int,sys.argv[3:6]);FPS=24
setup(SPP,PCT,THR);sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;camset();_look=look;_face=face;NOW=[0];PI=math.pi
TL=json.load(open('tl.json'));LN={l['id']:l for l in TL['lines']};A=lambda i:LN[i]['a'];W=lambda i,k:LN[i]['words'][k][0]
def face(G,m,bz=0,br=0):_face(G,m,bz,-br)
def ls(a,b,t):return a+(b-a)*t
def sm(t,a=0,b=1):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
def v3(a,b,t):return tuple(ls(x,y,t) for x,y in zip(a,b))
def L(p0,p1,t0,t1,lens,foc,u,f=2.8,r=(0,0),h=1):
  k=sm(u);R_=lambda x:ls(x[0],x[1],k) if isinstance(x,tuple) else x;p=v3(p0,p1,k);q=v3(t0,t1,k);T=NOW[0];F_=R_(foc);h*=.009*F_**.6;n=lambda a,b,c:math.sin(T*a+b)*.6+math.sin(T*c+b*2)*.4
  _look((p[0]+h*n(1.9,0,4.3),p[1]+h*.5*n(1.4,4,3.1),p[2]+h*n(2.3,1,5.1)),(q[0]+h*.5*n(1.6,2,3.9),q[1],q[2]),R_(lens),F_,f,ls(r[0],r[1],u)+.35*n(1.3,3,2.9))
SH=[('a1',0),('a2',W('01',5)-.05),('a3',W('01',8)-.1),('b',A('02')),('c',A('03')),('d',A('04')),('e1',A('05')),('e2',LN['05']['b']-.25),('f1',A('06')),('f2',W('06',3)-.05),('f3',W('06',5)-.05),('g',A('07')),('h1',A('08')),('h2',LN['08']['b']-.25),('i1',A('09')),('i2',W('09',4)-.05),('j1',A('10')),('j2',W('10',3)-.05),('k',A('11')),('l',A('12')),('m',A('13')),('n1',A('14')),('n2',W('14',3)-.05),('o1',A('15')),('o2',LN['15']['b']-.2),('p1',A('16')),('p2',W('16',3)+.15),('q1',A('17')),('q2',W('17',5)-.1),('r1',A('18')),('r2',W('18',3)-.1),('s',A('19')),('t1',A('20')),('t2',W('20',4)-.1),('u',A('21')),('v1',A('22')),('v2',W('22',2)-.05),('w1',A('23')-.15),('w2',LN['23']['b']+.35),('z',TL['total'])]
HO=house();LI={k:(v,v.energy) for k,v in HO['LI'].items()};man=adult();X,NX=HO['X'],HO['NX'];OFF=-60
PH,SC=phone_(['p%d'%i for i in range(10)]+['list'])
pl=bpy.data.lights.new('pl','AREA');pl.size=.25;pl.color=(.55,.74,1);po=bpy.data.objects.new('pl',pl);col.objects.link(po)
key=bpy.data.lights.new('key','AREA');ko=bpy.data.objects.new('key',key);col.objects.link(ko)
sp=bpy.data.lights.new('spot','SPOT');sp.spot_blend=.5;sp.color=(1,.94,.8);sp.shadow_soft_size=.03;so_=bpy.data.objects.new('spot',sp);col.objects.link(so_)
def aimo(o,p,t):o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def kl(p,t,e,c=(.55,.72,1),s=.8):aimo(ko,p,t);key.energy=e;key.color=c;key.size=s
def pli(p,t,e):aimo(po,p,t);pl.energy=e
def spot(p,t,e,s=.8):aimo(so_,p,t);sp.energy=e;sp.spot_size=s
def props(p,parts):
  e=empty(p,(0,0,OFF));[f(e) for f in parts];return e
# torch, hammer, box, photo, note, bank
TO=empty('to',(0,-.10,-.26),man['armRe'],(PI/2,0,0));cyl('f',.026,.17,(0,0,0),mat('tor','#22262e',.3,.5,coat=.7),p=TO);cyl('f',.042,.05,(0,0,.1),mat('tor2','#3a3e48',.35,.5),p=TO,r2=.05);cyl('f',.043,.006,(0,0,.128),mat('torl','#fff6d8',.3,emit=14),p=TO)
HM=empty('hm',(0,-.02,-.22),man['armRe'],(PI/2,0,0));cyl('h',.021,.62,(0,0,.16),mat('hmw','#c08a4a',.5,0,.1,20,.2,4),p=HM,bev=.004);box('hd',(.11,.30,.12),(0,0,.46),mat('hms','#7d858d',.3,.9,.1,20),.018,p=HM,seg=4)
BX=empty('bx',(HX,1.84,.80),None,(0,0,.12));tin=mat('tin','#2f6a63',.4,.5,.15,20,.25,6);box('b',(.36,.24,.17),(0,0,0),tin,.016,p=BX);box('bl',(.376,.256,.05),(0,0,.085),mat('tin2','#3c7d74',.4,.5,.15,20,.2,6),.014,p=BX);tex('lb','label',.27,.116,0,BX,(0,-.1225,-.015));box('la',(.05,.02,.05),(0,-.13,.075),brass,.008,p=BX)
PT=empty('pt',(0,0,OFF));box('pb',(.40,.004,.31),(0,.003,0),mat('pbw','#f4ecd8',.7,0,.1,30),.003,p=PT)
if os.path.exists('tx/foto.png'):tex('pi','foto',.365,.274,0,PT,(0,-.0005,0))
NO=empty('no',(0,0,OFF));tex('ni','note',.36,.40,0,NO);box('nb',(.36,.003,.40),(0,.0025,0),mat('nbk','#e6d5b0',.8),.001,p=NO)
DEB=[];q=random.Random(3)
for i in range(34):
  s=q.uniform(.03,.10);o=box('db',(s*1.7,s,s*.8),(0,0,OFF),HO['brk'] if i%3 else HO['wall'],.006,seg=1);a=q.uniform(0,6.28);r=HR*math.sqrt(q.random())*.9;DEB.append((o,HX+r*math.cos(a),HZ+r*math.sin(a),q.uniform(-1,1),q.uniform(-.6,1.4),q.uniform(.4,1.6),[q.uniform(-7,7) for _ in range(3)]))
TE=[sph('te',.0135,(0,0,0),mat('tear','#8fd6ff',.08,coat=1,emit=.25),(.8,.6,1.3),man['head']) for i in range(4)]
SM=mat('dust','#d9c9b0',1);DU_=[(sph('du',.006,(0,0,OFF),SM,sub=1),q.uniform(-.5,.5),q.uniform(-.3,.3),q.uniform(-.4,.4),q.random()) for i in range(40)]
# security camera
CAM=empty('cam',(2.1,1.2,2.38));box('cb',(.13,.26,.12),(0,-.04,0),white,.025,p=CAM,seg=4);cyl('cl',.046,.05,(0,-.18,0),black,(PI/2,0,0),CAM);cyl('cg',.032,.006,(0,-.207,0),mat('lens','#1a2c66',.04,coat=1),(PI/2,0,0),CAM);LED=sph('led',.011,(.044,-.174,.046),mat('led','#ff2010',.4,emit=14),p=CAM);cyl('cm',.02,.2,(0,.02,.14),steel,p=CAM)
# bank, its own set far away
BY=30
def bank():
  w=mat('bkW','#e8ebee',.6);r=mat('bkR','#b3202c',.45,coat=.4);box('f',(9,9,.1),(0,BY,-.05),mat('bkF','#c9ccd0',.18,0,.02,8,.06,1.5,coat=.5),0);box('w',(9,.1,4),(0,BY+2.3,2),w,0);box('w',(9,.1,4),(0,BY-4,2),w,0)
  for s in(-1,1):box('w',(.1,9,4),(s*3.2,BY,2),w,0)
  box('ce',(9,9,.1),(0,BY,3.2),w,0)
  for x in(-1.4,0,1.4):
    for y in(-2.4,-.4,1.3):box('cl',(.9,.3,.04),(x,BY+y,3.13),mat('bkL','#ffffff',.5,emit=5),.01)
  box('st',(9,.06,.35),(0,BY+2.23,2.35),r,.01);box('ct',(3.2,.5,.9),(0,BY+.55,.45),w,.03);box('ct2',(3.4,.62,.06),(0,BY+.55,.93),mat('bkT','#3b2a22',.3,coat=.6),.015);box('ct3',(3.22,.03,.25),(0,BY+.29,.55),r,.01)
  cv=bpy.data.curves.new('bt','FONT');cv.font=bpy.data.fonts.load('/tmp/claude-0/s/463259725042/scratchpad/work/m900.ttf');cv.body='BANCO';cv.size=.5;cv.align_x='CENTER';cv.extrude=.03;cv.materials.append(r);o=bpy.data.objects.new('bt',cv);col.objects.link(o);o.location=(0,BY+2.2,2.55);o.rotation_euler=(PI/2,0,0)
  e=empty('mon',(.40,BY+.52,1.22),None,(0,0,.5));box('m',(.50,.035,.33),(0,0,0),mat('bkM','#1d2026',.35,.3),.014,p=e);box('m2',(.47,.004,.30),(0,.02,0),mat('bkS','#cfe2ff',.4,emit=1.6),0,p=e);box('m3',(.06,.04,.2),(0,-.01,-.2),steel,.01,p=e)
  for x in(-2.5,2.5):cyl('pt',.2,.4,(x,BY+1.5,.2),white,r2=.25);[sph('lf',.17,(x+.18*math.cos(i*2.4),BY+1.5+.15*math.sin(i*2.4),.55+.1*i),leaf,(.5,.35,1.4),None,2,(.4*math.sin(i),.6*math.cos(i*2.4),0)) for i in range(8)]
  l=bpy.data.lights.new('bkl','AREA');l.energy=90;l.size=3;l.color=(.92,.96,1);o=bpy.data.objects.new('bkl',l);col.objects.link(o);o.location=(0,BY-1,3.0);return l
BKL=bank();gi=kid('boy',(0,BY+1.05,0),0,('#23406e','#23406e','#8a3d1e','#f0c09c'));gh=bpy.data.materials['hs#8a3d1e']
for s in(-1,1):box('lh',(.06,.24,.40),(s*.195,.06,.13),gh,.025,p=gi['head'],seg=4);box('gc',(.12,.05,.05),(s*.065,-.11,1.0),white,.012,(0,s*.4,0),gi['body'])
box('lb',(.38,.08,.42),(0,.19,.13),gh,.03,p=gi['head']);box('sc',(.06,.02,.16),(0,-.131,.92),mat('bkR','#b3202c'),.01,p=gi['body']);box('bdg',(.10,.01,.035),(.13,-.13,.86),white,.004,p=gi['body']);GH=gi
def sleep(G,x):
  h=x>.8;G['open'].scale=(1,1,max(.05,1-x))
  for o in G['open'].children:o.hide_render=h
  for o in G['closed'].children:o.hide_render=not h
def blink(G,t):sleep(G,1 if t%2.7<.09 else 0)
def stand(G,x,y,rot=0,z=0,br=1):
  G['root'].location=(x,y,z);G['root'].rotation_euler=(0,0,rot);T=NOW[0]
  for n in('legL','legR','armL','armR','armLe','armRe','head','body'):G[n].rotation_euler=(0,0,0)
  b=.018*br*math.sin(T*3.4+x);G['body'].location=(0,0,0);G['body'].scale=(1,1+b,1+b*.3);G['head'].rotation_euler=(.02*math.sin(T*3.2+1),0,.03*math.sin(T*1.7));G['armL'].rotation_euler[1]=-.05;G['armR'].rotation_euler[1]=.05
def arm(G,s,x,y=0,z=0,e=0):G['arm'+s].rotation_euler=(x,y,z);G['arm'+s+'e'].rotation_euler=(e,0,0)
def lie(G):G['root'].rotation_euler=(-PI/2+.16,0,0);stand_=G['root'];stand_.location=(X,-.12,.66)
def sit(G,x,y,rot,seat):stand(G,x,y,rot,seat-.53+.12);G['legL'].rotation_euler[0]=-1.5;G['legR'].rotation_euler[0]=-1.5
def at(o,p,r=(0,0,0),s=1):o.location=p;o.rotation_euler=r;o.scale=(s,)*3
def show(n):
  for k,o in SC.items():o.hide_render=k!=n
def vis(e,on):
  for o in e.children:o.hide_render=not on
def mood(l=1,m=1,f=1,n=0):
  for k,v in zip(('lamp','moon','fill','niche'),(l,m,f,n)):LI[k][0].energy=LI[k][1]*v*(1 if k in('lamp','niche') else 1.7)
  HO['LS'].data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2*l+.02
def buzz(t,a,d=.55):return .004*math.sin(t*170)*(a<=t<a+d)
def flash(t,T0):d=t-T0;return 0 if d<0 else max(math.exp(-d*9),.8*math.exp(-(d-.16)*9) if d>.16 else 0)
def cry(t,on):
  for i,o in enumerate(TE):
    s=-1 if i%2 else 1;u=(t*.6+i*.37)%1;z=.165-.125*u;x=s*(.066+.012*u);o.location=(x,hy(x,z,.004),z);o.hide_render=not on;k=min(1,u*5);o.scale=(.8*k,.6*k,1.4*k)
def held(n,t,a,x=0,y=.05,z=1.05,s=1.25): # phone held up, screen to us, face behind
  show(n);k=1-(1-min(1,(t-a)/.3))**3;at(PH,(x+buzz(t,a),y,z-.25*(1-k)),(-.08+.03*math.sin(t*2),.03*math.sin(t*1.7),.06*math.sin(t*1.3)),s)
DN={'c':'p1','d':'p2','e1':'p3','g':'p4','h1':'p5','n1':'p6','n2':'p7','o1':'p8','w1':'p9'}
def pose(f):
  t=f/FPS;NOW[0]=t;i=max(j for j in range(len(SH)-1) if t>=SH[j][1]);nm,a=SH[i];d=t-a;D=SH[i+1][1]-a;u=min(1,d/D);dk=(NX-.02,1.02,.60+.17)
  for o in(PH,PT,NO,*[z[0] for z in DEB],*[z[0] for z in DU_]):o.location=(0,0,OFF)
  bk=nm in('j1','j2','k','l','m');BKL.energy=90 if bk else 0;GH['root'].location=(0,BY+1.05,0) if bk else (0,0,OFF)
  for e in(TO,HM):vis(e,False)
  brk_=t>=dict(SH)['p2']+.28;HO['intact'].hide_render=brk_;HO['broken'].hide_render=not brk_;vis(BX,dict(SH)['p2']<t<dict(SH)['r1']);vis(HO['pic'],t<A('16')-.02);mood(0,1,1,0);pl.energy=key.energy=sp.energy=0;cry(t,False);blink(man,t);face(man,'sad',.02,.35)
  HO['C1'].hide_render=not(nm=='a1' and d<W('01',4)+.1);HO['C2'].hide_render=not HO['C1'].hide_render;HO['DL'].hide_render=nm not in('a1','a2','a3','b','c','d');HO['DU'].hide_render=not HO['DL'].hide_render
  for k,b in enumerate(HO['LK']):b.location[1]=.06
  for o,x,p,v,y in HO['RAIN']:z=2.2-((t*v+p*3)%1.3);o.location=(x-.03*z,y,z)
  for o,x,p,v in HO['DRP']:o.location=(x,1.535,2.06-((t*v*(1+.8*math.sin(t*2+p*9)**2)*.6+p)%1.0))
  fl=sum(flash(t,T0) for T0 in(LN['05']['b']-.15,LN['08']['b']+.1,LN['15']['b'],W('06',5)+.3));HO['LI']['moon'].energy*=1+9*fl
  [setattr(o,'hide_render',False) for o in HO['bars']]
  if nm=='a1':
    lie(man);man['legL'].rotation_euler=man['legR'].rotation_euler=(0,0,0);man['head'].rotation_euler=(0,0,-.15);arm(man,'R',0);arm(man,'L',0);man['body'].rotation_euler=(0,0,0);man['body'].location=(0,0,0);sleep(man,1);face(man,'sad',0,0);at(PH,dk,(-.22,0,.05));show('p0');PH.location.z=dk[2];[setattr(o,'hide_render',True) for o in SC.values()];PH.location=(0,0,OFF);mood(0,1.5,1.1);kl((-.6,-.4,2.1),(X,1.0,.8),16);man['head'].rotation_euler=(-.1,0,.75);L((.02,.12,1.16),(-.10,.48,.94),(-.92,1.16,.78),(-.62,1.18,.72),(20,25),(1.25,.78),u,3.6,(-7,-2))
  elif nm=='a2':
    lie(man);man['body'].rotation_euler=(0,0,0);man['legL'].rotation_euler=man['legR'].rotation_euler=(0,0,0);arm(man,'R',0);arm(man,'L',0);sleep(man,1 if d<.3 else 0);face(man,'sad',.02,.3);man['head'].rotation_euler=(-.1,0,-.1+.75*sm(d,.35,.7));at(PH,dk,(-.22,0,.05));show('p0');mood(0,1,.8);pli((NX-.15,.95,1.15),(X,1.05,.85),6);L((-1.02,.42,1.86),(-1.22,.68,1.62),(X,1.03,.86),(X+.03,1.06,.86),25,(1.15,.85),u,2.6,(12,3))
  elif nm in('a3','b','c','d'):
    n='p0' if nm in'a3b' else DN[nm];show(n);at(PH,(dk[0]+buzz(t,a) if nm!='b' else dk[0],dk[1],dk[2]),(-.22,buzz(t,a)*3,.10));pli((dk[0],.85,1.0),(X,1.1,.9),6);mood(0,1,.6);face(man,'sad' if nm!='d' else 'open',.02,.35)
    if nm=='d':sit(man,X,1.06,.5,.60);arm(man,'L',-.9,0,0,-.6);arm(man,'R',-.9,0,0,-.6);HO['DL'].hide_render=True;HO['DU'].hide_render=False
    else:
      lie(man);man['body'].rotation_euler=(0,0,0);man['legL'].rotation_euler=man['legR'].rotation_euler=(0,0,0);arm(man,'R',0);arm(man,'L',0);man['head'].rotation_euler=(-.25,0,.75)
    P={'a3':((-.12,.28,.86),(-.30,.46,.82)),'b':((-.34,.46,.80),(-.45,.60,.74)),'c':((-.20,.40,.66),(-.40,.52,.70)),'d':((-.16,.34,1.0),(-.34,.48,.86))}[nm];zt=.79 if nm!='b' else .74
    L(P[0],P[1],(dk[0]-.02,1.02,.79),(dk[0]-.01,1.02,zt),(26,29),(.85,.60) if nm!='b' else (.58,.42),u,2.6,{'a3':(4,0),'b':(0,-3),'c':(-7,-2),'d':(7,2)}[nm])
  elif nm=='e1':
    sit(man,X,.75,.45,.60);held('p3',t,a,-1.02,.14,1.10,1.0);arm(man,'R',-1.2,0,.1,-.2);arm(man,'L',-1.2,0,-.1,-.2);face(man,'open',.02,.35);mood(0,1,.6);pli((-1.05,.25,1.15),(X,.8,1.35),6);L((-.80,-.52,1.16),(-.90,-.36,1.14),(-1.05,.14,1.10),(-1.04,.14,1.08),27,(.72,.52),u,2.4,(-6,-2))
  elif nm=='e2':
    sit(man,X,.80,.45,.60);face(man,'sad',.028,.45);sleep(man,0);man['head'].rotation_euler=(0,0,.8*sm(u,.25,.6));arm(man,'R',-.9,0,0,-.5);arm(man,'L',-.9,0,0,-.5);mood(0,1.1,.8);pli((-1.1,.2,1.0),(X,.8,1.35),5);L((-.55,-.55,1.05),(-.85,-.10,1.28),(X+.1,.8,1.30),(X+.06,.78,1.36),24,(1.6,1.0),u,2.8,(-9,-3))
  elif nm=='f1':
    for k,b in enumerate(HO['LK']):b.location[1]=.06+.10*sm(d,.12+k*.27,.22+k*.27)-.10
    stand(man,1.72,-.95,PI/2+.15);man['root'].rotation_euler=(0,0,PI/2);arm(man,'R',-1.5-.1*math.sin(d*18),0,-.1,-.1);mood(.8,1,.9);kl((1.2,-1.9,1.9),(2.3,-.9,1.3),26,(1,.75,.5));L((1.62,-1.75,1.46),(1.86,-1.42,1.38),(2.34,-.86,1.28),(2.32,-.82,1.34),25,(1.15,.75),u,2.8,(-8,2))
  elif nm=='f2':
    CAM.rotation_euler=(.35,0,-.5+.4*math.sin(d*3-1));mood(.7,1,.9);stand(man,1.2,-.4,0);kl((1.3,.0,1.9),(2.1,1.2,2.4),14,(.6,.75,1));L((1.55,.28,2.02),(1.80,.52,2.15),(2.1,1.15,2.38),(2.1,1.1,2.38),26,(1.05,.75),u,2.6,(9,2))
  elif nm=='f3':
    sit(man,X,.95,0,.60);arm(man,'L',-1.15,0,-.55,-.5);arm(man,'R',-1.15,0,.55,-.5);face(man,'sad',.026,.4);sleep(man,.45 if math.sin(t*3)>-.5 else 0);mood(1,1,.6);at(PH,dk,(-.22,0,.05));show('p3');[setattr(o,'hide_render',True) for o in SC.values()];L((X+.55,-1.15,1.62),(X+.18,-.45,1.40),(X,.9,1.05),(X,.9,1.22),22,(2.1,1.45),u,3,(6,-2))
  elif nm in('g','h1','n1','n2','o1','w1'):
    n=DN[nm];P={'g':(.5,.5,0),'h1':(.2,-.2,.0),'n1':(-.3,.3,0),'n2':(.55,.1,0),'o1':(.6,.45,0),'w1':(1.1,1.0,0)}[nm];x,y=P[0],P[1]
    if nm=='w1':
      sit(man,1.10,1.18,0,.13);z=.62;yy=.42;mood(1,.7,.7,1);face(man,'open',.02,.45);cry(t,True);pli((1.1,.5,.7),(1.1,1.0,.95),3);kl((.3,.1,1.3),(1.1,1.1,.9),12,(1,.72,.42))
    else:
      stand(man,x,y,0);z=1.07;yy=y-.62;face(man,'open' if nm in('g','o1') else 'sad',.024,.38);mood(0 if nm!='n1' else .5,1,.7);pli((x,yy+.1,1.1),(x,y,1.25),5);kl((x-1,y-1.2,1.8),(x,y,1.1),9)
    arm(man,'L',-1.0,0,-.1,-.5);arm(man,'R',-1.0,0,.1,-.5);held(n,t,a,x+.0,yy,z,1.1);s=-1 if nm in('g','n2') else 1
    L((x+.30*s,yy-.84,z+.16),(x+.08*s,yy-.56,z+.02),(x,yy,z+.02),(x,yy,z-.03),27,(.86,.57),u if nm!='w1' else sm(u,0,.7),2.2,(7*s,-1*s))
  elif nm=='h2': # watched from the corner
    stand(man,.35,-.3,0);an=d*3;man['root'].rotation_euler[2]=.9*math.sin(d*2.6);man['head'].rotation_euler=(0,0,.7*math.sin(d*4.2));arm(man,'L',-.7,0,0,-.9);arm(man,'R',-.7,0,0,-.9);face(man,'open',.026,.4);mood(0,1.2,1);L((2.15,1.15,2.42),(1.85,.85,2.32),(.35,-.3,.8),(.35,-.3,.95),18,(2.6,2.2),u,4,(-10,-4))
  elif nm=='i1': # under the bed
    stand(man,-.05-.25*(1-sm(u,0,.4))*-1,.12,0);man['root'].rotation_euler=(0,0,-PI/2);man['body'].location=(0,0,.16);man['body'].rotation_euler=(1.46,0,0);man['head'].rotation_euler=(-1.32,0,.06*math.sin(t*4));arm(man,'R',-2.7,-.2,0,-.2);arm(man,'L',-2.4,.35,0,-.7);man['root'].location=(1.10-.12*sm(u),.12,0);[setattr(o,'hide_render',True) for o in HO['bars']];vis(TO,True);face(man,'open',.02,.35);mood(0,1,.9);spot((-.15,-.05,.22),(-1.8,.2+.5*math.sin(t*3),.1),26,.9);pli((-.62,.3,.08),(.0,.12,.35),3);L((-1.85,.42,.12),(-1.66,.32,.13),(0,.12,.27),(0,.12,.29),22,(1.8,1.6),u,3,(-5,3))
  elif nm=='i2':
    stand(man,.35,-.2,0);an=ls(-1.1,1.2,u);vis(TO,True);arm(man,'R',-1.45,0,.1,-.05);arm(man,'L',-.3);R0=an*.9+.5*math.sin(d*4);man['root'].rotation_euler[2]=R0;dx,dy=math.sin(R0),-math.cos(R0);face(man,'open',.024,.35);mood(0,1,1);spot((.35+dx*.55-dy*-.3,-.2+dy*.55,1.0),(.35+dx*3,-.2+dy*3,1.1),55,.7);p=(.35+1.75*math.sin(an),-.2-1.75*math.cos(an),.75);L(p,p,(.35,-.2,1.05),(.35,-.2,1.05),18,1.7,0,3.5,(ls(-6,6,u),)*2)
  elif nm=='j1':
    k=sm(u,0,.7);stand(man,ls(.25,-.10,k),BY+ls(-2.6,-.10,k),PI);r=t*13;w=1-k;man['root'].location.z=.05*abs(math.sin(r))*w;man['legL'].rotation_euler[0]=.8*math.sin(r)*w;man['legR'].rotation_euler[0]=-.8*math.sin(r)*w;arm(man,'L',ls(-.9*math.sin(r),-1.25,k),0,0,-.5);arm(man,'R',ls(.9*math.sin(r),-1.25,k),0,0,-.5);man['root'].rotation_euler=(0,0,PI);face(man,'open',.024,.35);stand(GH,-.28,BY+1.05,0);face(GH,'smile');L((.55,BY+2.05,1.35),(.42,BY+1.85,1.42),(.0,BY-.9,1.0),(-.06,BY-.1,1.2),22,(2.9,1.95),u,3.4,(6,0))
  elif nm in('j2','k','m'):
    stand(GH,-.06,BY+1.02,.20);talk=(nm!='j2') and any(w[0]<=t<=w[1] for w in LN['11' if nm=='k' else '13']['words']) and math.sin(t*20)>-.3;blink(GH,t+1);c=sm(u,.35,.7) if nm=='j2' else 1;face(GH,'smile' if nm=='j2' and u<.3 else 'open' if talk or (nm=='j2' and u>.55) else 'sad',.024*c,.40*c);GH['head'].rotation_euler=(.06,0,.35*(1-sm(u,.55,.8)) if nm=='j2' else (.3 if nm=='k' and u<.4 else -.05)+.04*math.sin(t*3));arm(GH,'L',-.95,0,-.1,-.5);arm(GH,'R',-.95,0,.1,-.5);BKL.energy=90-62*(c if nm=='j2' else 1);kl((.30,BY+.62,1.25),(-.06,BY+1.0,1.3),3.2*c+1,(.75,.87,1),.4);stand(man,-.55,BY-.15,PI)
    if nm=='j2':L((-.40,BY-.42,1.42),(-.16,BY-.02,1.36),(.0,BY+1.0,1.22),(-.05,BY+1.0,1.27),25,(1.5,1.05),u,2.8,(-5,1))
    elif nm=='k':L((.10,BY-.30,1.30),(.02,BY-.02,1.30),(-.02,BY+1.0,1.22),(-.05,BY+1.0,1.26),27,(1.3,1.04),u,2.6,(4,-1))
    else:L((-.10,BY-.02,1.28),(-.07,BY+.30,1.28),(-.06,BY+1.0,1.24),(-.06,BY+1.0,1.26),30,(1.0,.70),u,2.3,(-4,1))
  elif nm=='l':
    stand(man,-.05,BY-.10,PI);face(man,'open' if t<LN['12']['b'] else 'sad',.026,.42);man['head'].rotation_euler=(.03,0,0);stand(GH,-.5,BY+1.25,0);BKL.energy=45;arm(man,'L',-1.2,0,0,-.5);arm(man,'R',-1.2,0,0,-.5);kl((.5,BY+.8,1.7),(-.05,BY,1.3),9,(.8,.9,1));L((.16,BY+.95,1.20),(.03,BY+.62,1.28),(-.05,BY-.1,1.24),(-.05,BY-.1,1.27),27,(1.05,.70),u,2.4,(5,-1))
  elif nm=='o2': # the wall
    stand(man,.55,.15,0);k=sm(u,.02,.35);man['root'].rotation_euler[2]=PI*.80*k;man['head'].rotation_euler=(0,0,.35*k);arm(man,'R',-.5,0,0,-.4);arm(man,'L',-.1);mood(0,1.1,.7);kl((1.1,-.3,1.9),(HX,1.5,1.1),12,(.6,.75,1));L((.10,-1.35,1.25),(.95,.10,1.15),(.9,.9,1.1),(HX,1.5,1.12),(20,24),(2.2,1.45),sm(u,.1,1),3.5,(-5,0))
  elif nm=='p1':
    k=sm(u,.15,.75);stand(man,1.36,.62,PI);vis(HM,True);arm(man,'R',ls(-.5,-3.0,k),0,-.05,-.35);arm(man,'L',ls(-.5,-2.6,k),0,.1,-.4);face(man,'sad',.0,-.3);man['body'].rotation_euler[0]=-.12*k;mood(1,1,.8);kl((.4,-.2,1.9),(1.3,.6,1.2),14,(1,.72,.45));L((2.25,1.28,.75),(2.05,1.30,.85),(1.36,.6,1.15),(1.38,.62,1.45),19,(1.15,1.0),u,3.5,(9,3))
  elif nm=='p2': # from inside the wall
    h=.28;k=min(1,d/h);stand(man,1.36,.66,PI);vis(HM,True);post=max(0,d-h);arm(man,'R',ls(-3.0,-1.35,k**3),0,-.05,-.1);arm(man,'L',ls(-2.6,-1.2,k**3),0,.1,-.2);face(man,'open' if post>.25 else 'sad',.01,-.2 if post<.3 else .3);mood(1,1,1);kl((1.42,-.5,1.7),(1.4,.8,1.1),30,(1,.85,.65));s=.05*math.exp(-post*5)*math.sin(post*55) if post else 0
    if post:
      for o,x,z,vx,vz,vy,r in DEB:
        y=1.60+vy*post*1.2;zz=z+vz*post-3.2*post*post;y=min(y,2.10);o.location=(x+vx*post*.5,y,max(.74,zz));o.rotation_euler=[v*post for v in r]
    vis(BX,False);L((HX+s,2.12,1.12+s),(HX+s,2.06,1.14+s),(HX,1.2,1.10),(HX-.02,.8,1.20),16,(1.2,1.35),u,4,(-4,2))
    for o,x,y,z,p in DU_:
      if post:o.location=(HX+x*.9,1.5+.5*p*min(1,post*2)+y*.4,1.15+z*.8+.05*math.sin(t+p*9))
  elif nm in('q1','q2'):
    stand(man,.98,.62,PI-.5);man['head'].rotation_euler=(.18,0,-.05);vis(TO,True);arm(man,'R',-1.35,0,0,-.1);mood(.8,1,.7,.5 if nm=='q1' else .9);face(man,'open',.02,.3);spot((1.18,.75,1.32),(HX,1.8,.86),28,.55)
    for o,x,z,vx,vz,vy,r in DEB[:22]:o.location=(x+vx*.35,1.22+vy*.14,.035);o.rotation_euler=r
    for o,x,y,z,p in DU_:o.location=(HX+x*.6,1.3+y,1.05+z*.7+.06*math.sin(t*.8+p*9))
    if nm=='q1':L((1.95,-.30,1.42),(1.72,.36,1.28),(1.25,1.5,1.05),(HX-.02,1.7,1.0),(20,24),(2.0,1.4),u,3.4,(6,0))
    else:L((1.30,1.02,1.05),(1.39,1.24,.93),(HX,1.75,.86),(HX,1.74,.83),25,(.76,.52),u,2.4,(5,0))
  elif nm in('r1','r2'):
    sit(man,1.10,1.18,0,.13);arm(man,'L',-1.15,0,-.15,-.35);arm(man,'R',-1.15,0,.15,-.35);face(man,'sad',.02,.4);mood(1,.8,.7,1);z=.66;k=1-(1-min(1,d/.35))**3 if nm=='r1' else 1;at(PT,(1.10,.44,z-.3*(1-k)),(-.12+.02*math.sin(t*2),.03*math.sin(t*1.6),.03*math.sin(t*1.2)),1.05);kl((.4,-.5,1.4),(1.1,.5,.7),15,(1,.78,.5));man['head'].rotation_euler=(.2,0,0)
    if nm=='r1':L((1.40,-.62,1.05),(1.22,-.42,.90),(1.1,.7,.80),(1.1,.5,.74),25,(1.35,.92),u,2.5,(5,0))
    else:L((1.14,-.22,.74),(1.09,.08,.67),(1.1,.44,.67),(1.1,.44,.675),(30,33),(.68,.38),u,4,(0,-2))
  elif nm in('s','t1'):
    sit(man,1.10,1.18,0,.13);arm(man,'L',-1.15,0,-.15,-.35);arm(man,'R',-1.15,0,.15,-.35);face(man,'sad',.02,.45);mood(1,.8,.7,1);man['head'].rotation_euler=(.2,0,0);z=.66;k=1-(1-min(1,d/.35))**3 if nm=='s' else 1;at(NO,(1.10,.42,z-.3*(1-k)),(-.12+.02*math.sin(t*2),.02*math.sin(t*1.6),.03*math.sin(t*1.2)),1);kl((.4,-.6,1.4),(1.1,.5,.7),15,(1,.8,.55))
    if nm=='s':L((.82,-.55,.95),(.94,-.40,.86),(1.1,.6,.74),(1.1,.5,.72),25,(1.15,.95),u,2.5,(-5,0))
    else:L((1.04,-.34,.72),(1.10,-.18,.68),(1.1,.42,.665),(1.1,.42,.665),27,(.78,.61),u,4,(-3,1))
  elif nm=='t2':
    sit(man,1.10,1.18,0,.13);arm(man,'L',-1.0,0,-.2,-.9);arm(man,'R',-1.0,0,.2,-.9);face(man,'sad',.022,.5);cry(t,True);mood(1,.8,.7,1);man['head'].rotation_euler=(.10,0,.03);at(PT,(1.10,.78,.58),(-.9,0,0),.9);kl((.4,.0,1.2),(1.1,1.1,.95),13,(1,.72,.42));L((1.32,.18,.98),(1.16,.42,.98),(1.1,1.05,.94),(1.1,1.05,.97),27,(.92,.66),u,2.4,(4,-1))
  elif nm=='u':
    sit(man,1.10,1.18,0,.13);arm(man,'L',-1.0,0,-.1,-.5);arm(man,'R',-1.0,0,.1,-.5);face(man,'open' if u>.5 else 'sad',.022,.42);mood(.8,.8,.7,1);held('list',t,a,1.10,.42,.66,1.2);pli((1.1,.5,.7),(1.1,1.0,.95),3);kl((.3,.1,1.3),(1.1,1.1,.9),9,(1,.72,.42));L((1.30,-.50,.86),(1.13,-.16,.70),(1.1,.42,.68),(1.1,.42,.64),27,(.95,.60),u,2.4,(6,0))
  elif nm=='v1':
    sit(man,1.10,1.18,0,.13);face(man,'sad',.02,.4);man['head'].rotation_euler=(0,0,-.9);mood(1,.8,.7,1);L((-.06,.58,.80),(-.24,.82,.70),(-.42,1.2,.64),(-.40,1.2,.63),(28,32),(.74,.44),u,2.4,(5,0))
  elif nm=='v2':
    sit(man,1.10,1.18,0,.13);face(man,'open' if u>.25 else 'sad',.026,.4);sleep(man,0);cry(t,True);arm(man,'L',-1.0,0,-.2,-.9);arm(man,'R',-1.0,0,.2,-.9);at(PT,(1.10,.80,.56),(-.9,0,0),.9);mood(1,.8,.7,1);show('p0');at(PH,(.62+buzz(t,a+.15,1.2)*2,.62,.045),(-PI/2,0,.35+buzz(t,a+.15,1.2)*6),1);pli((.66,.62,.25),(1.1,1.1,.95),4*sm(d,.15,.25));man['head'].rotation_euler=(.25*sm(u,.15,.4),0,-.5*sm(u,.15,.4));kl((.3,.1,1.3),(1.1,1.1,.9),9,(1,.72,.42));L((.30,-.30,.42),(.48,-.10,.50),(.80,.85,.45),(.88,.9,.55),21,(1.25,1.05),u,3.2,(-6,0))
  else: # w2: he smiles, hugging the picture
    sit(man,1.10,1.18,0,.13);face(man,'smile',.018,.35);cry(t,True);sleep(man,1 if d>1.0 else 0);arm(man,'L',-1.0,0,-.65,-.9);arm(man,'R',-1.0,0,.65,-.9);man['head'].rotation_euler=(.10*sm(d,.6,1.2),0,.12*sm(d,.6,1.2));at(PT,(1.10,.90,.50),(-.15,0,.03),.85);mood(1.2,.8,.9,2);show('p9');at(PH,(.70,.66,.045),(-PI/2,0,.35));kl((.3,-.1,1.4),(1.1,1.1,.9),14,(1,.72,.42));L((1.12,.12,.86),(.98,-1.05,1.02),(1.1,1.05,.93),(1.18,1.2,.92),(25,21),(.95,2.15),sm(u,0,1),3.2,(2,-2))
if __name__=='__main__':
  t0=time.time()
  for f in FR:
    p=f'{OUT}/{f:04d}.png'
    if os.path.exists(p):continue
    pose(f);sc.render.filepath=p;bpy.ops.render.render(write_still=True);print('F',f,round(time.time()-t0,1),flush=True)
