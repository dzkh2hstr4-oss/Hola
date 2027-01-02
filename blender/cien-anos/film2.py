import sys
src=open('ten.py').read();exec(src[:src.index("boy=kid('boy')")])
import lib
T=[11.13,11.83,13.33,14.57,16.3,18.53,19.3,20.5,22.87,25.23,27.13,28.3,28.6,29.73,31.0,31.47,31.9,32.33,32.77,34.47,36.47,37.23,39.0,40.1,99]
HOMEI={12,14,15}
OFF=-80
def off(*r):
  for o in r:o.location=(0,0,OFF)
def put(G,x,y,rot,z=0,s=1):
  o=G['root'];o.location=(x,y,z);o.rotation_euler=(0,0,rot);o.scale=(s,)*3
  for n in('legL','legR','armL','armR','armLe','armRe','head','body'):G[n].rotation_euler=(0,0,0)
  G['body'].location=(0,0,0);G['body'].scale=(1,1,1);b=.018*math.sin(NOW[0]*3.2+x);G['body'].scale=(1,1+b,1+b*.3);G['head'].rotation_euler=(.02*math.sin(NOW[0]*3.2+1+x),0,.03*math.sin(NOW[0]*1.7+x));G['armL'].rotation_euler[1]=-.05-.02*math.sin(NOW[0]*3);G['armR'].rotation_euler[1]=.05+.02*math.sin(NOW[0]*3)
def arm(G,s,x,y=0,z=0,e=0):G['arm'+s].rotation_euler=(x,y,z);G['arm'+s+'e'].rotation_euler=(e,0,0)
def eyes(G,t,ph=0):  # blink now and then
  k=(t+ph)%2.3;sleep(G,1 if k<.10 else 0)
def oldman():
  G=kid('friend');G['root'].name='OLD';wh=mat('beard','#f3efe6',.75,0,.5,22)
  H=G['head']
  for o in H.children:
    if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('hair2S'):o.data.materials[0]=wh
  for n,s in(('browL',1),('browR',-1)):box('wb',(.082,.02,.026),(0,hy(.064,.25,.006),.008),wh,.009,(0,s*.12,0),G[n])
  for s in(-1,1):box('ms',(.105,.045,.042),(s*.045,-.178,.118),wh,.018,(0,s*.28,0),H)
  for i in range(7):
    x=-.135+i*.045;L_=.13+.10*(1-abs(i-3)/3)+.012*(i%2);box('bd',(.047,.05+.012*(i%2),L_),(x,-(.172*math.sqrt(max(.05,1-(x/.19)**2)))-.008,.10-L_/2),wh,.018,(.07,x*-.5,0),H)
  for s in(-1,1):box('sb',(.03,.10,.17),(s*.172,-.03,.15),wh,.012,p=H)
  B=G['body'];ap=cloth('apB','#7fa9c9','den');box('ap',(.34,.022,.34),(0,-.131,.76),ap,.01,p=B);box('ap2',(.2,.018,.1),(0,-.146,.71),mat('grS2','#1f8a3c',.8),.01,p=B)
  for s in(-1,1):box('as',(.045,.26,.014),(s*.12,0,.995),ap,.005,p=B)
  c=empty('cane',(0,-.06,-.26),G['armRe']);tube('cn',[(0,0,-.50),(0,0,.0),(0,0,.16),(0,-.05,.225),(0,-.12,.20)],.017,wood,c);G['cane']=c;return G
def tears(G):
  out=[];m=mat('tear','#8fd6ff',.08,coat=1,emit=.25)
  for i in range(6):o=sph('te',.0135,(0,0,0),m,(.8,.6,1.3),G['head']);out.append(o)
  return out
def cry(t,on):
  for i,o in enumerate(TE):
    s=-1 if i%2 else 1;u=(t*.75+i*.37)%1;z=.165-.125*u;x=s*(.066+.012*u);o.location=(x,hy(x,z,.004),z);o.hide_render=not on;k=min(1,u*5);o.scale=(.8*k,.6*k,1.4*k)
boy=kid('boy')
if MODE=='home':
  pre=src[src.index("  room();F=freezer"):src.index("def pose(f):")];exec('if 1:\n'+pre)
  for o in VN:o.hide_render=True
  for o,tt in notes:o.hide_render=True
  for o in poster.children:o.hide_render=True
  for c in fl.children:
    if c.name.startswith('st'):c.hide_render=True
  chest=empty('chest',(-.45,-.35,0));cw=mat('chw','#d9762c',.5,0,.1,24,.18,4,wave=(1.2,9,9),coat=.3)
  box('c',(.95,.6,.5),(0,0,.27),cw,.02,p=chest);LID=empty('lid',(0,.3,.53),chest);box('l',(.99,.62,.07),(0,-.3,.035),cw,.02,p=LID)
  for x in(-.36,.36):box('c',(.07,.62,.52),(x,0,.27),brass,.01,p=chest)
  box('lk',(.12,.03,.14),(0,-.315,.44),brass,.012,p=chest)
else:
  pre=src[src.index("  rl=bpy.data.lights.new('rim'"):src.index("t0=time.time()")];exec('if 1:\n'+pre)
  old=oldman();TE=tears(boy);RB=[]
  n0=set(bpy.data.objects);robot(0,0,'#e0568e',0,1);RB.append([o for o in bpy.data.objects if o.name.startswith('rb') and o not in n0][0]);n0=set(bpy.data.objects);robot(0,0,'#f0941f',0,1.03);RB.append([o for o in bpy.data.objects if o.name.startswith('rb') and o not in n0][0])
  # robot dog
  DG=empty('dog',(0,0,0));dw=mat('dogw','#ece6da',.3,.1,.03,8,coat=.7);pk=mat('dogp','#ee5f9a',.35,coat=.6);DL=[]
  box('b',(.42,.78,.36),(0,.1,.62),dw,.09,p=DG,seg=5);box('bs',(.43,.1,.37),(0,.1,.62),steel,.09,p=DG);box('bp',(.25,.3,.05),(0,.15,.81),pk,.02,p=DG)
  for x in(-.15,.15):
    for y in(-.17,.38):
      l=empty('dl',(x,y,.48),DG);DL.append(l);sph('j',.07,(0,0,0),steel,p=l);box('l',(.1,.11,.36),(0,0,-.2),dw,.03,p=l);box('p',(.14,.19,.09),(0,-.03,-.42),mat('dogy','#f2b02e',.4,coat=.5),.035,p=l)
  DH=empty('dh',(0,-.32,.9),DG);box('h',(.52,.42,.42),(0,-.06,.16),dw,.11,p=DH,seg=6);box('v',(.42,.04,.18),(0,-.262,.2),black,.045,p=DH,seg=5);sph('n',.055,(0,-.30,.045),mat('nose','#e2372f',.2,coat=1),p=DH)
  for x in(-.1,.1):sph('e',.045,(x,-.285,.2),mat('eye','#63e0e8',.3,emit=3),(1,.25,1.25),DH)
  for x in(-.28,.28):box('ea',(.05,.2,.32),(x,0,.13),pk,.022,(0,-x*.6,0),DH)
  cyl('a',.011,.18,(0,-.02,.45),steel,p=DH);sph('ab',.035,(0,-.02,.55),mat('yb','#ffd23a',.3,emit=1),p=DH);DT=empty('dt',(0,.48,.72),DG);tube('t',[(0,0,0),(0,.13,.1),(0,.2,.28)],.03,pk,DT)
  # school rockets
  RK=[];rw=mat('rkw','#f4f0e6',.3,0,.02,8,coat=.7);rr=mat('rkr','#e2372f',.3,coat=.7);fl1=mat('fl1','#ffb21e',.5,emit=6);fl2=mat('fl2','#fff2a8',.5,emit=9);sm_=mat('smk','#fbf7f2',.95)
  for i,c in enumerate([rw,mat('rky','#f6c53a',.3,coat=.7),rw]):
    r=empty('rk',(0,0,OFF));loft('b',[(.5,.34,.34),(.6,.42,.42),(1.1,.52,.52),(1.7,.54,.54),(2.3,.47,.47),(2.6,.38,.38)],c,r,2,k=40);loft('n',[(2.6,.385,.385),(2.85,.28,.28),(3.1,.13,.13),(3.25,.02,.02)],rr,r,2,k=40);cyl('nz',.3,.2,(0,0,.42),steel,p=r,r2=.24)
    cyl('w',.24,.06,(0,-.53,1.8),steel,(math.pi/2,0,0),r,40,.015);cyl('w2',.18,.07,(0,-.54,1.8),mat('rgl','#49b4f2',.08,coat=1,emit=.15),(math.pi/2,0,0),r,40,.01);box('pl',(.62,.05,.24),(0,-.53,1.2),mat('ry','#ffd23a',.4),.02,p=r)
    cv=bpy.data.curves.new('t','FONT');cv.body='COLE';cv.size=.2;cv.align_x='CENTER';cv.align_y='CENTER';cv.extrude=.006;cv.materials.append(black);o=bpy.data.objects.new('t',cv);col.objects.link(o);o.parent=r;o.location=(0,-.562,1.2);o.rotation_euler=(math.pi/2,0,0)
    for k in range(4):
      a=k*math.pi/2+.785;q=empty('q',(0,0,0),r,(0,0,a));obj('f',[(.42,-.04,1.25),(.95,-.04,.5),(.95,-.04,.2),(.4,-.04,.65),(.42,.04,1.25),(.95,.04,.5),(.95,.04,.2),(.4,.04,.65)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],rr,bev=.025,parent=q)
    F1=empty('f1',(0,0,.35),r);cyl('fa',.02,1.5,(0,0,-.72),fl1,p=F1,r2=.27);cyl('fb',.01,.95,(0,0,-.44),fl2,p=F1,r2=.16);RK.append((r,F1))
  SMK=[];qq=random.Random(9)
  for i in range(26):o=sph('sm',1,(0,0,OFF),sm_);SMK.append((o,qq.uniform(-3.4,3.4),qq.uniform(4.6,7.6),qq.uniform(.45,.95),qq.uniform(0,6)))
  SK1=kid('boy',(0,0,OFF),0,('#2f62c9','#23305c','#2a1a14','#9a6242'));SK2=kid('boy',(0,0,OFF),0,('#ee5f9a','#5a3fa8','#6b3a1c','#e3a57c'))
  for g,c in((SK1,'#f2b02e'),(SK2,'#3fc0b0')):box('bag',(.36,.15,.36),(0,.2,.82),mat('bg'+c,c,.7,0,.2,120),.05,p=g['body'],seg=4);box('bg',(.26,.05,.17),(0,.285,.75),white,.02,p=g['body'])
  # new tower where the house was, with the old mailbox
  TW=empty('tw',(0,0,OFF));a=set(bpy.data.objects);tower(0,0,4.2,62,2)
  for o in set(bpy.data.objects)-a:o.parent=TW
  cyl('tb',4.9,.35,(0,0,.17),conc,p=TW);box('dr',(1.7,.3,2.5),(0,-4.3,1.25),glass,.03,p=TW);box('dr',(2.1,.35,.25),(0,-4.35,2.6),steel,.03,p=TW)
  MB=empty('mb',(0,0,OFF));cyl('p',.035,.95,(0,0,.47),wood,p=MB);loft('m',[(-.24,.02,.02,0,1.06),(-.235,.13,.115,0,1.06),(.235,.13,.115,0,1.06),(.24,.02,.02,0,1.06)],mat('mbr','#e2372f',.35,coat=.6),MB,2.6,ax='y');box('fl',(.02,.04,.17),(.14,.05,1.16),yel,.005,p=MB)
  BN=empty('bn',(0,0,OFF));n0=set(bpy.data.objects);bench(0,0,0);[setattr(o,'parent',BN) for o in set(bpy.data.objects)-n0 if o.name.startswith('be')]
  # counting wall with a screen
  WL=empty('wl',(0,0,OFF));wp=mat('wpur','#4b36c4',.55,0,.15,26,.10,2);box('w',(4.4,.3,3.5),(0,0,1.75),wp,.03,p=WL)
  for z in(.9,1.8,2.7):box('w',(4.42,.33,.05),(0,0,z),mat('wl2','#9a8cf2',.5),.01,p=WL)
  box('w',(4.6,.45,.14),(0,0,3.52),mat('wl2','#9a8cf2'),.02,p=WL);box('w',(4.5,.4,.2),(0,0,.1),dark,.02,p=WL)
  box('bd',(.95,.1,.8),(.95,-.2,2.28),dark,.04,p=WL);box('bd',(.84,.1,.69),(.95,-.215,2.28),mat('scr','#ffd23a',.3,emit=.55),.02,p=WL);NU=[]
  for i in range(1,11):
    cv=bpy.data.curves.new('t','FONT');cv.body=str(i);cv.size=.6;cv.align_x='CENTER';cv.align_y='CENTER';cv.extrude=.006;cv.offset=.012;cv.materials.append(black);o=bpy.data.objects.new('nu',cv);col.objects.link(o);o.parent=WL;o.location=(.95,-.272,2.27);o.rotation_euler=(math.pi/2,0,0);NU.append(o)
  HT=[];hm=mat('heart','#f0304a',.2,coat=1,emit=.15)
  for i in range(9):
    v=[];n=28
    for y in(-.16,.16):
      for k in range(n):
        a=2*math.pi*k/n;v.append((.062*16*math.sin(a)**3,y,.062*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))))
    o=obj('ht',v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(k,k+n,(k+1)%n+n,(k+1)%n) for k in range(n)],hm,bev=.1,seg=4);o.scale=(.13,)*3;HT.append(o)
  ph=box('photo',(.24,.012,.28),(0,-.12,-.24),mat('paper','#f4efe2',.8),.003,(1.35,0,0),boy['armRe']);ph2=box('photo2',(.19,.014,.18),(0,-.131,-.235),mat('phf','#49a4e0',.5,0,0,0,.4,9),.002,(1.35,0,0),boy['armRe'])
  haze();HZ=[m.node_tree.nodes['HZ'] for m in MAT.values() if m.node_tree.nodes.get('HZ')]
  nt=sc.world.node_tree;bgc=nt.nodes['Background'];lk=bgc.inputs[0].links[0];gm=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(lk.from_socket,gm.inputs[1]);gm.inputs[2].default_value=lin('#62738c');nt.links.new(gm.outputs[0],bgc.inputs[0])
  def mood(k,grey=0,warm=0,night=0):
    lib.su.energy=3.9*k*(1-.9*grey)*(1-.85*night);lib.su.color=(1,.94-.14*warm,.86-.3*warm);lib.so.rotation_euler=(math.radians(52),0,math.radians(33));lib.bg.inputs[1].default_value=(.9-.22*grey)*(1-.45*night);gm.inputs[0].default_value=.82*grey;lib.ar.energy=32+25*grey;rl.energy=45+50*warm
    hc=[a+(b-a)*grey for a,b in zip(lin('#a8d2f4'),lin('#8796ab'))]
    for h in HZ:h.inputs[1].default_value=(.9-.25*grey)*(1-.5*night);h.inputs[0].default_value=hc
def L(p0,p1,t0,t1,lens,foc,u,f=2.8,r=(0,0)):k=sm(u);look(v3(p0,p1,k),v3(t0,t1,k),ls(lens[0],lens[1],k) if isinstance(lens,tuple) else lens,foc if not isinstance(foc,tuple) else ls(foc[0],foc[1],k),f,ls(r[0],r[1],u))
def spring(u,k=7,w=16):return 1-math.exp(-k*u)*math.cos(w*u)
PI=math.pi;D=math.radians
def pose(f):
  t=f/FPS;NOW[0]=t;i=next(j for j in range(len(T)-1) if t<T[j+1]) if t>=T[0] else 0;a=T[i];u=min(1,max(0,(t-a)/((T[i+1] if i<23 else 42.5)-a)));d=t-a
  if MODE=='home':
    off(boy['root'],chest);age=0;day(.55);PL.energy=0;F['light'].energy=5;F['f2'].energy=1;frost(F,.8);snow(fr,False);F['door'].rotation_euler[2]=0
    if i==12:
      put(fr,-.2,-.6,.12);face(fr,'smile',.012*spring(u),0);eyes(fr,t,.9);fr['head'].rotation_euler=(.03,.10*math.sin(t*3),.12*math.sin(t*2));arm(fr,'L',-.5,-.3,0,-1.9);L((.25,-1.95,1.05),(-.02,-1.62,1.16),(-.2,-.6,1.15),(-.2,-.6,1.2),27,(1.35,1.02),u,2.8,(-5,2))
    elif i==14:
      chest.location=(-.45,-.5,0);LID.scale=(.001,)*3;put(fr,-.45,.28,0);fr['body'].rotation_euler[0]=.28;arm(fr,'L',-1.0,0,0,-.3);arm(fr,'R',-1.0,0,0,-.3);fr['head'].rotation_euler=(.1,0,.45*math.sin(u*7));face(fr,'sad',.006,-.2);sleep(fr,0);L((.25,-2.1,1.1),(-.05,-1.7,1.35),(-.45,0,.85),(-.45,0,.95),21,1.9,u,3.5,(5,0))
    else:
      z=-.55*(1-sm(u,0,.3));put(fr,-2.55,-.05,.35,z);fr['head'].rotation_euler=(0,0,.6*math.sin(u*8));face(fr,'open',.014,0);sleep(fr,0);arm(fr,'L',-2.5,-.1,0,-.9);L((-1.7,-1.75,.75),(-1.95,-1.35,.95),(-2.6,0,1.0),(-2.6,0,1.1),22,1.6,u,3,(-6,-1))
    return
  off(boy['root'],old['root'],F['root'],DG,TW,MB,BN,WL,SK1['root'],SK2['root'],*RB,*[r for r,_ in RK],*[s[0] for s in SMK],*HT);mood(1);snow(old,False);snow(boy,False);cry(t,False);ph.hide_render=ph2.hide_render=True;old['cane'].scale=(1,1,1);eyes(boy,t);eyes(old,t,1.1);face(boy,'smile');face(old,'smile')
  F['root'].rotation_euler=(0,0,0)
  for m_ in lib.SKYM:m_.inputs['Location'].default_value=(t*.05,0,t*.01)
  for j,(g,x,y,r,k) in enumerate(lib.PEOPLE):
    dd=d*.9;walk(g,t*6+k,.5,.02);g['root'].location=(x+math.sin(r)*dd,y+3-math.cos(r)*dd,0);g['armL'].rotation_euler[0]=-.45*math.sin(t*6+k);g['armR'].rotation_euler[0]=.45*math.sin(t*6+k);snow(g,False);sleep(g,0);face(g,'smile')
  for o,(x,y,z,vx,vy) in CARS:o.location=(x+vx*d,y+6+vy*d*1.4+(18 if vy<0 else 0),z+.12*math.sin(t*2+x));o.rotation_euler[1]=.03
  def frz(x=0,y=0,door=0,rot=0):
    F['root'].location=(x,y,0);F['root'].rotation_euler[2]=rot;F['door'].rotation_euler[2]=-door;frost(F,1);F['light'].energy=6;F['f2'].energy=3 if door<.1 else 0
    for k,o in enumerate(VN):o.rotation_euler[1]=.02*math.sin(t*2.2+k)
  if i==0: # bursts the door open
    frz(door=1.9*min(1,spring(u*1.5,5,7)));k=sm(u,.12,.8);put(boy,.02,ls(-.05,-1.0,k),0);boy['body'].location[2]=.235*(1-sm(u,.35,.55))+.1*math.sin(PI*min(1,max(0,(u-.25)/.35)));walk(boy,u*9,.45,0) if 0 else None;boy['legL'].rotation_euler[0]=.5*math.sin(u*11)*(u<.85);boy['legR'].rotation_euler[0]=-.5*math.sin(u*11)*(u<.85);arm(boy,'L',-1.3*(1-k),0,0,-.3);arm(boy,'R',-1.3*(1-k),0,0,-.3);snow(boy,True);face(boy,'open',.015);sleep(boy,0);L((1.0,-3.1,.7),(.75,-2.9,.85),(-.1,-.3,1.1),(0,-.8,1.05),20,(2.9,2.0),u,3,(5,0))
  elif i==1: # cannot believe it
    frz(0,.9,1.9);put(boy,0,-.5,.1);k=sm(u,.02,.2);arm(boy,'L',-2.75*k,0,-.28,-.5*k);arm(boy,'R',-2.75*k,0,.28,-.5*k);snow(boy,True);face(boy,'open',.018);sleep(boy,1 if .42<u<.47 or .54<u<.58 else 0);boy['head'].rotation_euler=(-.08,0,.5*math.sin(u*6.5));L((.35,-1.75,1.15),(-1.5,-4.4,2.1),(0,-.5,1.18),(.1,1.2,2.2),(24,19),(1.2,4.3),u,3,(-3,5))
  elif i==2: # cars
    put(boy,.55,-1.0,PI-.25);boy['head'].rotation_euler=(-.35,0,.45*math.sin(u*4));arm(boy,'R',-2.5,0,.1,-.2)
    for k,(o,(x,y,z,vx,vy)) in enumerate(CARS):
      q=(u*1.25+k*.21)%1.15;dr=-1 if k%2==0 else 1;o.location=([-1.7,1.9,-.6,3.1,-3.2][k%5],(ls(34,-7,q) if dr<0 else ls(-7,34,q)),[2.55,3.6,4.6,2.9,3.9][k%5]+.15*math.sin(t*3+k));o.rotation_euler[1]=.05*math.sin(t*3+k)
    L((-.5,-3.2,.55),(.15,-2.9,.7),(.2,4,3.0),(.0,5,3.3),18,(2.3,2.0),u,5,(-7,4))
  elif i==3: # robot dog
    k=sm(u,0,.35);DG.location=(.52,ls(3.2,-.1,k),.06*abs(math.sin(t*9)));DG.rotation_euler=(0,0,ls(0,-.45,k));DG.scale=(1.25,)*3
    for q,l in enumerate(DL):l.rotation_euler[0]=.55*math.sin(t*13+PI*(q in(0,3)))*(1-.8*sm(u,.35,.45))
    DT.rotation_euler=(0,.6*math.sin(t*20),0);DH.rotation_euler=(.06*math.sin(t*8),.22*math.sin(t*3.4),-.15);put(boy,-.62,-.15,1.0);face(boy,'open',.016);arm(boy,'R',-1.4*sm(u,.4,.6),0,0,-.3);boy['head'].rotation_euler=(.06,0,.1);L((.15,-2.9,.7),(-.1,-2.15,.85),(.05,.3,1.0),(.05,-.1,.95),21,(2.7,1.9),u,3,(4,-3))
  elif i==4: # school rockets
    for k,(r,f1) in enumerate(RK):
      v=max(0,u-.16-.08*k);z=.1+26*v**2.3;x=[-2.35,0,2.35][k];r.location=(x+.02*math.sin(t*50+k)*(v<.3),6,z);r.rotation_euler=(0,.02*math.sin(t*6+k),.25*v);s=.5+.5*min(1,v*8)+.12*math.sin(t*40+k);f1.scale=(s,s,s*1.15) if u>.08 else (.01,)*3
    for k,(o,x,y,s,p) in enumerate(SMK):
      g=max(0,u-.08)*1.5;q=s*min(1.15,g*2.1)*(1+.06*math.sin(t*4+p));o.location=(x*(1+.35*g),y-.6*g,.22*q+.15);o.scale=(q+.001,q+.001,q*.72+.001)
    for g,x,sd in((SK1,-.95,1),(SK2,1.05,-1)):put(g,x,1.1,PI+.15*sd);arm(g,'L' if sd>0 else 'R',-2.7+.25*math.sin(t*12),0,0,-.2);g['body'].location[2]=.07*abs(math.sin(t*7+x));g['head'].rotation_euler[0]=-.3*u
    L((.3,-2.3,.75),(-.25,-2.9,.6),(0,4,2.0),(0,5,4.9),(20,18),5,u,5,(-4,3))
  elif i==5: # looks for his house, running
    mood(.9,.15);put(boy,ls(-1.5,.35,u),ls(1.6,-.35,u),.95);walk(boy,t*13,.75,.05);arm(boy,'L',.7*math.sin(t*13),0,0,-1.0);arm(boy,'R',-.7*math.sin(t*13),0,0,-1.0);face(boy,'sad',.01,-.3);boy['head'].rotation_euler=(0,0,.5*math.sin(t*7));L((1.0,-2.7,.7),(.95,-2.2,.85),(-.9,1.0,1.1),(.25,-.3,1.05),21,(3.9,1.95),u,3,(-5,2))
  elif i==6: # only a tower and the mailbox
    mood(.8,.35);TW.location=(0,10.5,0);MB.location=(.95,.75,0);MB.rotation_euler[2]=.3;put(boy,-.2,.2,PI-.12);boy['head'].rotation_euler=(-.42*sm(u,.15,.6),0,0);arm(boy,'L',.05,-.1-.5*sm(u,.45,.6)*0,0,0);face(boy,'sad');L((.75,-1.75,.95),(.55,-3.0,.45),(0,2,1.7),(0,5.5,5.2),(22,17),(2.1,3.2),u,5,(3,-4))
  elif i==7: # asks the robots
    mood(.75,.5);put(boy,0,-.25,0);face(boy,'sad',.008,-.35);ph.hide_render=ph2.hide_render=False;arm(boy,'R',-1.35,0,-.1,-.15);boy['head'].rotation_euler=(-.12,0,.75*math.sin(u*6.3));
    for r,x,s in((RB[0],-.98,1),(RB[1],1.0,-1)):r.location=(x+s*.0,.55,0);w=max(0,u-.45)*1.9;r.location=(x-s*.9*w*w,.55+1.6*w*w,0);r.rotation_euler=(0,.05*math.sin(t*9+x),s*.55*(1-w*2)+.22*math.sin(t*6.5+x))
    L((.55,-2.75,.75),(-.35,-2.25,1.0),(0,.3,1.25),(0,0,1.15),21,(2.5,2.0),u,3,(4,-3))
  elif i==8: # sits alone and cries
    k=sm(u,0,.1);mood(.5,1);BN.location=(0,.35,0);put(boy,0,.18,0,0);boy['body'].location[2]=ls(.25,.06,k);boy['legL'].rotation_euler[0]=boy['legR'].rotation_euler[0]=-1.3*k;sb=.02*math.sin(t*15)*(u>.45);boy['body'].rotation_euler[0]=.10*k+sb;boy['head'].rotation_euler=(.30*sm(u,.1,.4)+sb,0,.05*math.sin(t*1.5));face(boy,'sad',.006,-.45);cry(t,u>.38);q=sm(u,.42,.55);arm(boy,'L',-.5-.0*q,0,0,-.5);arm(boy,'R',-.5,0,0,-.5);L((1.15,-1.25,1.28),(-2.3,-3.9,1.75),(0,.1,1.05),(0,.7,1.3),(25,20),(1.75,4.6),u,3,(-3,3))
  elif i==9: # a hand on his shoulder
    k=sm(u,.34,.5);mood(.55,1-.35*k);BN.location=(0,.35,0);put(boy,0,.18,0);boy['body'].location[2]=.06;boy['legL'].rotation_euler[0]=boy['legR'].rotation_euler[0]=-1.3;boy['body'].rotation_euler[0]=.08;arm(boy,'L',-.5,0,0,-.5);arm(boy,'R',-.5,0,0,-.5);q=sm(u,.6,.75);cry(t,True);face(boy,'sad' if q<.5 else 'open',.006+.014*q,-.45*(1-q));boy['head'].rotation_euler=(.24*(1-q)-.05*q,0,-.75*q);old['cane'].scale=(.001,)*3
    put(old,ls(-1.6,-.98,k),.30,PI/2,0,1.1);arm(old,'R',-1.42*k,0,.0,-.12);L((.85,-1.2,1.3),(.62,-1.0,1.34),(-.02,.15,1.12),(-.10,.15,1.2),24,(1.6,1.35),u,2.8,(3,-1))
  elif i==10: # te pille!
    mood(1.1,0,.6);k=min(1.1,spring(u*1.4,6,10));put(old,-.52,-.25,.3,.16*abs(math.sin(t*8))*(1-u*.6),1.13);old['cane'].scale=(.001,)*3;arm(old,'L',-2.75*k,0,-.15+.2*math.sin(t*11),-.2);arm(old,'R',-1.35*k,0,0,-.2);face(old,'open',.02);old['head'].rotation_euler=(-.05,.1*math.sin(t*6),.25);put(boy,.62,.05,-.55,.10*max(0,math.sin(u*9))*(u<.35));arm(boy,'L',-1.0*k,0,0,-.9);arm(boy,'R',-1.0*k,0,0,-.9);face(boy,'open',.022);boy['head'].rotation_euler=(0,0,-.35);L((.1,-2.9,.55),(.05,-2.2,.75),(0,0,1.3),(0,0,1.2),21,(2.75,2.0),u,3.5,(-9,2))
  elif i==11:
    mood(1.05,0,.6);put(old,0,-.1,.05,0,1.13);face(old,'smile',.01);L((.25,-1.45,1.3),(.12,-1.15,1.38),(0,-.1,1.36),(0,-.1,1.38),27,1.1,u,2.8,(2,0))
  elif i==13: # 108 years
    mood(1,0,.55);put(old,ls(-.6,-.28,u),ls(.75,-.15,u),.25,0,1.13);walk(old,t*6,.28,.015);arm(old,'R',-.55+.28*math.sin(t*6),0,0,-.25);old['cane'].rotation_euler[0]=.75-.25*math.sin(t*6);arm(old,'L',-.25*math.sin(t*6),0,0,-.2);face(old,'smile',.006+.008*math.sin(t*3));put(boy,.75,.5,-.5);face(boy,'open',.014);boy['head'].rotation_euler=(.02,0,-.35);L((.55,-2.9,.6),(.25,-2.05,.85),(-.3,.4,1.2),(-.1,-.1,1.22),21,(3.5,1.9),u,3,(-4,3))
  elif i==16: # old man still searching
    mood(.9,.2,.3);put(old,ls(-.9,-.1,u),.1,.9-.5*u,0,1.13);walk(old,t*9,.4,.02);arm(old,'L',-2.15,0,-.35,-1.1);arm(old,'R',-.5,0,0,-.2);old['cane'].rotation_euler[0]=.7;old['head'].rotation_euler=(0,0,.7*math.sin(u*6));face(old,'open',.01);L((.5,-2.5,.6),(.5,-2.2,.75),(-.5,.1,1.2),(-.1,.1,1.2),21,2.5,u,3,(6,2))
  elif i==17: # asks a robot
    mood(.9,.2,.3);put(old,-.5,-.1,.95,0,1.13);RB[1].location=(.72,.25,0);RB[1].rotation_euler=(0,.05*math.sin(t*9),-.7+.3*math.sin(t*9));arm(old,'L',-1.5,0,0,-.2);arm(old,'R',-.5,0,0,-.2);old['cane'].rotation_euler[0]=.7;face(old,'open',.012);L((-.35,-2.6,1.0),(.1,-2.35,.9),(.05,0,1.25),(.1,0,1.25),21,2.5,u,3,(-5,-1))
  elif i==18: # the hug
    mood(1.15,0,.9);k=sm(u,0,.16);put(old,ls(-1.1,-.235,k),-.1,PI/2,0,1.08);put(boy,ls(1.1,.215,k),-.1,-PI/2);old['cane'].scale=(.001,)*3;w=.05*math.sin(t*4)*(k>.9);z=.05*math.sin(max(0,u-.16)*9)*math.exp(-u*3)
    for g,s in((old,1),(boy,-1)):arm(g,'L',-1.42,0,-.28*k,-.25*k);arm(g,'R',-1.42,0,.28*k,-.25*k);g['root'].rotation_euler[1]=w;g['root'].location[2]=abs(z);sleep(g,sm(u,.15,.2));face(g,'smile',.01);g['legL'].rotation_euler[0]=.5*math.sin(u*50)*(1-k);g['legR'].rotation_euler[0]=-g['legL'].rotation_euler[0]
    boy['head'].rotation_euler=(-.05,0,-.42*k);old['head'].rotation_euler=(.05,0,.38*k)
    for j,o in enumerate(HT):
      q=u*1.35-.2-j*.085
      if q>0:o.location=((-1)**j*(.35+.09*j)+.1*math.sin(t*3+j),.1+.15*(j%3),1.35+1.9*q);s=.15*min(1,q*7)*(.75+.12*(j%4));o.scale=(s,)*3;o.rotation_euler=(0,.2*math.sin(t*3+j),.5*math.sin(t*2+j))
    an=ls(-.75,.55,sm(u));rr=ls(3.1,1.95,sm(u));look((rr*math.sin(an),-.1-rr*math.cos(an),ls(.65,1.15,u)),(0,-.1,ls(1.05,1.22,u)),22,rr-.15,3.2,ls(-5,3,u))
  elif i==19: # his turn to count
    mood(1);WL.location=(0,.75,0);k=sm(u,.0,.3);put(boy,ls(-.9,0,k),ls(-.9,.28,k),ls(PI-.9,PI,k));
    if k<.98:walk(boy,t*12,.6,.03)
    q=sm(u,.25,.4);arm(boy,'L',-2.45*q,0,-.25*q,-.75*q);arm(boy,'R',-2.45*q,0,.25*q,-.75*q);boy['head'].rotation_euler=(.12*q,0,0);put(old,1.35,-.55,-.75-1.2*sm(u,.6,.8),0,1.13);old['cane'].scale=(.001,)*3;face(old,'smile',.012);arm(old,'L',-1.9*(1-sm(u,.55,.75)),0,0,-.3);old['root'].location.x+=1.9*sm(u,.68,1);walk(old,t*11,.5,.03) if u>.66 else None
    L((-.7,-3.1,.7),(-.35,-2.1,1.0),(.2,.5,1.35),(.1,.6,1.35),20,(3.5,2.5),u,3.5,(5,-3))
    for o in NU:o.hide_render=True
  elif i==20: # one to ten
    mood(1);WL.location=(0,.75,0);put(boy,0,.28,PI);arm(boy,'L',-2.45,0,-.25,-.75);arm(boy,'R',-2.45,0,.25,-.75);n=min(9,int(u*10.5));boy['head'].rotation_euler=(.12+.05*abs(math.sin(u*31)),0,0);boy['body'].location[2]=.02*abs(math.sin(u*31))
    for j,o in enumerate(NU):o.hide_render=j!=n
    L((-.75,-1.75,.75),(.1,-1.5,1.25),(.35,.5,1.55),(.55,.6,1.9),20,(2.1,2.1),u,3.5,(-8,2))
  elif i==21: # turns round: nobody
    mood(1,.1*u);WL.location=(0,.9,0);k=sm(u,.08,.32);put(boy,0,ls(.3,-.15,k),PI*(1-k));face(boy,'smile' if u<.55 else 'open',.012);arm(boy,'L',-2.2*sm(u,.5,.62),0,-.35,-1.0*sm(u,.5,.62));boy['head'].rotation_euler=(0,0,.75*math.sin(max(0,u-.35)*9))
    for j,o in enumerate(NU):o.hide_render=j!=9
    L((.35,-1.7,1.05),(-1.3,-4.6,1.9),(0,.1,1.2),(.1,1,1.9),(23,19),(1.6,4.6),u,3,(2,-4))
  elif i==22: # the friend climbs in and shuts the door
    mood(.85,.2,0,.25);k=sm(u,.5,.85);frz(0,.4,1.85*(1-k**1.5));put(old,0,.33,0,0,1.0);old['body'].location[2]=.235;old['cane'].scale=(.001,)*3;face(old,'smile',.014);arm(old,'L',(-2.35+.0*u)*(1-sm(u,.35,.5)),0,.25*math.sin(t*14)*(1-sm(u,.35,.5)),-.3*(1-k));old['head'].rotation_euler=(0,.1*math.sin(t*7),0);sh=.03*math.exp(-max(0,u-.86)*25)*math.sin(u*120) if u>.86 else 0;L((.95,-2.55,.6),(.4,-1.75,.85),(0,.2,1.15),(0,.2,1.25),20,(2.7,2.0),u,3.2,(5,0));co.location.z+=sh
  else: # sleeps smiling, frost closes in
    nn=sm(u,.25,1);mood(.85,.25*nn,0,.25+.35*nn);frz(0,.4,0);F['frost'].scale=(1,1+.5*nn,1);put(old,0,.33,0,0,1.0);old['body'].location[2]=.235;old['cane'].scale=(.001,)*3;face(old,'smile',.012*(1-nn));kz=sm(u,.48,.66);sleep(old,kz if kz>0 else (1 if .2<u<.235 else 0));old['head'].rotation_euler=(.10*kz+.018*math.sin(t*3),.15*sm(u,.55,.9),.1*math.sin(t*2)*(1-kz));snow(old,u>.55);L((.5,-1.25,1.15),(0,-.68,1.38),(0,.3,1.38),(0,.3,1.42),26,(1.6,1.02),u,2.8,(4,-1))
t0=time.time()
for f in FR:
  p=f'{OUT}/{f:04d}.png'
  if os.path.exists(p):continue
  pose(f);sc.render.filepath=p;bpy.ops.render.render(write_still=True);print('F',f,round(time.time()-t0,1),flush=True)
