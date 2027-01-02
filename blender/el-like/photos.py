import sys,bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from sets import *
which=sys.argv[1];s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.samples=24;c.use_denoising=True;c.max_bounces=3
s.render.resolution_x=s.render.resolution_y=600
w=bpy.data.worlds.new("w");s.world=w;w.use_nodes=True;bg=w.node_tree.nodes["Background"];bg.inputs[0].default_value=(.45,.65,1,1);bg.inputs[1].default_value=.8
sun=bpy.data.lights.new("s","SUN");sun.energy=3.6;sun.color=(1,.88,.7);sun.angle=.05;link(bpy.data.objects.new("s",sun),None,(0,0,5),(math.radians(50),0,math.radians(-35)))
E=ex();cam=bpy.data.cameras.new("c");cam.lens=45;co=link(bpy.data.objects.new("c",cam),None,(0,-3.6,1.5),(math.radians(89),0,0));s.camera=co
g=empty()
if which=='monte':
    box(mat("#7CC46A",.9,bump=.3),None,(0,3,-.05),(30,14,.1));
    for x,y,h,r in ((-3,9,5,3.4),(1,10,6.5,4),(4.6,9,4.6,3)):
        cone(mat("#7D86B8",.8),r,h,None,(x,y,0),seg=7);cone(mat("#FFFFFF",.7),r*.36,h*.33,None,(x,y-.05,h*.69),seg=7)
    for x in (-2.2,-1.5,1.7,2.4): cone(mat("#3E8E5A",.8),.4,1.5,None,(x,3,.2),seg=8)
    E.pose(lh=(-.45,-.1,.35),rh=(.45,-.1,.35),lcurl=.05,rcurl=.05,mouth=.45,wide=1.9,head=(0,.12,0))
elif which=='playa':
    box(mat("#F7DCA0",.95,bump=.3),None,(0,0,-.05),(30,8,.1));box(mat("#35B5D0",.2),None,(0,14,-.04),(40,20,.1));box(mat("#fff",.6),None,(0,4.05,-.02),(40,.25,.1),bevel=.03)
    u=empty(None,(1.15,1.2,0),(0,.15,0));lathe(mat("#fff"),[(.03,0),(.03,2.3)],u)
    lathe(stripes("#F26D8F","#FFF6E8",1.6,0),smooth_prof([(1.15,1.95),(.95,2.2),(.5,2.42),(.01,2.5)]),u)
    sphere(stripes("#FFD166","#46B6FF",3,0),None,(-.95,.2,.27),.27)
    E.pose(rh=(.28,-.18,.42),rcurl=.1,lh=(-.3,-.15,-.02),mouth=.5,wide=1.9,head=(0,-.15,.1))
elif which=='cumple':
    bg.inputs[0].default_value=(1,.7,.75,1);box(mat("#8E6BD0",.8),None,(0,2,2),(12,.1,8));box(mat("#FFE3B8",.8),None,(0,0,-.05),(12,8,.1))
    for k,(x,z) in enumerate(((-1.3,2.3),(-1.0,1.8),(1.05,2.3),(1.4,1.85),(-1.6,1.7))): sphere(mat(("#FFD166","#F26D8F","#46B6FF")[k%3],.2,spec=.7),None,(x,1,z),(.24,.24,.3))
    cone(mat("#FFD166"),.14,.34,E.H,(0,0,.72));E.bun.hide_render=True;show(E.bun,False)
    t=empty(None,(0,-.62,1.0));lathe(mat("#FFF3E2",.6),[(.36,0),(.37,.02),(.37,.2),(.36,.22)],t);lathe(mat("#F26D8F",.5),[(.38,.19),(.385,.22),(.37,.26),(.01,.26)],t)
    for k in range(5): lathe(mat("#46B6FF"),[(.016,.24),(.016,.4)],t,(-.2+.1*k,-.08,0),seg=10);sphere(mat("#FFC22E",emit=6),t,(-.2+.1*k,-.08,.44),(.02,.02,.04),seg=10)
    E.pose(loc=(0,0,0),lh=(-.28,-.35,-.25),rh=(.28,-.35,-.25),mouth=.6,wide=1.9)
else:
    bg.inputs[0].default_value=(1,.75,.5,1);box(mat("#FFC15E",.8),None,(0,1,2),(12,.1,8));co.location=(0,-2.1,1.75);E.pose(mouth=.35,wide=1.9,head=(0,.1,.1))
s.render.filepath=f'/root/work/ph_{which}.png';bpy.ops.render.render(write_still=True)
