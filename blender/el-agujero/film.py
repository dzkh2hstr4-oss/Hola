import sys,os,time,json
from room import *
import lib
OUT=sys.argv[1];a_=sys.argv[2];FR=[int(x) for x in a_.split(',')];SPP,PCT,THR=map(int,sys.argv[3:6]);FPS=24
setup(SPP,PCT,THR);sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;camset();_look=look;NOW=[0];_face=face
def face(G,m,bz=0,br=0):_face(G,m,bz,-br)
TL=json.load(open('tl.json'));LN={l['id']:l for l in TL['lines']};A=lambda i:LN[i]['a'];W=lambda i,k:LN[i]['words'][k][0]
PI=math.pi;OFF=-80
def ls(a,b,t):return a+(b-a)*t
def sm(t,a=0,b=1):t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
def v3(a,b,t):return tuple(ls(x,y,t) for x,y in zip(a,b))
def look(p,t_,lens,foc,f=2.8,roll=0,h=1):
  T=NOW[0];h*=.009*foc**.6;n=lambda a,b,c:math.sin(T*a+b)*.6+math.sin(T*c+b*2)*.4
  _look((p[0]+h*n(1.9,0,4.3),p[1]+h*.5*n(1.4,4,3.1),p[2]+h*n(2.3,1,5.1)),(t_[0]+h*.5*n(1.6,2,3.9),t_[1],t_[2]),lens,foc,f,roll+.35*n(1.3,3,2.9))
def L(p0,p1,t0,t1,lens,foc,u,f=2.8,r=(0,0),h=1):k=sm(u);R_=lambda x:ls(x[0],x[1],k) if isinstance(x,tuple) else x;look(v3(p0,p1,k),v3(t0,t1,k),R_(lens),R_(foc),f,ls(r[0],r[1],u),h)
def spring(u,k=7,w=16):return 1-math.exp(-k*max(0,u))*math.cos(w*max(0,u))
def sleep(G,x):
  G['open'].scale=(1,1,max(.05,1-x));h=x>.8
  for o in G['open'].children:o.hide_render=h
  for o in G['closed'].children:o.hide_render=not h
SH=[('a1',0),('a2',W('01',6)-.05),('b1',A('02')),('b2',W('02',5)-.08),('c',A('03')),('d',A('04')),('e',A('05')-.05),('f',A('06')),('g',A('07')-.05),('h',A('08')),('i',A('09')),('j',A('10')-.05),('k',A('11')),('l',A('12')),('m',A('13')-.08),('n1',A('14')),('n2',W('14',5)-.05),('o',A('15')),('p',A('16')),('q',A('17')-.1),('r',A('18')),('s',W('18',10)-.08),('t',A('19')),('u',A('20')),('v',A('21')-.1),('z',TL['total'])]
ROOM=bedroom();inst(ROOM,0);inst(ROOM,DZ);LOW=[inst(ROOM,-DZ*k) for k in(1,2,3)]
def mk():
  b=set(bpy.data.objects);G=kid('boy')
  for o in G['snow'].children:o.hide_render=True
  for o in list(G['root'].children_recursive):
    if o.name.split('.')[0] in('bag','bg2','bs'):bpy.data.objects.remove(o)
  return G,b
boy,_=mk();C3,_=mk();BB,b0=mk();BC=grab('BOYB',b0);LB=[inst(BC,-DZ*k) for k in(1,2,3)]
def torch(G):
  e=empty('fl',(0,-.10,-.26),G['armRe'],(PI/2,0,0));cyl('f',.026,.17,(0,0,0),mat('tor','#e2372f',.3,coat=.7),p=e);cyl('f',.042,.05,(0,0,.1),mat('tor2','#2a2c33',.35,.5),p=e,r2=.05);cyl('f',.043,.006,(0,0,.128),mat('torl','#fff6d8',.3,emit=14),p=e);return e
T1,T2,T3=torch(boy),torch(BB),torch(C3)
for o in [T2,*T2.children]:
  col.objects.unlink(o) if o.name in col.objects else None
  if o.name not in BC.objects:BC.objects.link(o)
sp=bpy.data.lights.new('spot','SPOT');sp.spot_size=.9;sp.spot_blend=.5;sp.color=(1,.95,.82);sp.shadow_soft_size=.03;so=bpy.data.objects.new('spot',sp);col.objects.link(so)
def aim(p,t,e,size=.9):so.location=p;so.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();sp.energy=e;sp.spot_size=size
key=bpy.data.lights.new('key','AREA');key.size=1.2;ko=bpy.data.objects.new('key',key);col.objects.link(ko)
def kl(p,t,e,c=(1,.9,.76),s=1.2):ko.location=p;ko.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();key.energy=e;key.color=c;key.size=s
abyss=cyl('aby',.7,.01,(HX,HY,-.30),mat('abys','#000000',1),v=48);plug=cyl('plug',.62,.01,(HX,HY,RH-.004),bpy.data.materials['ceilw'],v=48)
box('upc',(5,5,.05),(0,-.9,DZ+RH),bpy.data.materials['ceilw'],0)
SW=sandwich();SW2=sandwich();PL=plate();PL2=plate()
pap=mat('pap','#fdf8ea',.85,0,.1,40);lin_=mat('papl','#9cc4ec',.8);rl_=mat('papr','#ec8a8a',.8)
def note(txt,size,w=.42,h=.30,deco=None):
  e=empty('note',(0,0,OFF));V=[];Fc=[];N=14
  for j in range(N+1):
    for i in range(N+1):
      x=-w/2+w*i/N;z=-h/2+h*j/N;V.append((x,.010*math.sin(x*9)*math.cos(z*7)+.02*(abs(x)/w*2)**3,z))
  for j in range(N):
    for i in range(N):k=j*(N+1)+i;Fc.append((k,k+1,k+N+2,k+N+1))
  o=obj('np',V,Fc,pap,None,parent=e,smooth=False);o.data.polygons.foreach_set('use_smooth',[True]*len(Fc));s=o.modifiers.new('s','SOLIDIFY');s.thickness=.002
  T=[paper_text(t,size,e,z,x=0,y=-.014) for t,z in txt];
  if deco=='pick':
    for a in(0,1):
      c=cyl('pk',.03,.006,(.145,-.016,-.095),mat('pick','#6f9a2c',.35),(PI/2,0,0),e) if a==0 else None
    for r in(.785,-.785):box('x',(.095,.004,.01),(.145,-.021,-.095),red,.002,(0,r,0),e)
  if deco=='yel':box('yy',(.17,.003,.055),(0,-.014,-.085),mat('cray','#f6b81e',.8,0,.5,70),.01,(0,.05,0),e)
  return e,T
N1,_=note([('Sin pepinillo,',.045),('por favor',-.025)],.072,deco='pick');N2,T2x=note([('¿Quién eres?',0)],.078);N3,_=note([('Tengo 8 años.',.045),('¿Y tú?',-.045)],.078);N4,T4x=note([('¿De qué color',.05),('es tu cuarto?',-.04)],.068);N5,_=note([('Es amarillo',.04)],.082,deco='yel');N6,T6x=note([('¿Tienes miedo?',0)],.074);N7,_=note([('Solo cuando',.085),('oigo ruidos',.0),('arriba',-.085)],.084,.42,.34)
NT=[N1,N2,N3,N4,N5,N6,N7]
pen=empty('pen',(0,0,OFF));cyl('p',.011,.17,(0,0,.105),yel,p=pen,v=6);cyl('p',.011,.025,(0,0,.0075),mat('woodp','#e8c392'),(PI,0,0),pen,6,0,.002);cyl('p',.0115,.02,(0,0,.20),red,p=pen)
pln=obj('pln',[(0,-.17,0),(-.11,.12,.02),(-.012,.12,.015),(0,.12,-.05),(.012,.12,.015),(.11,.12,.02)],[(0,2,1),(0,3,2),(0,4,3),(0,5,4)],pap,smooth=False);pln.location=(0,0,OFF)
CR=[];qq=random.Random(4)
for i in range(26):o=sph('cr',1,(0,0,OFF),bpy.data.materials['crumb'] if 'crumb' in bpy.data.materials else white);CR.append((o,qq.uniform(-.3,.3),qq.uniform(-.3,.3),qq.uniform(0,1),qq.uniform(.004,.011)))
LG={k:(bpy.data.lights[k],bpy.data.lights[k].energy) for k in('lamp','moonl','filll')}
def mood(l=1,m=1,f=1):
  for k,v in zip(('lamp','moonl','filll'),(l,m,f)):LG[k][0].energy=LG[k][1]*v
def stand(G,x,y,rot,z=0):
  G['root'].location=(x,y,z);G['root'].rotation_euler=(0,0,rot);T=NOW[0]
  for n in('legL','legR','armL','armR','armLe','armRe','head','body'):G[n].rotation_euler=(0,0,0)
  b=.018*math.sin(T*3.2+x);G['body'].location=(0,0,0);G['body'].scale=(1,1+b,1+b*.3);G['head'].rotation_euler=(.02*math.sin(T*3.2+1),0,.03*math.sin(T*1.7));G['armL'].rotation_euler[1]=-.05-.02*math.sin(T*3);G['armR'].rotation_euler[1]=.05+.02*math.sin(T*3)
def prone(G,hd=-1.0,z=0,back=.98,yaw=0): # lying on his tummy, head over the hole
  stand(G,HX,HY+HR+back,0,z);b=.01*math.sin(NOW[0]*3);G['body'].location=(0,0,.17);G['body'].rotation_euler=(1.43,0,0);G['head'].rotation_euler=(hd,0,yaw);arm(G,'L',-2.2,.35,0,-.9);arm(G,'R',-2.2,-.35,0,-.9);w=.25*math.sin(NOW[0]*4);G['legL'].rotation_euler[0]=.15+w*.5+.1;G['legR'].rotation_euler[0]=.25-w*.5
def arm(G,s,x,y=0,z=0,e=0):G['arm'+s].rotation_euler=(x,y,z);G['arm'+s+'e'].rotation_euler=(e,0,0)
def at(o,p,r=(0,0,0),s=1):o.location=p;o.rotation_euler=r;o.scale=(s,)*3
def tor(e,on):
  for o in e.children:o.hide_render=not on
def crumbs(p,d,n=26,sp_=1,v=1.2):
  for i,(o,x,y,ph,s) in enumerate(CR[:n]):
    q=d*1.0-ph*.5
    if q>0:o.location=(p[0]+x*sp_,p[1]+y*sp_,max(.01,p[2]-v*q*q*2));o.scale=(s,s,s)
def write(T,lines,u):
  n=int(sum(map(len,lines))*min(1,max(0,u)))
  for o,l in zip(T,lines):o.data.body=l[:max(0,n)] or ' ';n-=len(l)
LINES4=('¿De qué color','es tu cuarto?')
H=(HX,HY,0)
def pose(f):
  t=f/FPS;NOW[0]=t;i=max(j for j in range(len(SH)-1) if t>=SH[j][1]);nm,a=SH[i];d=t-a;D=SH[i+1][1]-a;u=min(1,d/D)
  for o in(SW,SW2,PL,PL2,pen,pln,*NT,*[c[0] for c in CR],boy['root'],C3['root']):o.location=(0,0,OFF);o.scale=(1,1,1)if o not in[c[0] for c in CR] else (.01,)*3
  for o in LOW+LB:o.hide_render=True
  for o in(T1,T3):tor(o,False)
  abyss.hide_render=False;plug.hide_render=t>=A('18');mood();sp.energy=0;kl((1.6,-2.4,1.9),(0,0,1),38);face(boy,'smile');sleep(boy,1 if (t%2.4)<.09 else 0)
  low=lambda *k:[setattr(o,'hide_render',False) for j,o in enumerate(LOW) if j in k]
  if nm=='a1':
    stand(boy,-.06,.34,0);arm(boy,'R',-1.35-.08*math.sin(t*5),0,.10,-.1);boy['head'].rotation_euler=(.42,0,-.1);boy['body'].rotation_euler[0]=.10;at(SW,(-.34,-.28,.80+.015*math.sin(t*5)),(.15,0,.5),1.25);L((.95,-2.3,.34),(.52,-1.75,.52),(0,-.15,.62),(-.05,-.15,.68),21,(2.3,1.75),u,3.2,(-7,-3))
  elif nm=='a2': # from inside the hole
    stand(boy,-.02,.10,0);boy['body'].rotation_euler[0]=.42;arm(boy,'R',-1.2,0,-.25,-.25);arm(boy,'L',-.2,-.3);boy['head'].rotation_euler=(.55,0,0);q=max(0,d-1.25);z=.62-.9*q-1.5*q*q;at(SW,(-.05,-.48,z),(1.3+q*5,q*3,.4+q*2),1.15);kl((.5,-1.2,.6),(0,0,1.2),26);abyss.hide_render=True;L((.10,-.62,-.95),(.02,-.56,-.78),(-.02,-.34,1.0),(-.02,-.34,1.0),17,(1.9,1.7),u,4,(6,-4));mood(1,.7,.7)
  elif nm=='b1': # into the black
    stand(boy,.0,.34,0);boy['head'].rotation_euler=(.6,0,0);boy['body'].rotation_euler[0]=.2;L((.25,-1.45,1.75),(.02,-.75,.95),(0,-.40,.05),(0,-.45,-.3),22,(2.0,1.1),u,3.5,(5,-3));mood(.9,.9,.7)
  elif nm=='b2':
    stand(boy,0,.45,0);k=min(1.1,spring(d*2.2,6,10));arm(boy,'L',-.55*k,-.85*k,0,-.9*k);arm(boy,'R',-.55*k,.85*k,0,-.9*k);boy['head'].rotation_euler=(-.02,.16*k,0);boy['body'].location[2]=.03*k;face(boy,'sad',.02*k,.1);L((.3,-1.15,.95),(.12,-.95,1.05),(0,.45,1.02),(0,.45,1.06),24,(1.6,1.4),u,2.8,(-4,2))
  elif nm in('c','d'): # the plate comes back
    stand(boy,0,.40,0);q=min(1,d/.95);top=1.05 if nm=='c' else .80;z=ls(-.4,top,1-(1-q)**2.2)
    if nm=='c':at(PL,(.0,-.30,z if d<.95 else top-.07*math.sin(min(1,(d-.95)*5)*PI/2)),(1.35*(1-sm(d,1.0,1.25))+.45*sm(d,1.0,1.25) if d>.5 else d*9,.12*math.sin(t*8)*(d<1.2),d*7 if d<.9 else 6.3),1.05);k=sm(d,.55,.95)
    else:at(PL,(0,-.28,z if d<1 else top-.05),(.5*math.sin(d*5)*(d<1.1)+.35,.1*math.sin(t*7),d*6 if d<1 else 6.28),1.05);k=sm(d,.7,1.05);zz=(z if d<1 else top-.05)+.13;at(N1,(0,-.33,zz),(-.18,0,(d*6 if d<1 else 6.28)),.95)
    arm(boy,'L',-1.45*k,0,-.12*k,-.1);arm(boy,'R',-1.45*k,0,.12*k,-.1);boy['head'].rotation_euler=(ls(.5,.02,sm(q,.4,1)),0,0);face(boy,'open' if nm=='d' or d<1.2 else 'smile',.02);L((.55,-2.0,.45),(.25,-1.7,.85),(0,-.1,.45),(0,.0,1.02),21,(1.95,1.65),sm(u*1.5),3,(6,-2) if nm=='c' else (-7,2));aim((0,HY,-.2),(0,HY+.3,1.5),30,1.1)
  elif nm in('e','g','j','m'): # notes, close
    N={'e':N1,'g':N3,'j':N5,'m':N7}[nm];dark=nm=='m';p0=(0,-.62,ls(.55,1.05,1-(1-min(1,d/(.35 if not dark else 1.3)))**3));at(N,p0,(-.10+.04*math.sin(t*2.3),.05*math.sin(t*1.9),.10*math.sin(t*1.3)+(4*(1-min(1,d/.35))**2 if nm in'gj' else 0)),1)
    stand(boy,.05,.30,0);face(boy,'open',.02);arm(boy,'L',-.9,0,-.1,-1);arm(boy,'R',-.9,0,.1,-1);boy['head'].rotation_euler=(.12,0,0);L((.10,-1.42,1.06),(.02,-1.25,1.07),(0,-.6,1.03),(0,-.6,1.04),28,(.80,.63),u,2.0,(-3,2))
    if dark:mood(.32,.8,.25);kl((.4,-1.3,1.6),(0,-.62,1.05),5,(.75,.85,1),.5);face(boy,'sad',.02,.35)
    else:kl((.9,-1.7,1.6),(0,-.5,1.05),17)
  elif nm in('f','i','l'): # writing on the floor
    N,T,S={'f':(N2,T2x,('¿Quién eres?',)),'i':(N4,T4x,LINES4),'l':(N6,T6x,('¿Tienes miedo?',))}[nm];w=min(1,d/(D*.72));write(T,S,w);tw=sum(map(len,S));c=w*tw;r=0 if c<=len(S[0]) else 1;cc=c-(len(S[0]) if r else 0);px=(cc-len(S[r])/2)*(.0265 if nm!='i' else .0235)
    slide=sm(u,.80,1)*.0;yb=-1.24;at(N,(.0,yb,.03),(-PI/2+.0,0,0),1.15);rz=(.05 if r==0 else -.04) if nm=='i' else 0
    prone(boy,-.35,back=.05,yaw=.05*math.sin(t*3));px*=1.15;tip=(px*.95+.02,yb+rz*1.15-.02+.012*math.sin(t*26)*(w<1),.045+(.05 if w>=1 else 0));boy['root'].location=(.50+tip[0],.10+.5*(tip[1]-yb),.02);at(pen,tip,(-.5,.0,0),1.25);face(boy,'smile' if nm!='l' else 'sad',.01,.15*(nm=='l'));arm(boy,'L',-2.6,.25,0,-.5);arm(boy,'R',-2.55,.05,0,-.45)
    L((-.34,-1.98,.66),(-.12,-1.84,.74),(.02,-1.08,.06),(.02,-1.10,.05),25,(1.15,1.0),u,2.6,(-8,-3));kl((.9,-1.9,1.5),(0,-.9,0),16)
    if nm=='l':mood(.5,1,.45)
  elif nm=='h':
    stand(boy,-.18,.50,0);face(boy,'open',.024);k=min(1.05,spring(d*2,6,9));arm(boy,'L',-2.5*k,0,.2,-.3);boy['head'].rotation_euler=(-.05,0,.55*sm(d,.35,.7));at(N3,(-.42,.06,.86),(-.2,0,-.2),.8);arm(boy,'R',-1.35,0,.1,-.1);L((-.35,-1.25,.85),(-.15,-.95,1.0),(-.1,.5,1.0),(.08,.9,1.18),23,(1.75,1.55),u,2.8,(6,-2))
  elif nm=='k':
    stand(boy,0,.45,0);an=ls(-.30,.72,sm(u));boy['root'].rotation_euler[2]=an*.6;boy['head'].rotation_euler=(-.08,0,.7*math.sin(d*5));face(boy,'open',.022);look((1.95*math.sin(an),.45-1.95*math.cos(an),.55),(0,.45,1.05),18,1.9,3.5,ls(-6,6,u))
  elif nm=='n1':
    stand(boy,0,.40,0);face(boy,'sad',.024,.4);sleep(boy,0);tr=.006*math.sin(t*55);at(N7,(0+tr,-.02,.80+tr),(-.35,0,0),.8);arm(boy,'L',-1.15,0,-.3,-.35);arm(boy,'R',-1.15,0,.3,-.35);boy['head'].rotation_euler=(.10*(1-sm(u,.3,.6)),tr*2,0);mood(.35,1,.3);L((.25,-1.2,1.02),(.06,-.55,1.14),(0,.4,1.05),(0,.4,1.17),27,(1.6,.85),u,2.4,(-3,1));kl((-.5,-1.2,.5),(0,.4,1.15),7,(.6,.75,1),.6)
  elif nm=='n2': # seen from the ceiling
    stand(boy,.05,.45,0);face(boy,'sad',.024,.4);thud=[.55,1.15];j=sum(.06*math.exp(-(d-h)*9)*math.sin((d-h)*60) for h in thud if d>h);arm(boy,'L',-1.3,0,-.5,-1.3);arm(boy,'R',-1.3,0,.5,-1.3);boy['head'].rotation_euler=(-.22*sm(d,.6,.9),0,.35*math.sin(d*4)*(d>.5));mood(.4,1,.35)
    for h in thud[:1]:crumbs((.15,.1,2.6),d-h,26,1.6,1.0)
    L((.55,-1.55,2.55),(.40,-1.25,2.42),(.02,.45,.75),(.02,.45,.85),19,(2.5,2.2),u,3.2,(9,5));sc.camera.location.z+=j;sc.camera.location.x+=j*.6
  elif nm=='o':
    k=sm(u,0,.45);prone(boy,ls(-1.0,-.25,sm(u,.45,.9)),back=ls(1.5,.95,k));tor(T1,True);arm(boy,'R',-2.75,-.12,0,-.25);arm(boy,'L',-2.3,.35,0,-.7);face(boy,'open',.018);mood(.35,1,.3);aim((-.28,-.12,.18),(0,HY-.1,-1),45*min(1,max(0,(d-.45)*14)),.8);L((.85,-1.75,.42),(.5,-1.5,.62),(0,.2,.35),(0,.02,.20),22,(1.95,1.55),u,2.8,(-6,-2))
  elif nm in('p','q'): # down through the hole
    abyss.hide_render=True
    for o in LOW:o.hide_render=False
    for o in LB:o.hide_render=False
    prone(BB,-.05,0,1.16);tor(T2,True);arm(BB,'R',-2.75,-.12,0,-.25);mood(1,1.1,1.1)
    g=(t-SH[18][1])/(SH[20][1]-SH[18][1]);k=sm(g,0,1);look((HX+.02,HY+.0+.10*math.sin(g*3),ls(1.25,-1.55,k**.9)),(HX+.01*(1-k),HY+ls(.02,.28,k),-DZ),ls(20,17,k),ls(4.3,1.6,k),5,ls(14,-4,k));aim((.3,HY-.2,ls(1.2,-.2,k)),(0,HY+.2,-DZ),70*(1-k*.6),1.0);key.energy=0
  elif nm=='r': # from below: he starts to wonder
    abyss.hide_render=True;prone(boy,-.12,back=.90);tor(T1,True);arm(boy,'R',-2.75,-.12,0,-.25);arm(boy,'L',-2.3,.35,0,-.7);face(boy,'open' if u<.45 else 'sad',.02,.3);sleep(boy,1 if .5<d<.6 or .8<d<.88 else 0);kl((.2,-.7,-1.0),(0,-.3,.2),16,(1,.9,.76),.5);mood(.8,1,.6);L((.15,-.72,-1.15),(.04,-.55,-.62),(0,-.33,.2),(0,-.33,.25),21,(1.4,.9),u,3,(7,-3))
  elif nm=='s': # his own sandwich, arriving
    z=.755+max(0,1.1*(1-min(1,d/.42)**2));at(PL2,(1.93,-.06,.727),(0,0,.3),1.05)
    at(SW2,(1.93,-.06,z),(2.2*max(0,1-d/.42),0,.9),1.3);crumbs((1.93,-.06,1.75),d-.1,16,.35,.9);mood(.55,1,.4);aim((1.75,-.2,2.6),(1.93,-.06,.72),60,.42);kl((1.1,-1.2,1.3),(1.95,0,.8),6);L((1.02,-.85,1.02),(1.42,-.52,.98),(1.95,-.04,.84),(1.94,-.05,.80),24,(1.22,.72),u,2.4,(-5,2))
  elif nm=='t': # slowly looks up
    stand(boy,0,.30,0);k=sm(u,.25,.95);boy['head'].rotation_euler=(ls(.28,-.62,k),0,0);face(boy,'sad' if k<.6 else 'open',.022,.35);sleep(boy,0);mood(.4,1,.35);aim((0,HY,2.9),(0,.2,1.0),90*k,.6);L((.28,-.95,.62),(.06,-.72,.72),(0,.3,1.12),(0,.25,1.2),24,(1.35,1.15),u,2.6,(-3,1));crumbs((0,.1,2.5),d-.35,14,.5,.7)
  else: # u, v: the hole in the ceiling
    prone(C3,-.06,DZ,.80);tor(T3,True);arm(C3,'R',-2.72,-.22,0,-.3);arm(C3,'L',-2.55,.30,0,-.35);z0=RH;mood(.9,1,.8);kl((.1,-.6,1.6),(0,-.3,3.0),16,(1,.92,.8),.6)
    if nm=='u':face(C3,'smile',.012);sleep(C3,1 if 1.5<d<1.6 else 0);C3['head'].rotation_euler[2]=.12*math.sin(t*2);L((.55,-1.5,.75),(.05,-.62,1.45),(0,-.10,2.5),(0,-.36,3.0),(17,20),(2.4,1.6),u,4,(-16,0));aim((-.3,-.2,3.05),(0,-.5,1.0),40,.7)
    else:
      w=LN['21']['words'];talk=any(x[0]<=t<=x[1] for x in w) and math.sin(t*21)>-.25;face(C3,'open' if talk else 'smile',.018+.006*math.sin(t*6));sleep(C3,1 if 1.0<d<1.09 else 0);C3['head'].rotation_euler=(-.06,.14*math.sin(t*2.2),.10*math.sin(t*3));e=LN['21']['b'];q=max(0,t-e-.12)
      at(SW,(.17-.1*min(1,q*3),-.66+.1*min(1,q*3),2.80-4.2*q*q),(1.2+q*4,.2,.5+q*3),1.15);L((.05,-.66,1.72),(.01,-.58,1.98),(0,-.36,3.0),(0,-.36,3.05),21,(1.3,1.05),min(1,d/(e-a)),3.2,(3,-2))
if __name__=='__main__':
  t0=time.time()
  for f in FR:
    p=f'{OUT}/{f:04d}.png'
    if os.path.exists(p):continue
    pose(f);sc.render.filepath=p;bpy.ops.render.render(write_still=True);print('F',f,round(time.time()-t0,1),flush=True)
