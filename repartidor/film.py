# EL REPARTIDOR SOS VOS · rodaje. uso: python film.py frames "0,24,48" out_dir  |  python film.py range a b out_dir
import time,sys,os,json,math,random
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *
TL=json.load(open(HERE+os.environ.get('TLF','/timeline.json')));FPS=24;ENV=TL['env'];W={k:v for k,v in TL['w'].items()};DUR=TL['dur']
sc=bpy.context.scene;r=sc.render;r.engine='CYCLES';sc.cycles.use_denoising=True;sc.cycles.samples=int(os.environ.get('SPP',7))
sc.cycles.use_light_tree=False;sc.cycles.use_adaptive_sampling=False;r.use_simplify=True;sc.cycles.use_fast_gi=True;sc.cycles.ao_bounces_render=1;w_ao=.25;sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2;sc.cycles.transmission_bounces=1;sc.cycles.caustics_reflective=sc.cycles.caustics_refractive=False;sc.cycles.sample_clamp_indirect=4
r.resolution_x,r.resolution_y=[int(v) for v in os.environ.get('SIZE','576x1024').split('x')];r.use_persistent_data=True;r.image_settings.file_format='JPEG';r.image_settings.quality=96
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Punchy';sc.view_settings.exposure=1.05
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;BG=w.node_tree.nodes['Background'];BG.inputs[0].default_value=(.50,.30,.80,1)
def cl(x,a=0,b=1):return max(a,min(b,x))
def sm(t,a,b):x=cl((t-a)/(b-a));return x*x*(3-2*x)
def eo(t,a,b):x=cl((t-a)/(b-a));return 1-(1-x)**3
def back(t,a,b):x=cl((t-a)/(b-a));c=1.9;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def mix(a,b,k):return a+(b-a)*k
def mv(a,b,k):return V(a).lerp(V(b),k)
def nz(t,s):return noise.noise(V((t,s*7.3,1.7)))
# ---------- materiales de decorado (acabado pulido: madera con vetas, yeso, telas)
def nodos(name,rough,coat=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.25;return m,nt,b,nt.links.new
LC=lambda c:tuple(x**2.2 for x in c)+(1,)
def veta(name,c1,c2,eje='Z',rough=.42,coat=.25,tablas=None,junta=(.16,.07,.05)):
    """madera: vetas estiradas por el eje; tablas=(largo,ancho) hace tarima en el plano xy"""
    m,nt,b,L=nodos(name,rough,coat);N=nt.nodes.new;tc=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');s={'X':(1.2,16,16),'Y':(16,1.2,16),'Z':(16,16,1.2)}[eje];mp.inputs['Scale'].default_value=s
    L(tc.outputs['Object'],mp.inputs['Vector']);n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.6;n.inputs['Detail'].default_value=5;n.inputs['Distortion'].default_value=.9;L(mp.outputs[0],n.inputs['Vector'])
    r=N('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.34;r.color_ramp.elements[1].position=.66;r.color_ramp.elements[0].color=LC(c2);r.color_ramp.elements[1].color=LC(c1);L(n.outputs['Fac'],r.inputs['Fac']);col=r.outputs[0];hgt=n.outputs['Fac']
    if tablas:
        m2=N('ShaderNodeMapping');m2.inputs['Rotation'].default_value=(0,0,math.pi/2 if eje=='Y' else 0);L(tc.outputs['Object'],m2.inputs['Vector']);k=N('ShaderNodeTexBrick');k.offset=.37;k.inputs['Scale'].default_value=1;k.inputs['Brick Width'].default_value=tablas[0];k.inputs['Row Height'].default_value=tablas[1];k.inputs['Mortar Size'].default_value=.005;k.inputs['Mortar Smooth'].default_value=.3
        k.inputs['Color1'].default_value=(1.12,1.08,1.0,1);k.inputs['Color2'].default_value=(.58,.50,.50,1);k.inputs['Mortar'].default_value=LC(junta);L(m2.outputs[0],k.inputs['Vector'])
        x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L(col,x.inputs[6]);L(k.outputs['Color'],x.inputs[7]);col=x.outputs[2]
        a=N('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=-2.2;L(k.outputs['Fac'],a.inputs[0]);L(n.outputs['Fac'],a.inputs[2]);hgt=a.outputs[0]
    L(col,b.inputs['Base Color']);bp=N('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.008;L(hgt,bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal']);MATS[name]=m;return m
wall=mat('pared',(.97,.68,.44),.85,.22,14,.10,1.1);wallT=mat('paredT',(.20,.50,.52),.85,.2,14,.12,1.1);ceil=mat('techo',(.97,.84,.68),.9,.15,20,.06,1.5)
woodF=veta('tarimaY',(.80,.42,.22),(.56,.25,.13),'Y',.34,.45,(1.5,.16));woodX=veta('tarimaX',(.80,.42,.22),(.56,.25,.13),'X',.34,.45,(1.5,.16))
wood=veta('madera',(.78,.42,.22),(.60,.28,.14));woodD=veta('maderaO',(.50,.24,.14),(.34,.14,.08));viga=veta('viga',(.58,.30,.17),(.40,.18,.10),'X',.55,.1)
pap=mat('papel',(.98,.66,.45),.82,.22,14,.09,1.2);wain=mat('zocalo',(.97,.88,.74),.5,.05,20,.05,2,coat=.25);teal=mat('teal',(.05,.47,.47),.42,.08,20,.12,2,coat=.3);coral=mat('coral',(.93,.36,.28),.55,.1,60,.1,3)
carp=mat('alfombra',(.98,.86,.74),.97,.9,260,.10,5,sheen=.5);carpT=mat('alfT',(.04,.42,.45),.97,.9,260,.12,5,sheen=.4);carpR=mat('alfR',(.90,.34,.30),.97,.9,260,.12,5,sheen=.4)
gold=mat('oro',(.93,.66,.28),.22,metal=1);steel=mat('acero',(.74,.72,.74),.26,.08,160,.12,4,metal=1);cream=mat('crema',(.98,.92,.80),.5,.05,40,.04,3,coat=.2)
sofa=mat('sofa',(.03,.40,.40),.9,.45,260,.16,4,sheen=.6);cush=mat('cojin',(.98,.66,.16),.9,.5,240,.1,4,sheen=.5);cush2=mat('cojin2',(.93,.34,.22),.9,.5,240,.1,4,sheen=.5);black=mat('negroP',(.05,.04,.06),.3,coat=.4);card=mat('carton',(.86,.64,.42),.85,.25,90,.14,5)
leaf=mat('hoja',(.22,.55,.24),.42,.15,30,.35,5,coat=.25);leaf2=mat('hoja2',(.45,.66,.22),.42,.15,30,.3,5,coat=.25);terra=mat('terracota',(.90,.44,.27),.7,.2,60,.12,4);flor=mat('flor',(.98,.42,.46),.6)
glowW=mat('luzC',(1,.80,.50),.5,emit=9);glowF=mat('luzF',(1,.93,.84),.5,emit=6);green=mat('led',(.3,1,.4),.5,emit=5);redL=mat('ledR',(1,.15,.1),.5,emit=6);screen=mat('tv',(.45,.55,1),.5,emit=3.2);phoneS=mat('telS',(.75,.88,1),.3,emit=3);whiteP=mat('blancoP',(.97,.95,.90),.35,coat=.5)
LIB=[mat('lib%d'%i,c,.65,.1,80) for i,c in enumerate(((.90,.32,.24),(.05,.47,.47),(.98,.70,.22),(.97,.88,.72),(.36,.55,.30),(.62,.30,.48),(.95,.52,.26)))]
fnt=bpy.data.fonts.load(HERE+'/fonts/Lilita.ttf') if os.path.exists(HERE+'/fonts/Lilita.ttf') else None
def bx(x0,x1,y0,y1,z0,z1,m,b=0):return('box',T(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)),m,dict(s=(x1-x0,y1-y0,z1-z0),b=b,seg=3))
# --- piezas de atrezo
def planta(x,y,z,s=1,n=14,pot=terra,lf=leaf,sd=0,ancho=.085):
    q=random.Random(sd);P=[('loft',T((x,y,z))@S(s),pot,dict(n=12,rings=[(0,.10,.10),(.02,.115,.115),(.24,.155,.155),(.25,.175,.175),(.30,.175,.175),(.305,.15,.15),(.27,.14,.14)]))]
    for i in range(n):P.append(('hoja',T((x,y,z+.26*s))@R(i*137.5+q.uniform(-12,12),'Z')@R(16+40*((i*.618)%1),'X')@S(s*q.uniform(.8,1.15)),lf,dict(l=.62,w=ancho)))
    return P
def libros(x0,x1,y,z,prof=.17,hmax=.27,sd=0,eje='X'):
    q=random.Random(sd);P=[];x=x0
    while x<x1-.03:
        w=q.uniform(.024,.050)
        if q.random()<.07:x+=.07;continue
        h=hmax*q.uniform(.68,.98);tl=q.choice((0,0,0,0,0,9));c=(x+w/2,y,z+h/2) if eje=='X' else (y,x+w/2,z+h/2);mm=LIB[q.randrange(7)]
        P.append(('box',T(c)@R(tl,'Y' if eje=='X' else 'X'),mm,dict(s=(w*.94,prof,h) if eje=='X' else (prof,w*.94,h),b=.006,seg=2)))
        if q.random()<.5:P.append(('box',T(c)@R(tl,'Y' if eje=='X' else 'X')@T((0,0,h*.25)),gold if q.random()<.4 else cream,dict(s=(w*.96,prof+.003,.016) if eje=='X' else (prof+.003,w*.96,.016))))
        x+=w+(.02 if tl else 0)
    return P
def guirnalda(a,b,cae,n,sd=0,luz=False):
    a,b=V(a),V(b);P=[];C=[LIB[0],LIB[1],LIB[2],LIB[3],LIB[6]];f=lambda u:a.lerp(b,u)+V((0,0,-cae*4*u*(1-u)));d=(b-a).normalized();an=math.degrees(math.atan2(d.y,d.x))
    for i in range(n*2):
        p,q=f(i/(2*n)),f((i+1)/(2*n));P.append(('cyl',aim((p+q)/2,q,V((0,0,1))),black if luz else cream,dict(r=.004,h=(q-p).length*1.05,n=6)))
    for i in range(n):
        p=f((i+.5)/n)
        if luz:P+=[('cyl',T(p+V((0,0,-.018))),black,dict(r=.011,h=.03,n=10)),('ico',T(p+V((0,0,-.05)))@S(1,1,1.25),glowB,dict(r=.021,n=2))]
        else:P.append(('box',T(p+V((0,0,-.075)))@R(an,'Z')@R(6*math.sin(i*2.1),'X'),C[i%5],dict(s=(.12,.004,.15),f=lambda v:V((v.x*(1 if v.z>0 else .06),v.y,v.z)))))
    return P
glowB=mat('bombita',(1,.74,.36),.4,emit=5)
def cuadro(M0,w_,h_,fondo,figs,marco=wood):
    return [('box',M0,marco,dict(s=(w_+.08,.035,h_+.08),b=.012,seg=3)),('box',M0@T((0,-.014,0)),cream,dict(s=(w_,.014,h_))),('box',M0@T((0,-.018,0)),fondo,dict(s=(w_*.80,.012,h_*.80)))]+[('uv',M0@T((x,-.025,z))@S(a,.006,b),m,dict(r=1)) for x,z,a,b,m in figs]
# ---------- pasillo: x 0..2.2, y -3..12 ; puerta del depto en x=0, y 2.55..3.45
p=[bx(-.1,2.3,-3,14.4,-.1,0,woodF),bx(-.1,2.3,-3,12,2.75,2.85,ceil),bx(.52,1.68,-3,11.7,0,.016,carpT,.006),bx(.58,1.62,-3,11.64,0,.019,carp,.005),bx(.63,.66,-3,11.6,0,.021,carpR),bx(1.54,1.57,-3,11.6,0,.021,carpR)]
for y0,y1,z0,z1 in((-3,2.55,0,2.75),(3.45,12,0,2.75),(2.55,3.45,2.12,2.75)):p+=[bx(-.1,-.05,y0,y1,z0,z1,wall),bx(-.05,0,y0,y1,z0,z1,pap)]
p+=[bx(2.2,2.3,-3,12,0,2.75,pap)]
DR_=[0,6.2,9.2]  # puertas de la izquierda y derecha: huecos del friso
def friso(x,q,huecos):
    P=[];y=-3
    while y<12:
        if not any(a-.06<y+.06<b+.06 for a,b in huecos):P.append(bx(min(x,x+q*.022),max(x,x+q*.022),y+.003,y+.117,.10,.97,wain,.008))
        y+=.12
    ys=sorted(huecos);a=-3
    for c,d in ys+[(12,12)]:
        if c>a:P+=[bx(min(x,x+q*.05),max(x,x+q*.05),a,c,.96,1.02,cream,.014),bx(min(x,x+q*.036),max(x,x+q*.036),a,c,0,.15,cream,.012)]
        a=d
    return P
IZ=[(y-.52,y+.52) for y in(-.4,3,6.2,9.2)];DE=[(y-.52,y+.52) for y in(0,6,9)]
p+=friso(0,1,IZ)+friso(2.2,-1,DE)+[bx(0,.05,-3,12,2.66,2.75,cream,.02),bx(2.15,2.2,-3,12,2.66,2.75,cream,.02)]
def puerta(x,y,q):
    a=x;return [bx(min(a,a+q*.06),max(a,a+q*.06),y-.54,y-.45,0,2.12,cream,.014),bx(min(a,a+q*.06),max(a,a+q*.06),y+.45,y+.54,0,2.12,cream,.014),bx(min(a,a+q*.07),max(a,a+q*.07),y-.58,y+.58,2.12,2.24,cream,.018)]
def hoja_(x,y,q,m):
    f=lambda a,b:(min(x+q*a,x+q*b),max(x+q*a,x+q*b));P=[bx(*f(0,.035),y-.45,y+.45,0,2.12,m,.006)]
    for z0,z1 in((.18,.92),(1.08,1.96)):
        for k in(0,1):P+=[bx(*f(.03,.046),y-.36+k*.38,y-.02+k*.38,z0,z1,m,.014),bx(*f(.04,.054),y-.32+k*.38,y-.06+k*.38,z0+.04,z1-.04,m,.012)]
    return P+[('uv',T((x+q*.10,y-.36*q,1.02)),gold,dict(r=.036)),('cyl',T((x+q*.05,y-.36*q,1.02))@R(90,'Y'),gold,dict(r=.045,h=.014)),bx(*f(0,.012),y-.44,y+.44,.02,.14,gold,.004)]
for y,m in((0,teal),(6,wood),(9,coral)):p+=puerta(2.2,y,-1)+hoja_(2.2,y,-1,m)
for y,m in((6.2,coral),(9.2,teal),(-.4,wood)):p+=puerta(0,y,1)+hoja_(0,y,1,m)
p+=puerta(0,3,1)
for y in[-2+1.45*i for i in range(10)]:p.append(bx(0,2.2,y-.07,y+.07,2.60,2.76,viga,.02))
# apliques
SC=[(0,1.35),(2.2,4.5),(0,4.6),(2.2,7.5),(0,7.7),(2.2,10.5),(2.2,1.5)]
for x,y in SC:
    q=1 if x==0 else -1;p+=[('cyl',T((x+q*.012,y,1.72))@R(90,'Y'),gold,dict(r=.055,h=.024)),('torus',T((x+q*.055,y,1.74))@R(90,'X'),gold,dict(r=.045,q=.009,n=20,m=8,arc=180)),('cyl',T((x+q*.10,y,1.77)),gold,dict(r=.03,h=.02)),('loft',T((x+q*.10,y,1.78)),glowW,dict(n=12,rings=[(0,.045,.045),(.06,.065,.065),(.15,.088,.088),(.155,.07,.07)]))]
# cuadros
p+=cuadro(T((2.18,3,1.72))@R(-90,'Z'),.66,.66,teal,[(0,-.02,.17,.17,cush),(.09,.11,.10,.05,cream),(-.1,-.17,.14,.05,coral)])
p+=cuadro(T((2.18,2.25,1.62))@R(-90,'Z'),.30,.40,coral,[(0,0,.08,.11,cream)],cream)+cuadro(T((2.18,3.78,1.60))@R(-90,'Z'),.32,.42,cush,[(0,.03,.07,.07,coral),(0,-.1,.02,.06,leaf)],teal)
for x,y,q,fo_,m in((.02,5.2,90,cush,teal),(.02,7.0+.05,90,teal,wood),(.02,8.2,90,coral,cream),(2.18,8.1,-90,cush,wood),(2.18,7.05,-90,coral,teal),(2.18,10.1,-90,teal,cream),(.02,10.3,90,cush,wood),(2.18,.95,-90,coral,wood),(.02,.72,90,teal,cream)):p+=cuadro(T((x,y,1.62))@R(q,'Z'),.34,.44,fo_,[(0,.02,.08,.09,cream),(.05,-.1,.06,.04,leaf)],m)
# mesitas, plantas, paraguas, paquetes, zapatos
def mesita(x,y,s=1):return [bx(x-.15,x+.15,y-.28,y+.28,.70,.74,wood,.014),bx(x-.13,x+.13,y-.25,y+.25,.58,.70,teal,.01)]+[('cyl',T((x+a*.11,y+b*.23,.29)),wood,dict(r=.016,r2=.022,h=.58)) for a in(-1,1) for b in(-1,1)]+[('uv',T((x-.14*(1 if x>1 else -1),y,.64)),gold,dict(r=.014))]
p+=mesita(2.02,7.5)+planta(2.02,7.62,.74,.55,12,cush,leaf2,3)+[('loft',T((2.02,7.32,.74)),coral,dict(n=12,rings=[(0,.05,.05),(.06,.075,.075),(.14,.04,.04),(.17,.03,.03),(.19,.045,.045)]))]+mesita(.18,8.35)+planta(.17,8.45,.74,.5,12,coral,leaf,5)
p+=planta(.24,11.35,0,1.25,18,terra,leaf,1)+planta(1.98,11.35,0,1.2,18,teal,leaf2,2)+planta(1.99,5.0,0,1.0,16,coral,leaf,4)+planta(.2,5.35,0,.85,14,cream,leaf2,6)+planta(2.0,2.1,0,1.0,16,teal,leaf,7)
p+=[('cyl',T((2.09,4.32,.30)),mat('ext',(.92,.14,.10),.22,coat=.9),dict(r=.07,h=.38)),('uv',T((2.09,4.32,.49))@S(1,1,.6),mat('ext',(.9,.1,.1)),dict(r=.07)),('cyl',T((2.09,4.32,.55)),black,dict(r=.022,h=.06)),('cyl',T((2.09,4.32,.30)),cream,dict(r=.0715,h=.10))]
p+=[bx(1.84,2.14,10.0,10.34,0,.26,card,.008),bx(1.87,2.11,10.03,10.28,.26,.46,card,.008),bx(1.97,2.01,10.0,10.34,.0,.264,coral),bx(.06,.34,7.35,7.6,0,.2,card,.008)]
p+=guirnalda((.03,3.9,2.56),(2.17,5.3,2.56),.22,11)+guirnalda((2.17,5.3,2.56),(.03,6.9,2.56),.22,11)+guirnalda((.03,8.2,2.56),(2.17,9.8,2.56),.22,11)+guirnalda((2.12,-1,2.5),(2.12,2.6,2.5),.16,13,0,True)+guirnalda((2.12,2.6,2.5),(2.12,6.2,2.5),.16,13,0,True)+guirnalda((.08,3.7,2.5),(.08,8.2,2.5),.16,15,0,True)
# felpudo, timbre
p+=[bx(.03,.50,2.6,3.4,0,.022,mat('felpudo',(.62,.42,.24),.98,.9,260,.2,6),.008),bx(.07,.46,2.65,3.35,0,.024,carpT,.004),bx(.10,.43,2.69,3.31,0,.026,mat('felpudo',(.6,.4,.2)),.004)]
p+=[bx(0,.022,2.185,2.315,1.14,1.36,gold,.012),bx(0,.027,2.197,2.303,1.155,1.345,teal,.012),('cyl',T((.030,2.25,1.25))@R(90,'Y'),gold,dict(r=.036,h=.010)),('uv',T((.034,2.25,1.25))@S(.45,1,1),whiteP,dict(r=.027))]
# ascensor en y=12
p+=[bx(-.1,.35,12,12.12,0,2.85,pap),bx(1.85,2.3,12,12.12,0,2.85,pap),bx(.35,1.85,12,12.12,2.15,2.85,pap),bx(.25,.37,11.93,12.14,0,2.12,gold,.016),bx(1.83,1.95,11.93,12.14,0,2.12,gold,.016),bx(.25,1.95,11.93,12.14,2.12,2.24,gold,.016),bx(.80,1.40,11.94,12,2.31,2.53,gold,.02),bx(.82,1.38,11.93,12,2.33,2.51,black,.01),bx(1.99,2.09,11.97,12,1.08,1.32,gold,.01),('uv',T((2.04,11.965,1.24))@S(1,.4,1),glowW,dict(r=.02)),('uv',T((2.04,11.965,1.16))@S(1,.4,1),whiteP,dict(r=.02))]
p+=[bx(.0,.05,12.1,14.4,0,2.5,teal),bx(2.15,2.2,12.1,14.4,0,2.5,teal),bx(0,2.2,14.35,14.4,0,2.5,teal),bx(0,2.2,12.1,14.4,2.45,2.5,cream),bx(.5,1.7,12.6,14,2.43,2.452,glowF)]
p+=[bx(-.1,2.3,-3.1,-3,0,2.75,pap)]
obj('pasillo',p)
for y,n in((0,'4C'),(6,'4E'),(9,'4F')):text(n,.13,gold,T((2.135,y,2.02))@R(-90,'Z')@R(90,'X')@T((0,-.02,0)),.006,fnt)
NUM=text('4',.18,redL,T((1.1,11.92,2.42))@R(90,'X'),.003,fnt)
DL,DR=[obj('pa',[bx(0,.75,-.02,.02,0,2.13,steel,.006)]+[bx(.05,.70,-.032,-.018,z0,z1,mat('acero2',(.62,.60,.64),.30,.06,160,metal=1),.012) for z0,z1 in((.12,.95),(1.05,2.0))]) for _ in(0,1)]
# puerta protagonista: bisagra en y=3.45
DOOR=obj('puertaH',[bx(-.045,0,-.9,0,0,2.12,teal,.006)]+[bx(x0,x1,-.9+a,-.9+a+.34,z0,z1,teal,.012) for x0,x1 in((-.058,-.044),(-.002,.012)) for a in(.08,.47) for z0,z1 in((.18,.92),(1.08,1.40))]+[bx(x0,x1,-.9+a+.04,-.9+a+.30,z0+.04,z1-.04,teal,.010) for x0,x1 in((-.066,-.050),(.004,.020)) for a in(.08,.47) for z0,z1 in((.18,.92),(1.08,1.40))]+[('uv',T((x,-.82,1.02)),gold,dict(r=.037)) for x in(-.10,.055)]+[('cyl',T((x,-.82,1.02))@R(90,'Y'),gold,dict(r=.046,h=.014)) for x in(-.05,.006)]+[('cyl',T((.004,-.45,1.5))@R(90,'Y'),gold,dict(r=.018,h=.02))])
NUMD=text('4B',.16,gold,M(),.008,fnt);NUMD.parent=DOOR;NUMD.matrix_local=T((.014,-.45,1.74))@R(90,'Z')@R(90,'X')
# ---------- living x -6..0, y 0..6
l=[bx(-6,-.1,0,6,-.1,0,woodX),bx(-6,-.1,0,6,2.75,2.85,ceil),bx(-6.1,-6,0,6,0,2.75,wallT),bx(-6,-.1,-.1,0,0,2.75,wall)]
for x0,x1,z0,z1 in((-6,-5,0,2.75),(-3.3,-.1,0,2.75),(-5,-3.3,0,1.15),(-5,-3.3,2.35,2.75)):l+=[bx(x0,x1,6,6.1,z0,z1,wall)]
l+=[bx(-5.08,-3.22,5.92,6.02,1.07,1.16,cream,.016),bx(-5.08,-3.22,5.93,6.02,2.34,2.43,cream,.016)]+[bx(x-.045,x+.045,5.94,6.02,1.1,2.4,cream,.012) for x in(-5.03,-3.27)]+[bx(x-.018,x+.018,5.96,6.02,1.1,2.4,cream,.006) for x in(-4.59,-4.15,-3.71)]+[bx(-5,-3.3,5.96,6.02,1.74,1.776,cream,.006)]
l+=[bx(-6,-.1,5.955,6,0,.16,cream,.014),bx(-6,-.1,5.95,6,2.66,2.75,cream,.02),bx(-6,-5.95,0,6,2.66,2.75,cream,.02),bx(-.14,-.1,0,6,2.66,2.75,cream,.02)]
for y in(.7,1.9,3.1,4.3,5.5):l.append(bx(-6,-.1,y-.08,y+.08,2.58,2.76,viga,.022))
cur=mat('cortina',(.03,.42,.43),.9,.3,200,.14,4,sheen=.5)
for x0 in(-5.56,-3.28):l+=[('loft',T((x0+i*.085,5.9,0)),cur,dict(n=8,rings=[(.15,.06,.055),(1.2,.05,.05),(2.5,.05,.035)])) for i in range(6)]
l+=[('cyl',T((-4.15,5.9,2.53))@R(90,'Y'),gold,dict(r=.018,h=3.0))]+[('uv',T((-4.15+a*1.52,5.9,2.53)),gold,dict(r=.04)) for a in(-1,1)]
# sofa (centro -4.1, 5.2, mira a -y)
sx=-4.1
l+=[bx(sx-1.05,sx+1.05,4.72,5.62,.14,.40,sofa,.05),bx(sx-.99,sx-.005,4.64,5.35,.37,.55,sofa,.07),bx(sx+.005,sx+.99,4.64,5.35,.37,.55,sofa,.07),bx(sx-1.05,sx-.005,5.33,5.66,.45,1.02,sofa,.10),bx(sx+.005,sx+1.05,5.33,5.66,.45,1.02,sofa,.10),bx(sx-1.05,sx+1.05,5.45,5.70,.2,.96,sofa,.06)]
for a in(-1,1):l+=[bx(sx+a*1.14-.12,sx+a*1.14+.12,4.68,5.66,.14,.62,sofa,.05),('cyl',T((sx+a*1.15,5.17,.66))@R(90,'X'),sofa,dict(r=.155,h=.98,n=28,b=.03)),('torus',T((sx+a*1.15,4.675,.66))@R(90,'X'),gold,dict(r=.125,q=.009,n=28,m=8)),('uv',T((sx+a*1.15,4.672,.66))@S(1,.4,1),gold,dict(r=.03))]
l+=[('box',T((sx-.72,5.2,.78))@R(-16,'X')@R(12,'Y'),cush,dict(s=(.44,.17,.44),b=.08,seg=4)),('box',T((sx+.76,5.2,.78))@R(-18,'X')@R(-14,'Y'),cush2,dict(s=(.42,.17,.42),b=.08,seg=4)),('box',T((sx+.50,5.08,.74))@R(-22,'X')@R(10,'Y'),cream,dict(s=(.32,.14,.32),b=.065,seg=4))]
l+=[('cyl',T((sx+a,y,.07)),wood,dict(r=.026,r2=.04,h=.14)) for a in(-1.12,1.12) for y in(4.78,5.55)]
# alfombra con borde, mesa ratona redonda con caos
l+=[bx(-5.65,-2.45,1.9,4.80,0,.016,carpT,.03),bx(-5.55,-2.55,2.0,4.70,0,.020,carp,.02),bx(-5.46,-2.64,2.09,4.61,0,.022,carpR,.02),bx(-5.42,-2.68,2.13,4.57,0,.024,carp,.02)]
l+=[('cyl',T((-4.1,3.68,.385))@S(1.25,.72,1),wood,dict(r=.55,h=.05,n=48,b=.015))]+[('cyl',T((x,y,.18)),woodD,dict(r=.02,r2=.03,h=.36)) for x in(-4.55,-3.65) for y in(3.45,3.91)]
rn=random.Random(3)
for i,(x,y) in enumerate(((-4.55,3.6),(-4.42,3.75),(-3.7,3.55))):l+=[('cyl',T((x,y,.47)),mat('lata%d'%i,[(.90,.25,.2),(.05,.5,.5),(.98,.7,.2)][i],.25,coat=.6),dict(r=.033,h=.11)),('cyl',T((x,y,.528)),steel,dict(r=.029,h=.01))]
l+=[('box',T((-4.0,3.62,.425))@R(12,'Z'),card,dict(s=(.36,.36,.03),b=.004)),('box',T((-3.72,3.82,.43))@R(-25,'Z'),black,dict(s=(.17,.05,.022),b=.006,seg=3)),('loft',T((-4.25,3.85,.41)),coral,dict(n=12,rings=[(0,.05,.05),(.03,.075,.075),(.07,.095,.095),(.072,.08,.08)]))]
l+=[('ico',T((-4.25+rn.uniform(-.06,.06),3.85+rn.uniform(-.06,.06),.49)),mat('pochoclo',(.99,.90,.62),.8),dict(r=.022,n=2)) for _ in range(20)]
# tele
l+=[bx(-5.1,-3.1,.05,.45,.08,.5,teal,.016)]+[bx(-5.06+i*.49,-4.60+i*.49,.44,.462,.12,.46,teal,.012) for i in range(4)]+[bx(-4.9,-3.3,.18,.24,.6,1.5,black,.014),bx(-4.86,-3.34,.24,.245,.64,1.46,screen)]
# lampara de pie, plantas
pan=mat('pantalla',(1,.72,.42),.8,emit=3.);l+=[('cyl',T((-2.55,5.45,.02)),gold,dict(r=.16,h=.035)),('cyl',T((-2.55,5.45,.8)),gold,dict(r=.014,h=1.55)),('loft',T((-2.55,5.45,1.47)),pan,dict(n=12,rings=[(0,.22,.22),(.15,.175,.175),(.3,.13,.13)])),('torus',T((-2.55,5.45,1.47)),gold,dict(r=.22,q=.006,n=32,m=6))]
l+=planta(-5.62,5.45,0,1.35,20,terra,leaf,1)+planta(-5.0+.55,5.86,1.16,.42,11,coral,leaf2,8)+planta(-3.62,5.86,1.16,.38,11,cream,leaf,9)
# lampara colgante
l+=[('cyl',T((-4.1,3.68,2.45)),black,dict(r=.007,h=.6)),('loft',T((-4.1,3.68,2.02)),teal,dict(n=12,rings=[(0,.25,.25),(.02,.245,.245),(.10,.17,.17),(.16,.06,.06),(.2,.035,.035)])),('uv',T((-4.1,3.68,2.02)),glowB,dict(r=.07))]
# cuadros y comoda pared fondo
for x,z,w_,h_,fo_,fg in((-1.95,1.72,.44,.44,cush,[(0,0,.11,.11,coral),(0,-.14,.16,.03,teal)]),(-1.28,1.90,.52,.66,teal,[(0,.05,.14,.14,cush),(.05,-.16,.2,.05,leaf),(-.08,.18,.07,.03,cream)]),(-.62,1.66,.34,.44,coral,[(0,0,.07,.11,cream)])):l+=cuadro(T((x,5.98,z)),w_,h_,fo_,fg,wood if x<-1.5 else cream)
l+=[bx(-2.0,-.55,5.58,5.96,.10,.86,teal,.016),bx(-2.04,-.51,5.55,5.97,.85,.90,wood,.014)]+[bx(-1.95+i*.47,-1.52+i*.47,5.565,5.59,.15,.80,teal,.016) for i in range(3)]+[('uv',T((-1.58+i*.47,5.555,.48)),gold,dict(r=.018)) for i in range(3)]+libros(-1.93,-1.25,5.78,.90,.18,.28,4)+[('loft',T((-.85,5.76,.90)),cush2,dict(n=12,rings=[(0,.05,.05),(.08,.095,.095),(.17,.05,.05),(.2,.06,.06)]))]+[('hoja',T((-.85,5.76,1.08))@R(i*72,'Z')@R(18+i*5,'X')@S(.55),leaf2,dict(l=.6,w=.07)) for i in range(6)]
# BIBLIOTECA en la pared x=-6 (se ve detrás de Beto)
l+=[bx(-6,-5.64,.55,4.75,0,.80,teal,.016),bx(-6,-5.61,.50,4.80,.79,.85,wood,.014),bx(-6,-5.97,.55,4.75,.85,2.45,woodD),bx(-6,-5.66,.50,4.80,2.40,2.50,wood,.02)]
for i in range(5):l.append(bx(-6,-5.67,.55+i*1.03,.62+i*1.03,.85,2.42,wood,.008))
for j,z in enumerate((1.34,1.84)):l.append(bx(-6,-5.67,.55,4.75,z,z+.045,wood,.008))
for i in range(4):
    a,b=.64+i*1.03,1.56+i*1.03
    for j,z in enumerate((.85,1.385,1.885)):
        if (i*3+j)%5==3:l+=libros(a,a+.45,-5.80,z,.2,.40,i*9+j,'Y')+[('loft',T((-5.80,b-.2,z)),[coral,cush,cream][j],dict(n=12,rings=[(0,.05,.05),(.09,.10,.10),(.2,.045,.045),(.25,.06,.06)]))]
        else:l+=libros(a,b,-5.80,z,.2,.42,i*9+j,'Y')
    l+=[bx(-5.65,-5.615,a-.01,a+.45,.08,.74,teal,.016),bx(-5.65,-5.615,a+.47,b+.02,.08,.74,teal,.016),('uv',T((-5.605,a+.40,.44)),gold,dict(r=.018)),('uv',T((-5.605,a+.53,.44)),gold,dict(r=.018))]
# guirnaldas de luz
l+=guirnalda((-5.9,5.86,2.56),(-2.9,5.86,2.60),.12,13,0,True)+guirnalda((-2.9,5.86,2.60),(-.2,5.86,2.56),.16,11,0,True)+guirnalda((-5.6,.6,2.55),(-5.6,3.0,2.55),.16,10,0,True)+guirnalda((-5.6,3.0,2.55),(-5.6,5.6,2.55),.16,10,0,True)
# perchero y marco de la puerta
l+=[('cyl',T((-.35,4.1,.9)),wood,dict(r=.022,h=1.8)),('cyl',T((-.35,4.1,.02)),wood,dict(r=.17,h=.04)),('uv',T((-.35,4.1,1.82)),gold,dict(r=.035)),('loft',T((-.38,4.02,.75)),coral,dict(n=10,rings=[(0,.19,.13),(.5,.16,.11),(.85,.08,.06)]))]
l+=[bx(-.13,-.09,2.45,2.55,0,2.12,cream,.014),bx(-.13,-.09,3.45,3.55,0,2.12,cream,.014),bx(-.14,-.09,2.42,3.58,2.12,2.23,cream,.016)]
obj('living',l)
# ciudad por la ventana (textura propia)
import numpy as np
def city():
    H,Wd=400,560;a=np.zeros((H,Wd,4),np.float32);a[...,3]=1;g=np.linspace(0,1,H)[:,None]
    a[...,0]=.10+.55*(1-g)**2;a[...,1]=.07+.22*(1-g)**2;a[...,2]=.34+.30*(1-g)**2
    q=random.Random(8);yy,xx=np.mgrid[:H,:Wd];m=np.hypot(xx-400,yy-320)<24;a[m,:3]=(1.0,.95,.8)
    for _ in range(60):a[q.randrange(200,H),q.randrange(Wd),:3]=.7
    for layer,(mn,mxh,c) in enumerate(((120,250,.05),(60,180,.025))):
        x=0
        while x<Wd:
            bw=q.randrange(38,80);h=q.randrange(mn,mxh);a[:h,x:x+bw,:3]=(c*1.5,c*.9,c*3.4)
            for wy in range(8,h-10,15):
                for wx in range(x+6,min(x+bw-8,Wd-6),11):
                    if q.random()<.34:a[wy:wy+8,wx:wx+6,:3]=q.choice(((1,.72,.35),(1,.85,.55),(.6,.8,1)))
            x+=bw+q.randrange(0,6)
    im=bpy.data.images.new('c',Wd,H,float_buffer=True);im.pixels.foreach_set(a.ravel());im.pack();return im
cm=bpy.data.materials.new('ciudad');cm.use_nodes=True;nt=cm.node_tree;ti=nt.nodes.new('ShaderNodeTexImage');ti.image=city();em=nt.nodes.new('ShaderNodeEmission');em.inputs[1].default_value=1.6;nt.links.new(ti.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0])
me=bpy.data.meshes.new('ciu');me.from_pydata([(-6.6,7.2,.4),(-1.7,7.2,.4),(-1.7,7.2,3.5),(-6.6,7.2,3.5)],[],[(0,1,2,3)]);uv=me.uv_layers.new();[setattr(uv.data[i],'uv',u) for i,u in enumerate(((0,0),(1,0),(1,1),(0,1)))];me.materials.append(cm);o=bpy.data.objects.new('ciu',me);sc.collection.objects.link(o)
# ---------- utileria
RL=[obj('reloj',[('cyl',R(90,'X'),black,dict(r=.17,h=.04,n=32)),('cyl',T((0,-.018,0))@R(90,'X'),cream,dict(r=.152,h=.012,n=32))]+[('box',R(a*30,'Y')@T((0,-.027,.125)),black,dict(s=(.008 if a%3 else .014,.004,.02 if a%3 else .034))) for a in range(12)]),
    obj('hh',[('box',T((0,-.03,.035)),black,dict(s=(.013,.004,.085)))]),obj('mm',[('box',T((0,-.034,.05)),black,dict(s=(.009,.004,.125)))]),obj('ss',[('box',T((0,-.038,.045)),mat('rojoP',(.85,.12,.1),.5),dict(s=(.004,.003,.14))),('ico',T((0,-.038,0)),mat('rojoP',(.85,.12,.1)),dict(r=.01,n=1))])]
BOX=obj('caja',[bx(-.19,.19,-.19,.19,0,.006,card),bx(-.19,-.184,-.19,.19,0,.045,card),bx(.184,.19,-.19,.19,0,.045,card),bx(-.19,.19,.184,.19,0,.045,card),bx(-.19,.19,-.19,-.184,0,.045,card)])
LIDB=obj('tapa',[bx(-.192,.192,-.384,0,0,.006,card,.001),bx(-.192,.192,-.386,-.380,-.035,.004,card)]+[('torus',T((0,-.19,.007))@S(1,1,.15),mat('rojoP',(.85,.12,.1),.5),dict(r=.14,q=.008,n=28))]);
LT=text('NO ME\nCOMAS',.085,mat('rojoP',(.85,.12,.1),.5),M(),.001,fnt);LT.parent=LIDB;LT.matrix_local=T((0,-.20,.008))
mz=mat('mozza',(.98,.80,.38),.38,.5,45,.25,18,coat=.4);crust=mat('borde',(.78,.47,.20),.7,.5,60,.35,14);pep=mat('pepe',(.72,.13,.07),.35,.4,90,.3,20,coat=.5);alb=mat('albahaca',(.13,.45,.15),.45)
def wedge(a0,a1,R0=.165,n=5,sd=0):
    q=random.Random(sd);P=[];am=math.radians((a0+a1)/2);
    def f(v):return v
    for i in range(n):
        a=math.radians(a0+(a1-a0)*i/n);b=math.radians(a0+(a1-a0)*(i+1)/n);P.append((a,b))
    return P
def pizza_mesh(nm,slices):
    me=bpy.data.meshes.new(nm);vs=[];fs=[];mi=[];ex=[]
    for s_ in slices:
        for i in range(4):
            a=math.radians(s_*45+1.2+i*10.65);b=math.radians(s_*45+1.2+(i+1)*10.65);k=len(vs)
            for an in(a,b):
                for rr,z in((.004,.012),(.15,.014),(.155,.026),(.172,.022),(.178,.004),(.004,.002)):vs.append((rr*math.cos(an),rr*math.sin(an),z))
            for j,m in((0,0),(1,1),(2,1),(3,1),(4,1)):fs.append((k+j,k+j+6,k+j+7,k+j+1));mi.append(m)
            if i==0:fs.append(tuple(k+j for j in range(6)));mi.append(0)
            if i==3:fs.append(tuple(k+6+j for j in range(5,-1,-1)));mi.append(0)
        q=random.Random(s_)
        for rr,da in((.115,.18),(.085,.52),(.13,.60),(.05,.35)):
            an=math.radians(s_*45)+da;ex.append(('cyl',T((rr*math.cos(an),rr*math.sin(an),.016)),pep,dict(r=.0165,h=.006,n=10)))
        an=math.radians(s_*45+22);ex.append(('ico',T((.10*math.cos(an),.10*math.sin(an),.019))@R(q.random()*360,'Z')@S(.016,.008,.003),alb,dict(r=1,n=1)))
    me.from_pydata(vs,[],fs);me.materials.append(mz);me.materials.append(crust)
    for f,m in zip(me.polygons,mi):f.material_index=m
    o=bpy.data.objects.new(nm,me);sc.collection.objects.link(o);e=obj(nm+'x',ex);e.parent=o;return o,e
PZ=pizza_mesh('pizza',[1,2,3,4,5,6,7]);PZ1=pizza_mesh('pizza1',[1,2,3,4,5,6]);SL=pizza_mesh('porcion',[0])
bme=SL[0].data;SB=SL
PHONE=obj('tel',[('box',M(),black,dict(s=(.078,.012,.16),b=.008)),('box',T((0,-.0065,0)),phoneS,dict(s=(.068,.002,.145)))])
E=lambda n,c,e=1.:mat(n,c,.5,emit=e)
UI=[obj('ui',[('box',T((0,-.0076,0)),E('uibg',(.98,.95,.86),.9),dict(s=(.068,.001,.145))),('box',T((0,-.0082,.058)),E('uitq',(.05,.60,.62),1.1),dict(s=(.068,.001,.030))),('box',T((0,-.0084,-.050)),E('uibt',(.90,.16,.12),1.3),dict(s=(.056,.0016,.022),b=.0006))]+[('cyl',T((0,-.0084,.012))@R(90,'X'),E('uic',(.80,.48,.18),.9),dict(r=.0245,h=.001,n=28)),('cyl',T((0,-.009,.012))@R(90,'X'),E('uiq',(1,.78,.30),1.),dict(r=.021,h=.001,n=28))]+[('cyl',T((a,-.0096,.012+b))@R(90,'X'),E('uip',(.78,.12,.08),1.),dict(r=.0036,h=.001,n=12)) for a,b in((0,.011),(.011,.002),(-.011,.003),(.006,-.010),(-.007,-.010),(0,0))])]
for tx,sz,z,cl_ in(('3:00',.019,.058,(1,1,1)),('PEDIR PIZZA',.0088,-.050,(1,1,1))):
    o=text(tx,sz,E('uiw',(1,1,1),1.3),M(),.0002,fnt);o.parent=UI[0];o.matrix_local=T((0,-.0096,z))@R(90,'X');UI.append(o)
# ---------- reparto
beto=Beto('buzo');repa=Beto('repa');calz=Beto('calzon')
CROWD=[Beto(['bata','buzo','traje','repa','calzon','buzov'][i%6]) for i in range(15)]
ALL=[beto,repa,calz]+CROWD
PROPS=UI+RL+[BOX,LIDB,LT,PHONE,*PZ,*PZ1,*SL]
# ---------- luces
LI={}
def light(n,kind,loc,e,col,size=.5,to=None,spot=60):
    d=bpy.data.lights.new(n,kind);d.energy=e;d.color=col
    if kind=='AREA':d.size=size
    else:d.shadow_soft_size=size
    if kind=='SPOT':d.spot_size=math.radians(spot);d.spot_blend=.6
    o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.location=loc
    if to:o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
    LI[n]=(o,e);o.visible_glossy=True;o.visible_camera=False;return o
WARM=(1,.76,.52);COLD=(.38,.58,1)
for i,(x,y) in enumerate(SC):light('ap%d'%i,'POINT',(x+(.24 if x==0 else -.24),y,1.95),9,WARM,.10)
light('pcen','AREA',(1.1,3,2.7),26,(1,.82,.6),.9,(1.1,3,0));light('pcen2','AREA',(1.1,8,2.7),30,(1,.82,.6),.9,(1.1,8,0));light('asc','AREA',(1.1,12.9,2.4),55,(.80,.92,1),1.1,(1.1,12.9,0))
light('lamp','POINT',(-2.55,5.3,1.6),34,WARM,.18);light('tv','AREA',(-4.1,.5,1.1),55,(.35,.6,1),1.3,(-4.1,5,1));light('luna','AREA',(-4.2,6.9,2.6),60,(.45,.62,1),1.5,(-3.6,3,0));light('rell','AREA',(-1.6,1.4,2.4),16,(.5,.68,1),1.4,(-1.6,4,.8));light('tel','AREA',(0,0,0),2.2,(.72,.86,1),.12)
light('fill','AREA',(0,0,0),0,(1,.80,.74),1.5);light('key','AREA',(0,0,0),0,(1,.85,.68),1.1);light('rim','AREA',(0,0,0),0,(.4,.65,1),.5)
def put(n,loc,to,e=None,col=None):
    o,e0=LI[n];o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();o.data.energy=e0 if e is None else e
    o.hide_render=o.data.energy<=1e-4
    if col:o.data.color=col
NEAR=None
def lights(**k):
    if NEAR=='liv':k={**{'ap%d'%i:0 for i in range(7)},'pcen2':0,'asc':0,**k}
    elif NEAR=='door':k={**{'ap%d'%i:0 for i in(3,4,5)},'pcen2':0,'asc':0,**k}
    for n,(o,e) in LI.items():o.data.energy=e*k.get(n,k.get('all',1));o.hide_render=o.data.energy<=1e-4
# ---------- camara
cd=bpy.data.cameras.new('cam');CAM=bpy.data.objects.new('cam',cd);sc.collection.objects.link(CAM);sc.camera=CAM;cd.dof.use_dof=True;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.clip_start=.02
def cam(t,p,to,lens=32,foc=None,f=2.2,shake=1,roll=0):
    p=V(p)+V((nz(t*.9,1),nz(t*.9,2),nz(t*.9,3)))*.022*shake;to=V(to)+V((nz(t*.8,4),nz(t*.8,5),nz(t*.8,6)))*.022*shake
    CAM.matrix_world=T(p)@(to-p).to_track_quat('-Z','Y').to_matrix().to_4x4()@R(roll+nz(t*.7,7)*.8*shake,'Z');cd.lens=lens;cd.dof.focus_distance=(V(foc)-p).length if foc else (to-p).length;cd.dof.aperture_fstop=f
    if BG.inputs[1].default_value>.01:
        fp=V(foc) if foc else to;d_=min((fp-p).length,3.2);put('fill',p+V((0,0,.45)),fp,2.8*max(d_,.7)**2*FK[0])
FK=[1]
def wt(l,w_,d=0):  # instante de una palabra
    return W[l][w_]+d
def blink(t,s=0):
    k=(t+s*1.7)%2.9;return 1 if k<.07 else .6 if k<.13 else 0
EXTRA=False
def talk(t,g=1.0):return 0 if EXTRA else cl(ENV[min(int(t*FPS),len(ENV)-1)]*g)
def caja(M0,open_=0,pz=PZ,show=True):
    sh(BOX,True);sh(LIDB,True);sh(LT,True);BOX.matrix_world=M0;LIDB.matrix_world=M0@T((0,.19,.047))@R(-open_,'X')
    for o in pz:sh(o,show and open_>4)
    pz[0].matrix_world=M0@T((0,0,.008))
def sl(M0):
    for o in SL:sh(o,True)
    SL[0].matrix_world=M0
def door(a):DOOR.matrix_world=T((0,3.45,0))@R(-a,'Z')
def elev(k):DL.matrix_world=T((.35-.72*k,12.04,0));DR.matrix_world=T((1.1+.72*k,12.04,0))
def reset():
    for c in ALL:c.hide()
    for o in PROPS:sh(o,False)
    door(0);elev(0);lights();FK[0]=1;BG.inputs[1].default_value=.55
B0=(.72,3.0,0);IN=(-.80,3.0,0)
def boxhold(c,pos,yaw,t,open_=0,dz=0,pz=PZ,fwd=.43,**k):
    rt=T(pos)@R(yaw,'Z');z=1.02+dz;c.pose(pos,yaw,hL=(.20,-fwd,z-.02),hR=(-.20,-fwd,z-.02),handrot=(-70,70),**k);caja(rt@T((0,-fwd,z)),open_,pz)
# ---------- PLANOS (t absoluto, u 0..1)
def reloj(t,u):
    lights(all=1,rell=2.2);c=V((-4.55,5.93,1.75));c=V((-2.45,5.95,2.12));m=T(c)
    for o in RL:sh(o,True)
    s_=math.floor(t*4)/4*24;RL[0].matrix_world=m;RL[1].matrix_world=m@R(90,'Y');RL[2].matrix_world=m@R(1,'Y');RL[3].matrix_world=m@R(200+s_+2*math.exp(-((t*4)%1)*9)*math.sin(t*90),'Y')
    put('key',(-1.9,4.9,2.5),c,9,(1,.75,.45));cam(t,c+V((.10-.06*u,-1.05+.22*u,-.10)),c+V((0,0,-.01)),50,f=2,roll=-4+3*u)
def sofa_wide(t,u):
    tv=1+.35*nz(t*7,9);lights(all=1,tv=tv)
    for o in RL:sh(o,True)
    sofa_b(t);cam(t,mv((-3.25,2.35,1.25),(-3.55,2.85,1.12),eo(u,0,1)),(-4.05,5.2,.93),27,f=2.8,foc=(-4.1,5,1.1))
    c=V((-2.45,5.95,2.12));m=T(c);RL[0].matrix_world=m;RL[1].matrix_world=m@R(90,'Y');RL[2].matrix_world=m@R(1,'Y');RL[3].matrix_world=m@R(220,'Y')
def sofa_b(t,mouth=0,smile=.6,exc=0):
    br=.006*math.sin(t*2.4);tap=.012*max(0,math.sin(t*16));x=-4.1;y=5.02
    beto.pose((x,y,0),8,h=.60+br*.3,lean=-9,head=(-4+3*nz(t,3),15+2*nz(t*1.3,5),3*nz(t*.8,8)),hL=(.10,-.33,1.02+br),hR=(-.085-tap*.4,-.345,1.00+br+tap),fL=(.15,-.62,.085),fR=(-.20,-.56,.085),fpL=3*math.sin(t*5),lid=.42+blink(t)*.6,gaze=(0,-16),mouth=mouth,smile=smile,brow=3,browh=.012*exc,handrot=(-40,40))
    sh(PHONE,True);rt=T((x,y,0))@R(8,'Z');PHONE.matrix_world=rt@T((.012,-.40,1.09+br))@R(180,'Z')@R(22,'X');pp=rt@V((.01,-.37,1.12));o,e=LI['tel'];o.location=pp;o.rotation_euler=((rt@V((0,-.15,1.3)))-pp).to_track_quat('-Z','Y').to_euler()
def reloj_pared():
    c=V((-2.72,5.95,2.05));m=T(c)
    for o in RL:sh(o,True)
    RL[0].matrix_world=m;RL[1].matrix_world=m@R(90,'Y');RL[2].matrix_world=m@R(1,'Y');RL[3].matrix_world=m@R(200,'Y')
def sentado(t,u):   # arranque: hundido en el sofá, le rugen las tripas
    lights(all=1,tv=1.25+.5*nz(t*9,9));reloj_pared();g=sm(t,.48,.60);w_=math.sin((t-.48)*34)*math.exp(-max(0,t-.48)*3.2)*(t>.48);up=back(t,1.12,1.38)
    x,y=-4.1,5.02
    beto.pose((x,y,0),8,h=.60+.012*w_,lean=-15+7*g,twist=2*w_,head=(4*(1-g),4+20*g-24*up,-9*(1-g)+4*w_),hL=(.045,-.185-.01*w_,.80+.012*w_),hR=mv((-.50,-.20,.86),(-.20,-.36,1.02),up),fL=(.16,-.66,.085),fR=(-.20,-.60,.085),fpL=10*max(0,math.sin(t*13)),lid=.52-.50*g+.9*(1 if .20<t<.27 else 0),brow=10*g,browh=.022*g,gaze=(0,-20*g*(1-up)),mouth=.04+.22*up,smile=1.0*up,handrot=(-60,0))
    k=eo(t,-.05,.62);h=beto.H.translation;put('key',(-3.45,3.5,1.75),h,9+2*nz(t*9,9),(.62,.80,1));put('rim',(-2.7,5.5,2.1),h,9,(1,.7,.42));q=sm(t,1.10,1.42)
    cam(t,mv(mv((-3.42,2.45,1.20),(-3.68,3.15,1.22),k),(-3.76,3.62,1.30),q),mv(mv((-3.86,5.2,1.20),(-4.0,5.2,1.14),k),(-4.07,5.2,1.22),q),27,f=3,foc=(-4.1,4.9,1.3),shake=1,roll=-3*(1-k))
def movil(t,u):     # subjetivo: el pedido
    lights(all=1,tv=1+.3*nz(t*7,9),tel=.5);sofa_b(t)
    for k in('head','hair','hairc','eye','eye2','lid','lid2','lod','lod2','brow','brow2','mouth','teeth','neck'):sh(beto.P[k],False)
    for o in UI:sh(o,True)
    tp=sm(t,1.66,1.76)-sm(t,1.80,1.92);m=T((-4.10,4.50,1.22))@R(180+4,'Z')@R(40,'X');PHONE.matrix_world=m@S(1.25)
    UI[0].matrix_world=m@S(1.25);n=UI[2].matrix_basis
    rt=(T((-4.1,5.02,0))@R(8,'Z')).inverted();th=m@V((-.026+.016*tp,-.035+.020*tp,-.105+.05*tp));a=(m@V((.060,.014,-.055)));b=m@V((-.088+.022*tp,.02-.03*tp,-.095+.02*tp))
    beto.pose((-4.1,5.02,0),8,h=.60,lean=-9,hL=tuple(rt@b),hR=tuple(rt@a),fL=(.15,-.62,.085),fR=(-.20,-.56,.085),handrot=(20,-20))
    for k in('head','hair','hairc','eye','eye2','lid','lid2','lod','lod2','brow','brow2','mouth','teeth','neck'):sh(beto.P[k],False)
    c=m.translation;put('key',(-3.6,5.3,2.1),c,4,(1,.8,.6));nn=(m.to_3x3()@V((0,-1,0)));up_=m.to_3x3()@V((0,0,1))
    cam(t,c+nn*(.50-.10*u)+up_*-.03,c+V((0,0,-.005)),44,f=4,foc=c,shake=.5,roll=3-2*u)
def sofa_cu(t,u):
    lights(all=1,tv=1.1+.4*nz(t*7,9),tel=.45);FK[0]=.7;k=sm(t,wt('01',8),wt('01',8)+.3);sofa_b(t,.05+.1*k,.9*k,k*2)
    h=beto.H.translation;cam(t,h+V((.42-.14*u,-1.18+.22*u,.0)),h+V((.0,-.04,-.03)),42,f=1.8,foc=h+V((0,-.2,0)))
def timbre(t,u,final=False):
    who=repa;t0=t;press=sm(t,TL['bell'] if final else TL['bell0'],(TL['bell'] if final else TL['bell0'])+.09);far=1-eo(t,(TL['bell'] if final else TL['bell0'])-.45,(TL['bell'] if final else TL['bell0'])-.02)
    b=V((.052-.012*press,2.25,1.25));tip=b+V((.30*far,.02*far,-.10*far))
    who.pose((.62,2.42,0),-90,cap=True,hR=tuple(tip+V((.155,0,-.012))),hL=(.95,2.85,.9),fL=(.62,2.52,.08),fR=(.62,2.32,.08),world=True,point=True,fpL=0,handrot=(0,90))
    d=V((-1,0,.06)).normalized();a=aim(tip+V((.155,0,-.01)),tip,V((0,1,0)));who.P['hp'].matrix_world=a@R(90,'Z')
    who.P['fa2'].matrix_world=aim(tip+V((.155,0,-.01))+V((.25,.03,-.10)),tip+V((.155,0,-.01)),V((0,1,0)))
    for k in('ua2',):sh(who.P[k],False)
    lights(all=1);cam(t,(.60-.10*u,1.60+.08*u,1.42),(.10,2.26,1.235),46,f=2.2,foc=(.06,2.25,1.25))
def abre(t,u):
    a=wt('02',3);k=back(t,a-.05,a+.5);door(84*min(k,1.06));lights(all=1,lamp=1.2);tt=t
    boxhold(repa,B0,-90,t,cap=True,head=(0,30*(1-sm(t,wt('02',6),wt('02',7)+.15)),0),lid=.35,gaze=(0,0),salsa=True,lean=3)
    put('key',(-.5,2.1,2.3),(.6,3,1.5),4.5*sm(t,a,a+.5),(1,.8,.6))
    beto.pose((-.98,3.28,0),92,head=(-10,0,3),hR=(-.36,-.42,1.0),hL=(.27,-.05,.75),lid=.1,lean=2);cam(t,mv((-2.35,3.0,1.50),(-1.95,2.72,1.52),sm(u,.1,1)),(.35,3.0,1.38),30,f=2.4,foc=(.5,3,1.6))
def sosvos(t,u):
    door(84);lights(all=1);k=eo(t,wt('02',7)-.05,wt('02',7)+.18);j=back(t,wt('02',8),wt('02',8)+.3)
    boxhold(repa,B0,-90,t,cap=True,salsa=True,head=(0,26*(1-k)-3*j,5*nz(t,3)),lid=.3*(1-k)+.06+blink(t,2),brow=10*j,browh=.018*j,mouth=.03,gaze=(0,0));h=repa.H.translation
    put('key',(-.55,2.35,2.1),h,6,(1,.82,.62));put('rim',(1.7,4.1,2.1),h,10,(.4,.75,1));cam(t,h+V((-1.35+.42*eo(u,0,1),-.10,.02)),h+V((0,0,-.03)),40,f=1.8,foc=h+V((-.2,0,0)),roll=-2+3*u)
def reac(t,u):
    door(84);lights(all=1,lamp=1.5);j=back(t,TL['reac'],TL['reac']+.22);tr=.6*math.sin(t*46)*(1-u)
    boxhold(repa,B0,-90,t,cap=True);beto.pose(IN,90,lean=-7*j,head=(tr,-4*j,4),mouth=.55*j,lid=0,low=0,brow=13*j,browh=.026*j,hL=(.25,-.20,.9),hR=(-.25,-.20,.9));h=beto.H.translation
    put('key',(.35,2.45,2.15),h,7,(1,.78,.5));put('rim',(-2.0,3.9,2.1),h,10,(.35,.6,1));cam(t,h+V((1.06-.22*u,.16,-.02)),h+V((0,0,-.01)),36+6*u,f=1.8,foc=h+V((.2,0,0)),roll=3-4*u)
def susurro(t,u):
    door(84);lights(all=.55,lamp=.6);k=sm(t,wt('03',0),wt('03',0)+.7);m=talk(t,.8)*(t>wt('03',3)-.05);look=35*math.sin(cl((t-wt('03',0))/.9)*math.pi*2)*(t<wt('03',0)+.9)
    boxhold(repa,(B0[0]-.42*k,3.0,0),-90,t,lean=16*k,cap=True,salsa=True,mouth=m,lid=.14+blink(t,1),low=.15,brow=-9,gaze=(look,0),head=(look*.3,-2,-4*k),fL=(.10,-.22*k,.08),fR=(-.10,.12,.08));h=repa.H.translation
    beto.pose((-1.05,3.12,0),90,lean=-5,lid=.05,brow=8,browh=.015);put('key',(-.62,2.35,1.15),h,5,(1,.66,.36));put('rim',(1.6,4.0,2.2),h,9,(.35,.7,1))
    cam(t,h+V((-1.06+.2*u,-.27,.03)),h+V((0,.02,-.03)),40+5*u,f=1.7,foc=h+V((-.2,0,0)),roll=-5+2*u)
def ehh(t,u):
    door(84);lights(all=1,lamp=1.4);k=back(t,wt('04',2),wt('04',2)+.25);q=sm(t,wt('04',3),wt('04',3)+.3);m=talk(t,1.)*(t>wt('04',2)-.04)
    boxhold(repa,(B0[0]-.1,3,0),-90,t,cap=True);beto.pose(IN,90,lean=-2+6*q,twist=-8*q,head=(0,-2,13*k-20*q),mouth=m,lid=.28-.2*k+blink(t,3),brow=12*q,browh=.02*k,hL=(.25+.27*q,-.12-.26*q,.85+.42*q),hR=(-.25-.27*q,-.12-.26*q,.85+.42*q),handrot=(60,-60));h=beto.H.translation
    put('key',(.3,2.35,2.1),h,7,(1,.78,.5));put('rim',(-2.0,4.0,2.1),h,11,(.35,.6,1));cam(t,h+V((1.55-.15*u,-.30,-.10)),h+V((0,0,-.19)),34,f=2,foc=h+V((.2,0,0)))
def confiesa(t,u):
    door(84);lights(all=1);o=100*back(t,wt('05',3)-.15,wt('05',3)+.3);m=talk(t,1)*(t>wt('05',3)-.04)
    boxhold(repa,(B0[0]-.1,3,0),-90,t,open_=o,cap=True,salsa=True,mouth=m,lid=.40+blink(t,1),low=.1,brow=14,browh=.01,gaze=(-22*sm(t,wt('05',5),wt('05',5)+.2),-6),head=(-16*sm(t,wt('05',5),wt('05',5)+.25),8,7),dz=-.02)
    h=repa.H.translation;put('key',(-.55,2.3,2.2),h+V((0,0,-.3)),7,(1,.8,.58));put('rim',(1.7,4.1,2.1),h,10,(.4,.75,1));bxp=V((B0[0]-.53,3,1.05))
    cam(t,mv((-.72,2.72,1.98),(-.66,2.76,1.90),u),mv((.42,3,1.34),(.48,3,1.40),u),31,f=3.2,foc=h+V((-.2,0,-.1)))
def run(c,t,y,x=1.1,yaw=0,amp=1,m=1,sp=2.7,**k):
    ph=t*sp*math.tau;st=.36*amp
    def foot(p):
        s_=math.sin(p);return .30*0+st*-math.cos(p),.08+max(0,s_)*.26*amp,(-38*max(0,math.sin(p+.8)) if math.cos(p)>0 else 12)
    a,za,pa=foot(ph);b,zb,pb=foot(ph+math.pi)
    c.pose((x+.03*math.sin(ph),y,0),yaw,h=.79+.045*abs(math.sin(ph)),lean=10,side=4*math.sin(ph),twist=10*math.cos(ph),fL=(.10,a,za),fR=(-.10,b,zb),fpL=-pa,fpR=-pb,mouth=m,**k)
def corre(t,u,b=False):
    lights(all=1);y=mix(10.9,4.3,(t-14.5)/3.83);f=t*17
    run(calz,t,y,hL=(.46+.07*math.sin(f),-.10,1.62+.12*math.cos(f)),hR=(-.46+.07*math.sin(f+2),-.10,1.62+.12*math.cos(f+2)),lid=0,brow=14,browh=.02,m=.5+.4*talk(t),head=(6*math.sin(f*.5),-4,6*math.sin(f*.6)))
    put('key',(1.1,y-2.2,2.4),(1.1,y,1.2),10,(1,.8,.6))
    if b:cam(t,(1.45,y-1.25+.15*u,1.62),(1.06,y,1.50),30,f=2.2,foc=(1.1,y-.2,1.6),shake=2.5,roll=6)
    else:cam(t,mv((1.35,2.2,.75),(1.25,2.0,.95),u),(1.08,y,1.15),30,f=3.2,foc=(1.1,y-.2,1.4),shake=2.2)
def corre2(t,u):corre(t,u,True)
def nolecreas(t,u):
    lights(all=1);f=t*15;m=talk(t,1.15);x=1.05;y=4.2;p=wt('06',13) ;pt=sm(t,p-.25,p)
    br=.02*math.sin(t*9);run(calz,0,y,x=x,amp=0,m=m,lid=0,low=.1,brow=-16,browh=.0,head=(3*math.sin(f),-6,4*math.sin(f*.7)),hL=(.40,-.22+.05*math.sin(f),1.50+.10*math.cos(f)),hR=(-.32-.05*pt,-.42,1.45+.06*math.cos(f)));h=calz.H.translation
    put('key',(.55,3.0,2.25),h,9,(1,.78,.5));put('rim',(1.9,5.5,2.2),h,14,(.4,.7,1));cam(t,h+V((-.06,-1.02+.20*eo(u,0,.5),-.10)),h+V((0,0,-.05)),34,f=1.9,foc=h+V((0,-.2,0)),shake=2.5,roll=5*math.sin(t*5))
def gorra(t,u):
    door(84);lights(all=1);k=sm(t,wt('06',16),wt('06',16)+.15)
    boxhold(repa,(B0[0]-.1,3,0),-90,t,cap=True,salsa=True,lid=.05,gaze=(0,11),brow=12,browh=.0,mouth=.10,head=(0,6,3*math.sin(t*3)));h=repa.H.translation
    put('key',(-.45,2.5,2.3),h,8,(1,.82,.62));put('rim',(1.6,3.9,2.3),h,14,(.4,.75,1));cam(t,h+V((-1.05+.26*eo(u,0,.6),-.08,.06)),h+V((-.02,0,.06)),46,f=1.8,foc=h+V((-.22,0,.1)),roll=-4+5*u)
CP=[(x,y) for y in(12.55,13.05,13.55) for x in(.33,.72,1.11,1.50,1.88)]
def gente(t,lidv=.25,hungry=0,gz=0):
    for i,c in enumerate(CROWD):
        x,y=CP[i];row=i//5;q=random.Random(i*7+1);o=c.o;tilt=q.uniform(-7,7)
        c.pose((x+.05*(row%2)-.02,y,0),q.uniform(-7,7),h=.83+.0*row,scale=1+.06*row+q.uniform(-.03,.05),head=(3*nz(t*.6,i),2-hungry*4,tilt+2*nz(t*.5,i+9)),lid=lidv+q.uniform(-.05,.1)+blink(t,i*.37),mouth=hungry*(.10+.10*q.random()),smile=.0,cap=o=='repa' or i==13,salsa=i in(3,8),brow=-8*hungry+q.uniform(-4,4),hL=(.2,-.12,.78),hR=(-.2,-.12,.78),gaze=(0,gz))
def ascensor(t,u):
    k=eo(t,wt('07',2)-.1,wt('07',2)+1.0);elev(k);lights(all=1,pcen2=.75,asc=1.1);gente(t,.3);s_=sm(t,wt('07',5)-.1,wt('07',5)+.55)
    cam(t,mv((1.1,7.7,1.35),(1.1,9.5,1.50),eo(u,.15,1)),(1.1,12.4,mix(1.30,1.42,s_)),mix(30,31,s_),f=3.5,foc=(1.1,12.4,1.5),shake=.8)
def miran(t,u):
    elev(1);lights(all=.8,asc=1.0);gente(t,.16,1);put('key',(1.1,11.2,1.0),(1.1,12.6,1.6),5,(1,.7,.45));x=mix(.62,1.55,sm(u,0,1))
    cam(t,(x,11.25,1.60),(x+.05,12.6,1.60),33,f=2,foc=(x,12.35,1.6),shake=.7)
def agarra(t,u):
    door(84);lights(all=1);a=wt('09',7);k=sm(t,wt('09',3),wt('09',3)+.45);g=sm(t,a-.55,a-.1)
    boxhold(repa,(B0[0]-.28,3,0),-90,t,open_=100,cap=True,salsa=True,lid=0,brow=14,mouth=.2+.25*g,pz=PZ1 if g>0 else PZ)
    bp=V((B0[0]-.71,3,1.04));rest=bp+V((.09,-.05,.03));st=V((-.72,2.60,1.0));hnd=st.lerp(rest+V((-.03,-.10,.05)),k).lerp(V((-.50,2.74,1.42)),g)
    beto.pose((-.85,2.82,0),82,lean=10-8*g,hR=tuple(hnd),hL=(-.78,3.15,.95),fL=(-.8,2.95,.08),fR=(-.85,2.72,.08),world=True,brow=-12,lid=.18,smile=.5,mouth=.1+.1*g,gaze=(0,-12*(1-g)),head=(-8,12*(1-g),0))
    if k>.9:sl(T(beto.HR.translation+V((.05,.06,.0)))@R(40,'Z')@R(-12*g,'X')@S(1.15))
    put('key',(-.45,2.5,2.45),(-.1,2.95,1.1),7,(1,.8,.58));put('rim',(1.7,4.1,2.2),(0,3,1.3),10,(.4,.7,1));cam(t,mv((-1.30,3.36,1.95),(-1.18,3.34,1.86),u),(-.02,2.90,mix(1.16,1.34,g)),25,f=3.5,foc=(-.1,2.95,1.15))
def mordisco(t,u):
    door(84);lights(all=1,lamp=1.3);a=wt('09',10)+.08;k=sm(t,a-.25,a+.02);c=sm(t,a+.02,a+.10);ch=max(0,math.sin((t-a)*15))*(t>a+.2)
    op=(.15+.85*k)*(1-c)+.28*ch;p=V(IN);beto.pose(p,90,lean=4,head=(0,-6*k+9*c,0),mouth=op,lid=.15+.75*c*(t<a+.5)+(.25 if t>a+.5 else 0),smile=.3,brow=-6*(1-c),browh=.012*c,hR=(-.05,-.42+.11*k,1.36+.03*k),hL=(.07,-.42+.11*k,1.36+.03*k),handrot=(-60,60));h=beto.H.translation
    tip=h+V((.20+.05*(1-k),0,-.155));sl(T(tip)@R(-22.5*1.25-.0,'Z')@R(0,'Y')@S(1.25))
    put('key',(.35,2.3,2.1),h,8,(1,.8,.55));put('rim',(-2,3.9,2.1),h,12,(.35,.6,1));cam(t,h+V((.98-.2*u,-.20,.03)),h+V((.05,0,-.06)),38,f=2,foc=h+V((.2,-.05,0)),shake=1+2*c,roll=-3)
def apagon(t,u):
    off=wt('10',4);fl=1 if t<off-.35 else (1 if int(t*24)%3 else .15);d=t>=off
    if not d:
        door(84);lights(all=fl);beto.pose(IN,90,mouth=.05,lid=.1,brow=10,browh=.012,gaze=(0,14*sm(t,wt('10',2),wt('10',2)+.2)),head=(0,-9*sm(t,wt('10',2),wt('10',2)+.3),0),salsa=True,hL=(.2,-.2,.9),hR=(-.2,-.2,.9));h=beto.H.translation
        put('key',(.35,2.4,2.2),h,7*fl,(1,.78,.5));put('rim',(-2,3.9,2.1),h,11*fl,(.35,.6,1));cam(t,h+V((1.15-.1*u,.1,-.05)),h,38,f=2,foc=h+V((.2,0,0)))
    else:
        lights(all=0);BG.inputs[1].default_value=0;n=int(cl((t-off-.35)/.085,0,18))
        for i,c in enumerate([beto]+CROWD):
            if i>n or t<off+.35:continue
            q=random.Random(i+40);j=(i*7)%15;rw=j//3;x=0 if i==0 else (j%3-1)*.62+(.16 if rw%2 else -.14)+q.uniform(-.05,.05);z=1.55 if i==0 else (.72,1.02,2.0,2.32,2.66)[rw]+q.uniform(-.05,.05);y=0 if i==0 else .5+q.random()*.35
            for e,s_ in(('eye',1),('eye2',-1)):
                P=c.P[e];bl=blink(t,i*.31+1);sh(P,bl<.9);P.matrix_world=T((40+x+s_*(.14 if i else .17),y,z))@R(8*nz(t,i),'Z')@S(1.9 if i else 2.3)@S(1,1,max(.06,1-bl))
        put('key',(40,-1.6,1.9),(40,1,1.55),16,(.75,.88,1));cam(t,(40,-1.75+.2*u,1.55),(40,1,1.58),30,f=5,foc=(40,.0,1.55),shake=.5)
def ahora(t,u):
    lights(all=sm(t,TL['on'],TL['on']+.05)*(1 if t>TL['on']+.25 or int(t*24)%2 else .3));c=wt('11',7);z=wt('11',10);lk=sm(t,.0+c,c+.25)*(1-sm(t,c+.5,c+.7));dn=sm(t,z-.1,z+.2)
    k=sm(t,wt('11',3)-.1,wt('11',3)+.35);boxhold(repa,B0,-90,t,cap=True,salsa=True,lid=.04+blink(t,2.2),brow=12,browh=.0,gaze=(0,28*lk-24*dn),head=(28*(1-k)*math.sin(k*3+.5),-7*lk+20*dn,0),mouth=.18+.1*lk);h=repa.H.translation
    put('key',(-.0+.1,2.0,2.2),h,8,(1,.8,.58));put('rim',(1.7,4.1,2.2),h,10,(.4,.7,1));return h
def ahora_w(t,u):
    h=ahora(t,u);cam(t,mv((1.75,-.35,1.15),(1.65,.25,1.25),eo(u,0,1)),(.75,3.0,1.22),27,f=3,foc=(.75,2.9,1.5))
def ahora_c(t,u):
    h=ahora(t,u);cam(t,(.06,2.62+.05*u,1.50),h+V((0,0,-.10)),24+3*u,f=2.4,foc=h+V((-.15,-.05,0)),roll=4-5*u)
def respira(t,u):
    lights(all=1);a=TL['o']['12'];br=sm(t,a,a+.55)-sm(t,a+.7,a+1.25);boxhold(repa,B0,-90,t,cap=True,salsa=True,lid=.15+.85*br,brow=8,browh=.0,torsoz=.018*br,head=(0,-7*br+3,0),mouth=.10*br,dz=.01*br);h=repa.H.translation
    put('key',(.05,2.1,2.2),h,8,(1,.8,.58));put('rim',(1.7,4.1,2.2),h,11,(.4,.7,1));cam(t,(.07,2.50,1.62),h+V((0,0,-.04)),26,f=2.2,foc=h+V((-.15,-.05,0)))
# ---------- GANCHO: la mirilla
GOLPES=(.03,.30,.57,1.02,1.34,1.66)
def hit(t):return sum(math.exp(-(t-g)*16) for g in GOLPES if t>=g)
def puno(t):
    k=0
    for g in GOLPES:
        if t<g:k=max(k,sm(t,g-.13,g))
        else:k=max(k,1-eo(t,g,g+.14))
    return k
def mirilla1(t,u):
    lights(all=1.15);k=puno(t);j=hit(t)
    repa.pose((.92,3.0,0),-90,lean=11+5*k,cap=True,salsa=True,lid=.0,brow=9,mouth=.25+.35*k,smile=.3,head=(3*nz(t*2,1),-7-5*k,7*nz(t*1.4,2)),hL=(.30-.05*k,-.22-.42*k,1.50),hR=(-.25,-.28,1.1));h=repa.H.translation
    put('key',(.06,2.55,1.20),h,9,(1,.84,.66));put('rim',(1.8,4.0,2.2),h,10,(.35,.75,1));cam(t,(.035,3.0+.006*j*math.sin(t*90),1.62+.008*j*math.cos(t*80)),(1.2,3.0,1.60),15,f=8,foc=h+V((-.2,0,0)),shake=.2,roll=2.5*j*math.sin(t*70))
def adentro(t,u):
    j=hit(t);door(1.3*j*abs(math.sin(t*60)));lights(all=.8,lamp=1.1);b=sm(t,1.34,1.52);c=sm(t,1.62,1.82)
    beto.pose((-.50-.20*b,3.0,0),90-28*c,lean=10-20*b,head=(-52*c+2*math.sin(t*50)*j,-3,5*c),mouth=.08+.40*b,lid=0,brow=13,browh=.022,hL=(.24,-.34+.10*b,1.42),hR=(-.24,-.34+.06*b,1.42),handrot=(0,0),gaze=(0,0));h=beto.H.translation
    put('key',(-.55,2.0,2.2),h,8,(1,.78,.5));put('rim',(-1.9,4.2,2.0),h,13,(.35,.6,1));cam(t,(-.62-.10*u,1.72+.18*u,1.60),h+V((.08-.06*b,0,-.06)),33,f=2,foc=h+V((0,-.15,0)),shake=1.5,roll=-4+2*u+2*j*math.sin(t*70))
def mirilla2(t,u):
    lights(all=1.1);a=sm(t,2.18,2.50);z=back(t,2.56,2.74)
    repa.pose((1.02-.20*z,3.0,0),-90,lean=8+6*z,cap=True,salsa=True,lid=.30*(1-a),low=.12*z,brow=-7*z,mouth=.03+.30*z,smile=.2+.8*z,head=(0,30*(1-a)-7*z,9*a*(1-z)-5*z),gaze=(0,0));h=repa.H.translation
    put('key',(.06,2.55,1.20),h,9,(1,.80,.58));put('rim',(1.8,4.0,2.2),h,12,(.3,.75,1));cam(t,(.035,3.0,1.62),(1.2,3.0,mix(1.58,1.56,z)),mix(15,18.5,z),f=8,foc=h+V((-.2,0,0)),shake=.3,roll=-3*z)
SH=[(a,b,globals()[n]) for a,b,n in TL['shots']]
LIV={'sentado','movil','reloj','sofa_wide','sofa_cu'};DOO={'abre','sosvos','reac','susurro','ehh','confiesa','gorra','mirilla1','mirilla2','adentro','agarra','mordisco'}
def frame(f,cut=None):
    global NEAR;NEAR=None
    t=(f+.5)/FPS;reset()
    for a,b,fn in SH:
        if (abs(b-cut)<1e-6 if cut else a<=t<b):break
    NEAR='liv' if fn.__name__ in LIV else 'door' if fn.__name__ in DOO else None
    (fn(t,(t-a)/(b-a),True) if (fn is timbre and a>20) else fn(t,(t-a)/(b-a)))
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='frames':fr=[round(float(x)*FPS) for x in sys.argv[2].split(',')];out=sys.argv[3]
    else:
        a,b,st=map(int,sys.argv[2].split(':'));fr=list(range(a,b,st));out=sys.argv[3]
    os.makedirs(out,exist_ok=True)
    if mode=='ext':
        EXTRA=True
        for i in fr:
            c,e=TL['ext'][i];ci=math.ceil(c*FPS-.5)
            for j in range(round(e*FPS)):
                fp=f'{out}/x{i}_{j:02d}.jpg'
                if os.path.exists(fp):continue
                sc.cycles.seed=ci+j+5000;frame(ci+j,c);r.filepath=fp+'.tmp.jpg';bpy.ops.render.render(write_still=True);os.rename(fp+'.tmp.jpg',fp);print('X',i,j,flush=True)
        sys.exit()
    for f in fr:
        fp=f'{out}/{f:05d}.jpg'
        if os.path.exists(fp) and mode!='frames':continue
        sc.cycles.seed=f;frame(f);T0=time.time();r.filepath=fp+'.tmp.jpg';bpy.ops.render.render(write_still=True);os.rename(fp+'.tmp.jpg',fp);print('T',f,round(time.time()-T0,1),flush=True)
