import sys,os,time
from lib import *
import lib
MODE=sys.argv[1];OUT=sys.argv[2];FR=[int(x) for x in sys.argv[3].split(',')] if ',' in sys.argv[3] or '-' not in sys.argv[3] else list(range(*[int(x) for x in sys.argv[3].split('-')]))
SPP,PCT,THR=int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]) if len(sys.argv)>6 else 0
FPS=24
def ls(a,b,t):return a+(b-a)*t
def sm(t,a=0,b=1):
  t=min(1,max(0,(t-a)/(b-a)));return t*t*(3-2*t)
def v3(a,b,t):return tuple(ls(x,y,t) for x,y in zip(a,b))
setup(SPP,PCT,THR);camset()
_look=look
def look(p,t_,lens,foc,f=2.0,roll=0):
  T=NOW[0];h=.010*foc**.6;n=lambda a,b,c:math.sin(T*a+b)*.6+math.sin(T*c+b*2)*.4
  _look((p[0]+h*n(1.9,0,4.3),p[1],p[2]+h*n(2.3,1,5.1)),(t_[0]+h*.5*n(1.6,2,3.9),t_[1],t_[2]),lens,foc,f,roll+.35*n(1.3,3,2.9))
NOW=[0]
def sleep(G,x=1):
  op=1-x;G['open'].scale=(1,1,max(.05,op));h=x>.8
  for o in G['open'].children:o.hide_render=h
  for o in G['closed'].children:o.hide_render=not h
def snow(G,on):
  for o in G['snow'].children:o.hide_render=not on
def frost(F,k):
  F['frost'].scale=(1,1,1);F['frost'].hide_render=k<.02
  for o in F['ici'].children:o.scale=(k,k,max(.01,k));o.hide_render=k<.05
  F['frost'].location=(0,.07*(1-k),0)
def walk(G,ph,a=.55,bob=.02):
  s=math.sin(ph);G['legL'].rotation_euler[0]=a*s;G['legR'].rotation_euler[0]=-a*s;G['body'].location[2]=bob*abs(math.cos(ph))-.0;G['body'].rotation_euler=(.06,.03*s,0)
def inside(G,t):
  for n in('legL','legR','armL','armR','armLe','armRe'):G[n].rotation_euler=(0,0,0)
  G['armL'].rotation_euler=(0,-.06,0);G['armR'].rotation_euler=(0,.06,0);G['body'].rotation_euler=(0,0,0);G['body'].location=(0,0,.235)
boy=kid('boy')
if MODE=='home':
  room();F=freezer((.95,.5,0),0);fr=kid('friend');VN=vines(F['root']);fl=F['root']
  w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;BG=w.node_tree.nodes['Background'];BG.inputs[0].default_value=lin('#a9c0d6');BG.inputs[1].default_value=.35
  su=bpy.data.lights.new('sun','SUN');su.angle=.02;so=bpy.data.objects.new('sun',su);col.objects.link(so)
  ar=bpy.data.lights.new('a','AREA');ar.size=3;ao=bpy.data.objects.new('a',ar);col.objects.link(ao);ao.location=(.8,-3.4,2.7);ao.rotation_euler=(math.radians(52),0,math.radians(10));ar.color=(1,.9,.76)
  notes=[]
  yn=mat('note','#d9bd4e',.8);pp=mat('pap','#ddd2b8',.85,0,.1,40)
  for i,(x,z,r) in enumerate([(-.3,.66,.1),(.24,.69,-.12),(.1,.33,.07)]):
    o=box('nt',(.13,.006,.13),(x,-.095,z),yn,.001,(0,r,0),F['d']);notes.append((o,5.9+i*.3))
  e=empty('pos',(-.24,-.097,.36),F['d'],(0,-.05,0));box('pp',(.24,.006,.32),(0,0,0),pp,.001,p=e)
  def txt(s,z,size):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=size;c.align_x='CENTER';c.extrude=.0008;c.materials.append(black);o=bpy.data.objects.new('t',c);col.objects.link(o);o.parent=e;o.location=(0,-.005,z);o.rotation_euler=(math.pi/2,0,0)
  txt('SE BUSCA',.10,.048);box('pf',(.1,.004,.1),(0,-.003,.02),skin,.01,p=e);box('pf',(.11,.004,.035),(0,-.005,.075),hair,.005,p=e);txt('NIÑO DE 8 AÑOS',-.085,.02);txt('visto por última vez',-.12,.016);poster=e
  def day(ph,lvl=1):  # ph 0..1: sun crossing the window
    a=math.sin(math.pi*min(1,max(0,ph)));su.energy=7*a*lvl;su.color=(1,.62+.24*a,.34+.36*a);so.rotation_euler=(math.radians(58),0,math.radians(-96+46*ph+1.2*math.sin(NOW[0]*2)));BG.inputs[1].default_value=.12+.55*a;ar.energy=(40+150*a)*(.5+.5*lvl)
    BG.inputs[0].default_value=[ls(p,q,a) for p,q in zip(lin('#3b5280'),lin('#a9c0d6'))]
def pose(f):
  t=f/FPS;NOW[0]=t;face(boy,'smile')
  if MODE=='home':
    fx0=(.95,.5,0);age=sm(t,5.9,7.7);lib.wallm.node_tree.nodes['AGEV'].outputs[0].default_value=age*1.6
    for i,o in enumerate(VN):
      k=sm(t,6.3+i*.12,6.9+i*.12);o.scale=(k,k,k);o.hide_render=k<.01
    for c in fl.children:
      if c.name.startswith('st'):c.hide_render=t<6.5
    for o,tt in notes:o.hide_render=t<tt
    for o in poster.children:o.hide_render=t<6.35
    day(.55);door=0;snow(boy,t>3.9 or t<1.2);sleep(boy,0);frost(F,.5)
    for o in [fr['root']]+list(fr['root'].children_recursive):o.hide_render=not(1.2<=t<2.6)
    if t<2.6: # tiptoe past the friend who is counting
      u=(t-1.2)/1.4;boy['root'].location=(ls(-.95,.02,u),-.55,0);boy['root'].rotation_euler[2]=math.radians(78);walk(boy,u*9.5+.5,.5,.03)
      for s,n in((1,'armL'),(1,'armR')):boy[n].rotation_euler=(-1.05+.12*math.sin(u*9.5+(n=='armL')*3),0,0);boy[n+'e'].rotation_euler=(-.9,0,0)
      boy['head'].rotation_euler=(.05,0,ls(-1.0,.1,sm(u,.25,.6)))
      boy['body'].rotation_euler[0]=.16
      fr['root'].location=(-1.2,.55,0);fr['root'].rotation_euler[2]=math.pi
      snow(fr,False);fr['armL'].rotation_euler=(-2.45,0,-.25);fr['armR'].rotation_euler=(-2.45,0,.25)
      for n in('armL','armR'):fr[n+'e'].rotation_euler=(-.75,0,0)
      fr['head'].rotation_euler=(.18+.05*math.sin(t*9),0,0);fr['body'].location[2]=.012*abs(math.sin(t*9))
      door=.0;look(v3((-1.35,-4.1,1.15),(-.62,-3.55,1.02),sm(u)),v3((-.75,0,1.0),(-.05,.1,.98),sm(u)),34,ls(3.55,3.05,u),2.2,ls(2.2,0,u))
      F['light'].energy=2;frost(F,.3)
    elif t<3.84:
      u=(t-2.6)/1.24;k=sm(u,0,.62);boy['root'].location=(ls(.52,.95,k),ls(-1.5,.5,k),0);boy['root'].rotation_euler[2]=ls(math.radians(155),math.radians(360) if 0 else math.radians(0),sm(u,.45,.72)) if u>.45 else math.radians(155)
      if u<.5:walk(boy,u*15,.6,.03)
      else:inside(boy,t)
      boy['body'].location[2]=.25*sm(u,.28,.42)+(.03*abs(math.sin(u*15)) if u<.5 else 0)
      door=ls(1.75,0,sm(u,.66,.9));look(v3((.15,-3.4,1.25),(.85,-2.75,1.18),sm(u)),(.95,.2,ls(1.02,1.12,sm(u))),31,ls(3.3,3.1,u),2.5,ls(-2,.5,sm(u)))
      if u>.9:co.location.x+=.02*math.sin(u*90)*(1-u)*10
      F['light'].energy=14;frost(F,.35)
    elif t<5.47:
      u=(t-3.84)/1.63;boy['root'].location=(.95,.42,0);boy['root'].rotation_euler[2]=0;inside(boy,t);sleep(boy,sm(u,.28,.55)+(.5*math.exp(-((u-.14)/.03)**2)))
      boy['head'].rotation_euler=(.10*sm(u,.4,.75)+.02*math.sin(t*3),.13*sm(u,.5,.9),0);frost(F,ls(.45,1,sm(u,.1,.9)));F['light'].energy=20
      look(v3((.95,-1.75,1.36),(.97,-1.18,1.38),sm(u)),(.95,.3,1.35),35,ls(1.95,1.38,sm(u)),2.2,ls(1.2,-1.5,u));day(.3,.6)
    else:
      u=(t-5.47)/2.36;boy['root'].location=(.95,.42,0);boy['root'].rotation_euler[2]=0;inside(boy,t);sleep(boy,1);boy['head'].rotation_euler=(.1,.13,0);frost(F,1);F['light'].energy=ls(16,9,age)
      cyc=(t-5.47)*ls(.95,1.55,u)+.35;day((cyc%1)*1.25-.12,ls(1,.8,u))
      look(v3((.15,-3.9,1.3),(.93,-2.75,1.12),sm(u)),v3((.75,.3,1.08),(.95,.3,1.08),sm(u)),31,ls(4.2,3.0,sm(u)),3,ls(-1,1,u));boy['snow'].scale=(1,1,1)
    F['door'].rotation_euler[2]=-door;F['f2'].energy=0 if door>.1 else 3.5 if t>3.5 else 2
    pl=bpy.data.objects['plant'];pl.rotation_euler=(.025*math.sin(t*2.1),.03*math.sin(t*1.7+1),.04*math.sin(t*1.1))
    if t>3.3:boy['body'].scale=(1,1+.02*math.sin(t*3.2),1+.006*math.sin(t*3.2));boy['head'].rotation_euler[0]+=.018*math.sin(t*3.2)
  else:
    boy['root'].location=(0,-.08,0);inside(boy,t);snow(boy,True);frost(F,1);F['door'].rotation_euler[2]=0
    sleep(boy,1);boy['head'].rotation_euler=(.1,.13,0);F['light'].energy=12
    for g,x,y,r,i in lib.PEOPLE:
      d=t*.9;walk(g,t*6+i,.5,.02);g['root'].location=(x+math.sin(r)*d,y-math.cos(r)*d,0);g['armL'].rotation_euler[0]=-.45*math.sin(t*6+i);g['armR'].rotation_euler[0]=.45*math.sin(t*6+i);snow(g,False);sleep(g,0)
    for o,(x,y,z,vx,vy) in CARS:o.location=(x+vx*t,y+vy*t,z+.12*math.sin(t*2+x))
    sunset(.5);boy['body'].scale=(1,1+.02*math.sin(t*3.2),1+.006*math.sin(t*3.2))
    for m_ in lib.SKYM:m_.inputs['Location'].default_value=(t*.05,0,t*.01)
    for i,o in enumerate(VN):o.rotation_euler[1]=.02*math.sin(t*2.2+i)
    if t<.63:
      u=t/.63;k=sm(u);look(v3((1.9,-10.5,4.4),(.45,-4.2,1.75),k),v3((0,2,2.6),(0,0,1.25),k),27,ls(10.5,4.3,k),2.8,ls(-4,0,k))
    elif t<1.2:
      u=(t-.63)/.57;look(v3((.05,-2.2,1.36),(.0,-1.72,1.38),sm(u)),(0,-.1,1.34),35,ls(2.0,1.53,sm(u)),2.2,ls(-1.5,1,u));boy['head'].rotation_euler=(.1,.13+.02*math.sin(t*6),0)
    elif t<9.13:
      u=(t-7.83)/1.3;k=sm(u);look(v3((0,-3.25,1.12),(1.5,-10.2,3.9),k),v3((0,-.2,1.08),(0,3,3.6),k),ls(31,26,k),ls(3.0,10,k),3,ls(1,-3,k));c=(t-7.83)*1.5+.25;sunset((c%1)*1.2-.1)
      for o,(x,y,z,vx,vy) in CARS:o.location=(x+vx*t*3,(y+vy*t*3.2+10)%70-10,z+.12*math.sin(t*2+x))
    else:
      u=(t-9.13)/1.7;look(v3((.06,-1.95,1.38),(0,-1.28,1.38),sm(u)),(0,-.1,1.35),35,ls(1.76,1.1,sm(u)),2.2,ls(1.5,-1,u));w=sm(t,9.95,10.12);sleep(boy,1-w*(.55 if t<10.3 else 1)-.0);
      face(boy,'open' if w>.5 else 'smile',.02*w,-.25*w)
      if 10.3<t<10.42:sleep(boy,.9)
      boy['head'].rotation_euler=(.1*(1-w),.13*(1-w)-.03*w,.12*math.sin((t-10.2)*5)*sm(t,10.3,10.5))
if MODE=='city':
  rl=bpy.data.lights.new('rim','AREA');rl.size=1.6;rl.energy=90;rl.color=(.75,.45,1);ro=bpy.data.objects.new('rim',rl);col.objects.link(ro);ro.location=(-2.4,1.4,2.6);ro.rotation_euler=(Vector((0,0,1.2))-ro.location).to_track_quat('-Z','Y').to_euler()
  build_city();build_sky();F=freezer((0,0,0),0,old=True)
  VN=vines(F['root'],9,75)
  CARS=[]
  cs=[o for o in bpy.data.objects if o.name.startswith('car')]
  for i,o in enumerate(cs):x,y,z=o.location;CARS.append((o,(x,y,z,.25,-3.2 if i%2==0 else 3)))
  haze();HZ=[m.node_tree.nodes['HZ'] for m in MAT.values()]
  def sunset(ph):
    a=max(0,math.sin(math.pi*min(1,max(0,ph))))
    lib.su.energy=.15+5.1*a;lib.su.color=(1,.52+.16*a,.34+.2*a);lib.so.rotation_euler=(math.radians(60-10*a),0,math.radians(70-74*ph));lib.bg.inputs[1].default_value=.25+.75*a;lib.ar.energy=12+40*a
    for h in HZ:h.inputs[1].default_value=.08+.64*a;h.inputs[0].default_value=[ls(p,q,a) for p,q in zip(lin('#2c2560'),lin('#a779c4'))]
t0=time.time()
for f in FR:
  p=f'{OUT}/{f:04d}.png'
  if os.path.exists(p):continue
  pose(f);sc.render.filepath=p;bpy.ops.render.render(write_still=True);print('F',f,round(time.time()-t0,1),flush=True)
