from house import *
setup(24,100,1);camset();sc.render.resolution_x=960;sc.render.resolution_y=720
bk=[mat('fb%d'%i,c,.9,0,.5,20,.25,9) for i,c in enumerate(['#a5492f','#b55a3a','#8f3d28'])];q=random.Random(1)
box('m',(2.6,.09,1.02),(.95,.62,.5),mat('mr','#b8aea0',.95,0,.4,30),0)
for j in range(9):
  for i in range(11):
    x=-.32+i*.24+(j%2)*.12
    if j>6 and i<3+(j-6)*2:continue
    box('b',(.225,.12,.105),(x,.60,.06+j*.118),q.choice(bk),.01,(0,0,q.uniform(-.02,.02)),seg=2)
box('f',(9,9,.1),(0,0,-.05),mat('fg','#b9a27a',.95,0,.5,8,.2,2),0)
F=kid('friend',(-.15,-.05,0),.25)
for o in F['head'].children:
  if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='hair2S':o.data.materials[0]=mat('hairF','#c9601f',.5,0,.5,11,.25,5)
B=F['body']
for o in F['head'].children:
  if o.type=='MESH' and o.data.materials[0].name in('capS','capD'):o.data.materials[0]=mat('helm','#f2b81e',.35,coat=.6)
bd=mat('bdf','#a8501a',.8,0,.6,40)
for s in(-1,1):box('ms',(.085,.04,.034),(s*.04,-.176,.118),bd,.013,(0,s*.25,0),F['head'])
box('ve',(.475,.262,.30),(0,0,.82),mat('vest','#f07a1e',.8,0,.3,120),.02,p=B)
for x in(-.13,.13):box('vs',(.05,.27,.305),(x,0,.82),mat('vst','#f4f0c0',.5,emit=.3),.01,p=B)
F['armR'].rotation_euler=(-2.5,0,-.15);F['armL'].rotation_euler=(-1.5,0,.5);F['armLe'].rotation_euler=(-.2,0,0);face(F,'smile')
tr=empty('tr',(0,-.10,-.26),F['armLe']);box('t',(.16,.10,.012),(0,-.1,0),steel,.004,p=tr);cyl('th',.018,.12,(0,.03,0),wood,(math.pi/2,0,0),tr)
K=clean(kid('boy'));s=.62;K['root'].scale=(s,s,s);K['root'].location=(-.13,.14,.90);K['legL'].location.x=.42;K['legR'].location.x=-.42;K['legL'].rotation_euler=(-.75,0,0);K['legR'].rotation_euler=(-.75,0,0);K['armL'].rotation_euler=(-2.7,.5,0);K['armR'].rotation_euler=(-.9,0,.2);face(K,'smile',.015)
for o in F['head'].children:
  if o.name.startswith(('bm','bg','bt')):pass
for o in F['snow'].children:o.hide_render=True
build_sky();lib.su.energy=4.5;lib.ar.energy=30
for x,y,z in((-2.2,3.2,1),(2.4,3.6,1.1)):tree(x,y,z,3)
look((.55,-3.1,1.25),(.12,.1,1.08),40,3.2,4,-3);sc.render.filepath='tx/foto0.png';bpy.ops.render.render(write_still=True)
