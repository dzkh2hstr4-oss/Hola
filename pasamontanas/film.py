# EL PASAMONTAÑAS · rodaje. uso: python film.py frames "0,24,48" out_dir  |  python film.py range a b out_dir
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
# ---------- materiales propios
nieve=mat('nieve',(.97,.95,.99),.7,.5,5,.04,3);nieveP=mat('nieveP',(.93,.91,.98),.75,.6,9,.10,4);asf=mat('asfalto',(.34,.30,.42),.8,.4,40,.25,2.5);piedra=mat('piedra',(.97,.86,.70),.7,.2,20,.10,2);piedraO=mat('piedraO',(.84,.68,.54),.75,.25,20,.12,2)
vidrio=mat('vidrio',(.40,.55,.72),.08,coat=1);vidrioL=mat('vidrioL',(1,.80,.48),.3,emit=1.3);azul=mat('azulC',(.06,.20,.55),.25,coat=.9);blanco=mat('blancoC',(.97,.96,.94),.22,coat=.9);goma=mat('goma',(.07,.06,.09),.7);rojoE=mat('rojoE',(1,.10,.10),.4,emit=9);azulE=mat('azulE',(.15,.35,1),.4,emit=10);rojoO=mat('rojoO',(.5,.05,.08),.2,coat=1);azulO_=mat('azulOs',(.05,.10,.45),.2,coat=1);faro=mat('faro',(1,.95,.80),.3,emit=5)
plata=mat('plata',(.45,.74,.42),.7,.15,60,.08,6);plataC=mat('plataC',(.80,.92,.70),.7);bolsaM=mat('bolsaM',(.80,.62,.40),.95,.6,120,.15,5,sheen=.3);choco=mat('choco',(.34,.16,.09),.35,.15,30,.1,5,coat=.5);chocoC=mat('chocoC',(.20,.08,.05),.18,coat=1);frut=mat('frutilla',(.93,.12,.14),.3,.2,60,coat=.6);crem=mat('cremaT',(1,.95,.88),.45,coat=.3);llama=mat('llama',(1,.70,.25),.5,emit=14);papelA=mat('papelA',(.16,.38,.72),.7,.1,40);lagr=mat('lagrima',(.55,.80,1),.06,coat=1)
pinoM=mat('pino',(.16,.42,.32),.8,.5,40,.25,4);corteza=mat('corteza',(.44,.26,.18),.9,.5,30,.2,4)
def damero(name,c1,c2,esc):
    m,nt,b,L=nodos(name,.16,.6);N=nt.nodes.new;tc=N('ShaderNodeTexCoord');k=N('ShaderNodeTexChecker');k.inputs['Scale'].default_value=esc;k.inputs['Color1'].default_value=LC(c1);k.inputs['Color2'].default_value=LC(c2);L(tc.outputs['Object'],k.inputs['Vector']);L(k.outputs[0],b.inputs['Base Color']);MATS[name]=m;return m
piso=damero('piso',(.98,.88,.74),(.10,.46,.47),1.25)
def ladr(name,c1,c2,j,ejeX=True):
    m,nt,b,L=nodos(name,.8);N=nt.nodes.new;tc=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(math.pi/2,0,0);L(tc.outputs['Object'],mp.inputs['Vector']);k=N('ShaderNodeTexBrick');k.inputs['Scale'].default_value=1;k.inputs['Brick Width'].default_value=.42;k.inputs['Row Height'].default_value=.16;k.inputs['Mortar Size'].default_value=.012;k.inputs['Mortar Smooth'].default_value=.4
    k.inputs['Color1'].default_value=LC(c1);k.inputs['Color2'].default_value=LC(c2);k.inputs['Mortar'].default_value=LC(j);L(mp.outputs[0],k.inputs['Vector']);L(k.outputs['Color'],b.inputs['Base Color']);bp=N('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.012;bp.invert=True;L(k.outputs['Fac'],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal']);MATS[name]=m;return m
L1=ladr('ladrA',(.96,.60,.42),(.88,.47,.34),(.98,.82,.68));L2=ladr('ladrB',(.98,.80,.56),(.94,.70,.46),(1,.92,.80));L3=ladr('ladrC',(.62,.44,.62),(.54,.36,.56),(.84,.70,.80))
# cielo de atardecer
w.node_tree.nodes.remove(BG) if 0 else None
nt=w.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');sx_=nt.nodes.new('ShaderNodeSeparateXYZ');rp=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(tc.outputs['Generated'],sx_.inputs[0]);nt.links.new(sx_.outputs[2],rp.inputs[0]);nt.links.new(rp.outputs[0],BG.inputs[0])
e_=rp.color_ramp.elements;e_[0].position=0;e_[0].color=LC((1,.72,.56));e_[1].position=.62;e_[1].color=LC((.48,.42,.86));q_=e_.new(.22);q_.color=LC((.98,.66,.72))
# ---------- CALLE (fachadas en y=0 mirando a -y)
def toldo(x0,x1,z,c1,c2=None,sal=.7):
    P=[];n=max(4,round((x1-x0)/.28))
    for i in range(n):
        a=x0+(x1-x0)*i/n;b=x0+(x1-x0)*(i+1)/n;P.append(('box',T(((a+b)/2,-sal/2,z))@R(28,'X'),c1 if i%2 else cream,dict(s=(b-a,sal*1.1,.03),b=.004)));P.append(('cyl',T(((a+b)/2,-sal*.985,z-sal*.28))@R(90,'X'),c1 if i%2 else cream,dict(r=(b-a)/2,h=.02)))
    return P+[('box',T(((x0+x1)/2,-sal/2,z+.035))@R(28,'X'),nieve,dict(s=(x1-x0-.05,sal*.95,.06),b=.028))]
def ventana(x,z,w_=.9,h_=1.25,luz=False,post=teal):
    P=[bx(x-w_/2-.08,x+w_/2+.08,-.07,.02,z-h_/2-.08,z+h_/2+.08,cream,.016),bx(x-w_/2,x+w_/2,-.085,-.05,z-h_/2,z+h_/2,vidrioL if luz else vidrio),bx(x-.02,x+.02,-.10,-.06,z-h_/2,z+h_/2,cream),bx(x-w_/2,x+w_/2,-.10,-.06,z-.02,z+.02,cream),bx(x-w_/2-.12,x+w_/2+.12,-.20,.0,z-h_/2-.14,z-h_/2-.06,cream,.014),bx(x-w_/2-.10,x+w_/2+.10,-.19,-.02,z-h_/2-.07,z-h_/2-.01,nieve,.03)]
    for q in(-1,1):P+=[bx(x+q*(w_/2+.24)-.13,x+q*(w_/2+.24)+.13,-.06,0,z-h_/2,z+h_/2,post,.012)]+[bx(x+q*(w_/2+.24)-.10,x+q*(w_/2+.24)+.10,-.07,-.05,z-h_/2+.06+i*h_/9,z-h_/2+.06+(i+.55)*h_/9,post,.006) for i in range(9)]
    return P
def casa(x0,x1,h,lad,seed,tol,post):
    q=random.Random(seed);P=[bx(x0,x1,0,3,0,h,lad),bx(x0-.06,x1+.06,-.14,.1,h-.28,h,cream,.03),bx(x0-.08,x1+.08,-.18,3,h,h+.12,nieve,.05),bx(x0,x1,-.06,0,0,.5,piedraO,.01)];n=max(2,round((x1-x0)/1.9));W_=(x1-x0)/n
    for zi,z in enumerate([3.9+1.9*i for i in range(int((h-3.6)//1.9))]):
        for i in range(n):P+=ventana(x0+W_*(i+.5),z,luz=q.random()<.45,post=post)
    xm=(x0+x1)/2;P+=[bx(x0+.35,xm-.1,-.06,.02,.55,2.35,cream,.02),bx(x0+.45,xm-.2,-.08,-.03,.65,2.25,vidrioL),bx(xm+.3,x1-.35,-.06,.02,0,2.35,cream,.02),bx(xm+.4,x1-.45,-.09,-.03,.05,2.25,post,.012),bx(xm+.5,x1-.55,-.10,-.05,1.1,2.1,vidrioL)]+toldo(x0+.25,x1-.25,2.72,tol)
    for i in range(7):P.append(('uv',T((x0+.6+i*(xm-x0-.8)/6.5,-.12,.78+.08*(i%2))),[coral,cush,teal][i%3],dict(r=.09)))
    return P
def pinito(x,y,s=1):return [('cyl',T((x,y,.2*s)),corteza,dict(r=.07*s,h=.4*s))]+[p_ for i in range(4) for p_ in(('cyl',T((x,y,(.62+i*.42)*s))@R(i*40,'Z'),pinoM,dict(r=(.62-.13*i)*s,r2=.06*s,h=.62*s,n=22)),('cyl',T((x,y,(.74+i*.42)*s)),nieve,dict(r=(.42-.10*i)*s,r2=.03*s,h=.42*s,n=22)))]
def farola(x,y):return [('cyl',T((x,y,.12)),teal,dict(r=.13,r2=.08,h=.24)),('cyl',T((x,y,1.6)),teal,dict(r=.04,h=3.0)),('loft',T((x,y,3.08)),glowB,dict(n=12,rings=[(0,.08,.08),(.18,.15,.15),(.32,.15,.15)])),('cyl',T((x,y,3.47)),teal,dict(r=.20,r2=.03,h=.16)),('uv',T((x,y,3.53))@S(1,1,.45),nieve,dict(r=.19))]
g=[bx(-22,22,-4,0,-.15,0,nieveP),bx(-22,22,-4.18,-4,-.15,.03,piedraO,.02),bx(-22,22,-12,-4.18,-.3,-.08,asf),bx(-22,22,-16,-12,-.15,0,nieveP),bx(-22,22,-12.0,-11.82,-.15,.03,piedraO,.02)]
g+=[bx(x,x+1.1,-8.1,-7.95,-.1,-.072,cream) for x in range(-20,20,2)]
rq=random.Random(4);g+=[('uv',T((rq.uniform(-20,20),rq.choice((-4.1,-3.95,-.1,-12.0))+rq.uniform(-.15,.15),-.06))@S(rq.uniform(.4,1.1),rq.uniform(.2,.35),rq.uniform(.12,.26)),nieve,dict(r=1)) for _ in range(44)]
g+=[('uv',T((rq.uniform(-20,20),rq.uniform(-11.5,-4.6),-.10))@S(rq.uniform(.5,1.6),rq.uniform(.3,.7),.045),nieveP,dict(r=1)) for _ in range(26)]
# banco
def fach_banco():
    P=[bx(-5,-1.05,0,.3,0,6.2,L2),bx(1.05,5,0,.3,0,6.2,L2),bx(-1.05,1.05,0,.3,2.9,6.2,L2),bx(-5.1,5.1,-.10,.02,0,.7,piedraO,.02),bx(-5.2,5.2,-.30,.2,4.3,4.75,piedra,.03),bx(-5.3,5.3,-.40,.2,6.1,6.4,piedra,.04),bx(-5.35,5.35,-.45,.6,6.4,6.55,nieve,.06),bx(-5.2,5.2,-.34,.1,4.75,4.84,nieve,.04)]
    for x in(-4.6,-1.55,1.55,4.6):P+=[('cyl',T((x,-.28,2.45)),piedra,dict(r=.22,r2=.19,h=3.7,n=28)),bx(x-.30,x+.30,-.58,.0,0,.55,piedra,.03),bx(x-.28,x+.28,-.54,.0,4.1,4.32,piedra,.03),('torus',T((x,-.28,.62)),piedra,dict(r=.215,q=.05,n=28))]
    for x in(-3.05,3.05):P+=ventana(x,2.25,1.5,2.1,True,wood)
    for x in(-3.6,-1.8,0,1.8,3.6):P+=ventana(x,5.45,.7,.8,x in(-1.8,3.6),wood)
    P+=[bx(-1.15,1.15,-1.0,0,-.05,.10,piedra,.02),bx(-1.05,1.05,-.6,0,.1,.2,piedra,.02),bx(-1.12,-.95,-.12,.1,.2,2.95,wood,.02),bx(.95,1.12,-.12,.1,.2,2.95,wood,.02),bx(-1.14,1.14,-.137,.11,2.79,2.99,wood,.02),bx(-.95,.95,-.03,.02,2.42,2.8,vidrioL),bx(-.5,.5,-1.0,-.35,.1,.215,carpR,.01)]
    return P
g+=fach_banco()
g+=casa(-12,-5.2,7.6,L1,1,coral,teal)+casa(5.2,11.6,8.2,L3,2,cush,coral)+casa(-20,-12.2,6.5,L2,3,teal,wood)+casa(11.8,20,6.6,L1,5,teal,cream)
for x,y,s in((-6.3,-2.9,1.1),(6.6,-2.8,1.2),(-13,-3,1.2),(13.5,-3,1.1)):g+=pinito(x,y,s)
g+=[('cyl',T((x,-.62,.28)),teal,dict(r=.24,r2=.30,h=.52)) for x in(-2.25,2.25)]+[a for x in(-2.25,2.25) for a in[(k,T((x,-.62,.42))@m,mt,p) for k,m,mt,p in pinito(0,0,.62)]]
for x in(-3.6,3.9,-10.5,10.5):g+=farola(x,-3.5)
g+=[bx(4.0,4.5,-3.2,-2.75,0,1.05,coral,.05),bx(3.97,4.53,-3.22,-2.73,1.05,1.14,nieve,.04),bx(4.08,4.42,-3.225,-3.19,.72,.78,black)]
g+=guirnalda((-4.9,-.5,4.2),(-.1,-.62,4.2),.30,18,0,True)+guirnalda((.1,-.62,4.2),(4.9,-.5,4.2),.30,18,0,True)+guirnalda((-3.6,-3.5,3.3),(-.2,-.7,4.1),.3,14)+guirnalda((.2,-.7,4.1),(3.9,-3.5,3.3),.3,14)
CALLE=[obj('calle',g)]
CALLE.append(text('BANCO',.62,teal,T((0,-.36,4.50))@R(90,'X'),.03,fnt))
op=casa(-20,-12.5,7,L1,11,teal,cream)+casa(-12.3,-5.5,8.4,L3,12,cush,teal)+casa(-5.3,1.5,6.6,L2,13,coral,teal)+casa(1.7,8.3,8.2,L1,14,teal,wood)+casa(8.5,16,7,L3,15,coral,cream)
for x in(-7.5,-1,5,11):op+=pinito(x,-2.6,1.15)
OP=obj('enfrente',op);OP.matrix_world=T((0,-16,0))@R(180,'Z');CALLE.append(OP)
HO=[obj('hojaB',[bx(0,.95,-.03,.03,.2,2.42,wood,.012),bx(.14,.81,-.05,.05,1.0,2.25,vidrioL,.01),bx(.14,.81,-.045,.045,.35,.85,woodD,.014),('cyl',T((.86,-.07,1.15)),gold,dict(r=.018,h=.5))]) for _ in(0,1)]
def puertaB(a):HO[0].matrix_world=T((-.95,0,0))@R(a,'Z');HO[1].matrix_world=T((.95,0,0))@R(180-a,'Z')
cq=random.Random(9);COPOS=[obj('copos',[('ico',T((cq.uniform(-7,7),cq.uniform(-11,-.3),cq.uniform(0,6))),mat('copo',(1,1,1),.8,emit=.5),dict(r=cq.uniform(.007,.015),n=0)) for _ in range(330)])];COPOS.append(COPOS[0].copy());sc.collection.objects.link(COPOS[1])
# patrullero
def coche():
    P=[bx(-2.1,2.1,-.86,.86,.28,.78,blanco,.12),bx(-.75,.95,-.865,.865,.30,.77,azul,.05),bx(-1.25,1.15,-.74,.74,.74,1.32,blanco,.17),bx(-1.05,.95,-.752,.752,.84,1.22,vidrio,.06),bx(-1.27,1.17,-.60,.60,.84,1.2,vidrio,.06),bx(-.06,.02,-.757,.757,.78,1.3,blanco,.01),bx(-.12,.08,-.56,.56,1.31,1.37,black,.02),bx(-2.14,-1.95,-.80,.80,.26,.42,goma,.04),bx(1.95,2.14,-.80,.80,.26,.42,goma,.04)]
    for x in(-1.3,1.3):
        for y in(-.80,.80):P+=[('cyl',T((x,y,.33))@R(90,'X'),goma,dict(r=.34,h=.24,n=28,b=.05)),('cyl',T((x,y*1.13,.33))@R(90,'X'),steel,dict(r=.17,h=.08,n=24,b=.015))]
    for y in(-.58,.58):P+=[('uv',T((-2.09,y,.60))@S(.4,1,1),faro,dict(r=.11)),('uv',T((2.09,y,.60))@S(.4,1,.7),rojoO,dict(r=.11))]
    return P+[bx(-.11,.07,-.54,-.04,1.37,1.49,rojoO,.03),bx(-.11,.07,.04,.54,1.37,1.49,azulO_,.03),bx(-1.95,-1.3,-.6,.6,.77,.82,nieve,.03)]
c0=obj('coche',coche());CO=[c0]
CPOS=[((-3.4,-6.1),172),((.2,-6.5),184),((3.9,-6.0),168),((-7.4,-6.9),180),((7.6,-6.8),186),((-1.8,-9.6),176),((2.6,-9.9),181),((-5.8,-10.2),183)]
for _ in CPOS[1:]:o=c0.copy();sc.collection.objects.link(o);CO.append(o)
SR_=[];SB=[];TP=[]
for (x,y),a in CPOS:
    M0=T((x,y,-.08))@R(a,'Z')
    CO[len(SR_)].matrix_world=M0
    for lst,y0,m in((SR_,-.29,rojoE),(SB,.29,azulE)):o=obj('sir',[bx(-.13,.09,y0-.26,y0+.26,1.365,1.50,m,.03)]);o.matrix_world=M0;lst.append(o)
    for q in(1,-1):o=text('POLICÍA',.27,blanco,M0@T((.10,-q*.878,.50))@R(0 if q>0 else 180,'Z')@R(90,'X'),.004,fnt);TP.append(o)
# ---------- BANCO por dentro: x -5..5, y 40..49
b=[bx(-5,5,40,49,-.1,0,piso),bx(-5,5,40,49,4.2,4.3,ceil),bx(-5,5,49,49.1,0,4.2,wall),bx(5,5.1,40,49,0,4.2,wall),bx(-5,-.95,39.9,40,0,4.2,wall),bx(.95,5,39.9,40,0,4.2,wall),bx(-.95,.95,39.9,40,2.8,4.2,wall)]
for y0,y1,z0,z1 in((40,40.8,0,4.2),(42.4,43.6,0,4.2),(45.2,46.4,0,4.2),(48,49,0,4.2),(40.8,48,0,1.0),(40.8,48,3.4,4.2)):b.append(bx(-5.1,-5,y0,y1,z0,z1,wall))
for ya,yb in((40.8,42.4),(43.6,45.2),(46.4,48)):b+=[bx(-5.06,-4.94,ya-.08,ya+.02,.95,3.45,cream,.016),bx(-5.06,-4.94,yb-.02,yb+.08,.95,3.45,cream,.016),bx(-5.06,-4.88,ya-.1,yb+.1,.92,1.0,cream,.016),bx(-5.06,-4.94,ya-.1,yb+.1,3.38,3.48,cream,.016),bx(-5.04,-4.98,(ya+yb)/2-.02,(ya+yb)/2+.02,1,3.4,cream),bx(-5.04,-4.98,ya,yb,2.2,2.24,cream)]
for y in[40.06+.16*i for i in range(56)]:b+=[bx(4.972,5,y,y+.15,.12,1.0,wain,.01),bx(-5,-4.972,y,y+.15,.12,.9,wain,.01)]
for x in[-4.98+.16*i for i in range(62)]:b.append(bx(x,x+.15,48.972,49,.12,1.0,wain,.01))
b+=[bx(4.95,5,40,49,1.0,1.07,cream,.016),bx(-5,5,48.95,49,1.0,1.07,cream,.016),bx(-5,5,48.9,49,4.0,4.2,cream,.03),bx(4.9,5,40,49,4.0,4.2,cream,.03),bx(-5,-4.9,40,49,4.0,4.2,cream,.03),bx(-5,5,40,40.1,4.0,4.2,cream,.03)]
for y in(41.5,43.9,46.3):b.append(bx(-5,5,y-.12,y+.12,3.98,4.2,viga,.03))
for x,y in((-3.6,46.1),(-.9,46.1),(1.7,46.1),(-3.6,42.2),(3.8,42.2)):b+=[('cyl',T((x,y,2.1)),cream,dict(r=.17,h=4.2,n=28)),('torus',T((x,y,.22)),gold,dict(r=.18,q=.04,n=28)),bx(x-.25,x+.25,y-.25,y+.25,0,.2,piedra,.02),bx(x-.25,x+.25,y-.25,y+.25,3.8,4.0,gold,.02)]
# puertas por dentro
b+=[bx(-1.12,-.95,39.95,40.12,0,2.95,wood,.02),bx(.95,1.12,39.95,40.12,0,2.95,wood,.02),bx(-1.14,1.14,39.94,40.137,2.655,2.97,wood,.02)]
for q in(-1,1):
    xa,xb=(-.95,-.01) if q<0 else(.01,.95);b+=[bx(xa,xa+.14,39.98,40.05,0,2.66,wood,.01),bx(xb-.14,xb,39.98,40.05,0,2.66,wood,.01),bx(xa+.01,xb-.01,39.985,40.042,2.45,2.655,wood,.01),bx(xa+.01,xb-.01,39.985,40.042,.005,.75,wood,.01),bx(xa+.01,xb-.01,39.985,40.042,1.55,1.62,wood,.01),bx(xa+.1,xb-.1,40.0,40.01,.7,2.5,mat('cristalN',(.62,.60,.95),.25,emit=.5)),('cyl',T((q*.09,40.11,1.15)),gold,dict(r=.018,h=.5))]
for x,f_,fg in((-2.2,teal,cush),(2.2,coral,cream),(-3.5,cush,teal)):b+=cuadro(T((x,40.03,2.0))@R(180,'Z'),.8,1.0,f_,[(0,.1,.2,.2,fg),(.02,-.25,.28,.07,leaf)],wood)
# mostrador
b+=[bx(-4.6,1.3,46.3,46.85,.10,1.08,wood,.016),bx(-4.7,1.4,46.2,46.95,1.08,1.15,piedra,.02),bx(-4.6,1.3,46.34,46.85,0,.1,black)]
for i in range(6):b+=[bx(-4.45+i*.97,-3.65+i*.97,46.27,46.31,.22,.98,teal,.016),bx(-4.35+i*.97,-3.75+i*.97,46.255,46.29,.32,.88,teal,.016)]
for x in(-3.1,-1.9,.35):
    b+=[bx(x-.62,x+.62,46.55,46.60,2.35,2.50,wood,.014),bx(x-.62,x-.56,46.54,46.6,1.15,2.4,gold,.01),bx(x+.56,x+.62,46.54,46.6,1.15,2.4,gold,.01)]+[('cyl',T((x-.48+i*.16,46.57,1.75)),gold,dict(r=.011,h=1.2)) for i in range(7) if i not in(2,3,4)]
# boveda
VC=(3.25,48.9,1.45);b+=[('cyl',T((3.25,48.95,1.45))@R(90,'X'),steel,dict(r=1.28,h=.16,n=48,b=.03)),('torus',T((3.25,48.86,1.45))@R(90,'X'),gold,dict(r=1.17,q=.045,n=48)),('cyl',T((3.25,48.82,1.45))@R(90,'X'),steel,dict(r=1.02,h=.16,n=48,b=.03)),('torus',T((3.25,48.68,1.45))@R(90,'X'),gold,dict(r=.34,q=.03,n=32)),('cyl',T((3.25,48.70,1.45))@R(90,'X'),gold,dict(r=.09,h=.12,b=.01))]
for i in range(12):a=math.tau*i/12;b.append(('uv',T((3.25+.88*math.cos(a),48.73,1.45+.88*math.sin(a)))@S(1,.5,1),gold,dict(r=.055)))
for i in range(5):b.append(('cyl',T((3.25,48.68,1.45))@R(i*72,'Y')@T((0,0,.22)),gold,dict(r=.018,h=.42)))
# reloj, cuadros, postes con cordon, plantas, escritorio, bolsas
b+=[('cyl',T((-.1,48.94,3.2))@R(90,'X'),wood,dict(r=.42,h=.08,n=40,b=.02)),('cyl',T((-.1,48.89,3.2))@R(90,'X'),cream,dict(r=.35,h=.04,n=40)),('box',T((-.1,48.86,3.28)),black,dict(s=(.03,.01,.2))),('box',T((-.02,48.86,3.2)),black,dict(s=(.2,.01,.025)))]
for x,f_,fg in((-3.4,coral,cush),(-1.9,cush,teal)):b+=cuadro(T((x,48.97,2.4)),.75,.9,f_,[(0,.08,.2,.2,fg),(.05,-.22,.25,.07,leaf)],wood)
b+=cuadro(T((4.97,44.5,2.2))@R(-90,'Z'),1.1,.9,teal,[(0,.05,.3,.22,cush),(-.1,-.2,.35,.08,leaf)],wood)+cuadro(T((4.97,46.6,2.2))@R(-90,'Z'),.6,.8,coral,[(0,0,.16,.2,cream)],cream)
PS=[(-2.5,42.6),(-2.5,44.4),(2.6,44.4),(2.6,42.6)]
for x,y in PS:b+=[('cyl',T((x,y,.02)),gold,dict(r=.15,h=.04,b=.01)),('cyl',T((x,y,.5)),gold,dict(r=.024,h=.95)),('uv',T((x,y,1.0)),gold,dict(r=.05))]
for (xa,ya),(xb,yb) in((PS[0],PS[1]),(PS[2],PS[3])):
    f=lambda u:V((mix(xa,xb,u),mix(ya,yb,u),.9-.22*4*u*(1-u)))
    for i in range(12):p_,q_=f(i/12),f((i+1)/12);b.append(('cyl',aim((p_+q_)/2,q_,V((0,0,1))),coral,dict(r=.024,h=(q_-p_).length*1.1)))
b+=planta(-4.5,40.6,0,1.5,20,teal,leaf,1)+planta(4.45,40.7,0,1.5,20,coral,leaf2,2)+planta(4.45,47.9,0,1.3,18,terra,leaf,3)+planta(-4.45,45.8,0,1.2,18,cush,leaf2,4)+planta(1.15,46.55,1.15,.5,12,coral,leaf,5)
b+=[bx(-2.5,2.2,41.0,44.95,0,.012,carpT,.03) for _ in(0,)]+[bx(-2.4,2.1,41.1,44.85,0,.016,carp,.02),bx(-2.3,2.0,41.2,44.75,0,.018,carpR,.02),bx(-2.26,1.96,41.24,44.71,0,.020,carp,.02)]
for x,y in((0,42.7),(0,45.2)):b+=[('cyl',T((x,y,3.8)),gold,dict(r=.02,h=.8)),('torus',T((x,y,3.35)),gold,dict(r=.55,q=.025,n=40))]+[p_ for i in range(8) for p_ in(('cyl',T((x+.55*math.cos(i*.785),y+.55*math.sin(i*.785),3.42)),cream,dict(r=.025,h=.12)),('uv',T((x+.55*math.cos(i*.785),y+.55*math.sin(i*.785),3.53))@S(1,1,1.3),glowB,dict(r=.04)))]
BAN=[obj('banco',b)]
BAN.append(text('CAJA',.16,gold,T((-1.9,46.54,2.425))@R(90,'X'),.006,fnt));BAN.append(text('CAJA',.16,gold,T((.35,46.54,2.425))@R(90,'X'),.006,fnt))
FIE=obj('fiesta',guirnalda((-4.9,41.5,3.9),(0,44,3.3),.3,16)+guirnalda((0,44,3.3),(4.9,41.5,3.9),.3,16,1)+guirnalda((-4.9,47.6,3.8),(0,44,3.3),.3,16)+guirnalda((0,44,3.3),(4.9,47.6,3.8),.3,16)+[('uv',T((x,y,z))@S(1,1,1.18),m,dict(r=.19,u=28,v=18)) for x,y,z,m in((-2.9,45.4,2.3,coral),(-3.2,45.5,2.7,cush),(-2.65,45.6,2.75,teal),(2.9,45.2,2.35,cush),(3.2,45.4,2.75,coral),(2.65,45.5,2.8,cream))]+[('cyl',T((x,y,z-.75)),cream,dict(r=.003,h=1.1)) for x,y,z in((-2.9,45.4,2.3),(-3.2,45.5,2.7),(-2.65,45.6,2.75),(2.9,45.2,2.35),(3.2,45.4,2.75),(2.65,45.5,2.8))])
def bolsa(M0,s=1,abierta=False):
    R_=[(0,.20,.17),(.04,.27,.23),(.18,.31,.27),(.34,.25,.22),(.42,.11,.10),(.46,.09,.085),(.54,.16,.15)] if not abierta else [(0,.30,.28),(.05,.38,.36),(.25,.42,.40),(.50,.40,.38),(.56,.42,.40),(.54,.37,.35),(.16,.33,.31)]
    P=[('loft',M0@S(s),bolsaM,dict(n=12,rings=R_)),('torus',M0@S(s)@T((0,0,.44 if not abierta else .55)),wood if not abierta else bolsaM,dict(r=.095 if not abierta else .41,q=.018 if not abierta else .035,n=24))];return P
BO=[obj('bolsa',bolsa(M())) for _ in range(5)];TB=[]
for o in BO:
    q=text('$',.24,mat('verdeB',(.12,.45,.28),.7),M(),.004,fnt);q.parent=o;q.matrix_local=T((0,-.285,.20))@R(84,'X');TB.append(q)
BA=obj('bolsaA',bolsa(M(),1.1,True));TA=text('$',.34,mat('verdeB',(.12,.45,.28)),M(),.004,fnt);TA.parent=BA;TA.matrix_local=T((0,-.465,.28))@R(90,'X')
# utileria
MON=obj('moneda',[('cyl',R(90,'X'),gold,dict(r=.05,h=.010,n=40,b=.002)),('torus',T((0,-.005,0))@R(90,'X'),gold,dict(r=.044,q=.0035,n=40))]);MT=text('1',.058,mat('oroO',(.75,.45,.12),.35,metal=1),M(),.002,fnt);MT.parent=MON;MT.matrix_local=T((0,-.0062,0))@R(90,'X')
PLA=obj('plano',[bx(-.30,.30,-.004,0,-.22,.22,papelA),bx(-.27,.27,-.006,-.003,-.19,.19,mat('papelA2',(.20,.45,.80),.7))]+[bx(a,b_,-.008,-.005,c,d,cream) for a,b_,c,d in((-.22,.22,.06,.068),(-.22,.22,-.15,-.142),(-.22,-.212,-.15,.06),(.212,.22,-.15,.06),(-.05,-.042,-.15,-.02),(.08,.088,-.06,.06),(-.22,-.05,-.03,-.022))]+[('box',T((.15,-.008,-.01))@R(q_,'Y'),coral,dict(s=(.09,.004,.016))) for q_ in(45,-45)]);PT=text('BANCO',.085,cream,M(),.001,fnt);PT.parent=PLA;PT.matrix_local=T((0,-.0075,.125))@R(90,'X')
MESA=obj('mesa',[('cyl',T((0,0,.80))@S(1.25,.9,1),wood,dict(r=.62,h=.06,n=48,b=.015)),('cyl',T((0,0,.4)),woodD,dict(r=.07,h=.78)),('cyl',T((0,0,.03)),woodD,dict(r=.32,h=.05,b=.01))])
MEG=obj('megafono',[('cyl',T((0,-.20,0))@R(90,'X'),coral,dict(r=.06,r2=.155,h=.30,n=32)),('torus',T((0,-.35,0))@R(90,'X'),cream,dict(r=.155,q=.014,n=32)),('cyl',T((0,-.345,0))@R(90,'X'),black,dict(r=.145,h=.01,n=32)),('cyl',T((0,0,0))@R(90,'X'),cream,dict(r=.062,h=.13,n=24,b=.01)),('cyl',T((0,-.03,-.09)),black,dict(r=.022,h=.14))])
def torta():
    P=[('cyl',T((0,0,.01)),gold,dict(r=.30,h=.02,n=40,b=.005)),('cyl',T((0,0,.10)),choco,dict(r=.235,h=.16,n=40,b=.02)),('torus',T((0,0,.10)),crem,dict(r=.236,q=.014,n=40)),('cyl',T((0,0,.185)),chocoC,dict(r=.238,h=.03,n=40,b=.013)),('cyl',T((0,0,.25)),choco,dict(r=.16,h=.12,n=40,b=.018)),('cyl',T((0,0,.312)),chocoC,dict(r=.163,h=.026,n=40,b=.012))]
    for i in range(14):a=math.tau*i/14;L_=.03+.035*((i*5)%3);P+=[('uv',T((.236*math.cos(a),.236*math.sin(a),.18-L_/2))@S(.018,.018,.012+L_/2),chocoC,dict(r=1)),('uv',T((.198*math.cos(a+.2),.198*math.sin(a+.2),.212)),crem,dict(r=.022))]
    for i in range(7):a=math.tau*i/7;P+=[('uv',T((.12*math.cos(a),.12*math.sin(a),.345))@S(1,1,1.2),frut,dict(r=.024))]
    return P+[('cyl',T((.065*math.cos(i*1.257),.065*math.sin(i*1.257),.375)),[coral,teal,cush,cream,coral][i],dict(r=.0085,h=.10)) for i in range(5)]
TOR=obj('torta',torta());LLA=[]
for i in range(5):o=obj('llama',[('uv',S(.010,.010,.019),llama,dict(r=1))]);o.parent=TOR;o.matrix_local=T((.065*math.cos(i*1.257),.065*math.sin(i*1.257),.445));LLA.append(o)
POR=obj('porcion',[('cyl',T((0,0,.03)),choco,dict(r=.07,h=.06,b=.01)),('cyl',T((0,0,.065)),chocoC,dict(r=.071,h=.016,b=.006)),('uv',T((0,0,.088)),frut,dict(r=.02))])
CRE=obj('cremaCara',[('uv',T((x,y,z))@S(1.3,.45,1),m,dict(r=r_)) for x,y,z,r_,m in((.07,-.19,-.13,.022,crem),(-.07,-.19,-.145,.018,chocoC),(.03,-.2,-.175,.016,chocoC),(-.10,-.165,-.09,.014,crem))])
BIL=[obj('billete',[bx(-.075,.075,-.035,.035,-.0015,.0015,plata),bx(-.065,.065,-.027,.027,-.002,.002,plataC),('cyl',M(),plata,dict(r=.018,h=.005))])]
for _ in range(27):o=BIL[0].copy();sc.collection.objects.link(o);BIL.append(o)
FAJ=[obj('fajo',[bx(-.075,.075,-.035,.035,0,.05,plata,.004),bx(-.02,.02,-.037,.037,-.001,.052,cream,.003)])]
for _ in range(7):o=FAJ[0].copy();sc.collection.objects.link(o);FAJ.append(o)
LAG=[obj('lag',[('uv',S(1,1,1.35),lagr,dict(r=.019))]) for _ in range(8)]
VAH=[obj('vaho',[('uv',M(),mat('vaho',(1,1,1),1,emit=.35),dict(r=1))]) for _ in range(5)]
_m=mat('vaho',(1,1,1),1,emit=.35);_n=_m.node_tree;_o=[x for x in _n.nodes if x.type=='OUTPUT_MATERIAL'][0];_s=_o.inputs[0].links[0].from_socket;_x=_n.nodes.new('ShaderNodeMixShader');_lw=_n.nodes.new('ShaderNodeLayerWeight');_lw.inputs[0].default_value=.5;_mp=_n.nodes.new('ShaderNodeMapRange');_mp.inputs[3].default_value=.24;_mp.inputs[4].default_value=0.;_mp.inputs[2].default_value=.8
_n.links.new(_lw.outputs['Facing'],_mp.inputs[0]);_n.links.new(_mp.outputs[0],_x.inputs[0]);_n.links.new(_n.nodes.new('ShaderNodeBsdfTransparent').outputs[0],_x.inputs[1]);_n.links.new(_s,_x.inputs[2]);_n.links.new(_x.outputs[0],_o.inputs[0]);sc.cycles.transparent_max_bounces=12
# ---------- CAMIONETA por dentro (centro x=60)
f_=[bx(59,61,0,3.2,-.05,0,woodX),bx(58.95,59,0,3.2,0,1.9,teal),bx(61,61.05,0,3.2,0,1.9,teal),bx(58.95,61.05,0,3.2,1.9,1.95,cream),bx(58.95,59.25,3.2,3.26,0,1.9,teal),bx(60.75,61.05,3.2,3.26,0,1.9,teal),bx(59.2,60.8,3.2,3.26,0,.85,teal),bx(59.2,60.8,3.2,3.26,1.65,1.9,teal),bx(59.96,60.04,3.19,3.26,0,1.9,cream,.01),bx(59.2,60.8,3.18,3.25,.80,.86,cream,.01),bx(59.2,60.8,3.18,3.25,1.63,1.69,cream,.01)]
for x0,x1 in((59,59.42),(60.58,61)):f_+=[bx(x0,x1,.5,3.0,.28,.44,coral,.05),bx(x0,x1,.5,3.0,0,.28,woodD)]+[bx(x0 if x0<60 else x1-.08,x0+.08 if x0<60 else x1,.5+i*.84,.5+(i+1)*.84-.02,.5,1.05,coral,.035) for i in range(3)]
for y in(.1,1.1,2.1,3.1):f_+=[bx(59,61,y-.03,y+.03,1.84,1.9,cream,.01),bx(59,59.04,y-.03,y+.03,0,1.9,cream,.01),bx(60.96,61,y-.03,y+.03,0,1.9,cream,.01)]
f_+=guirnalda((59.06,.3,1.80),(59.06,3.1,1.80),.10,12,0,True)+guirnalda((60.94,.3,1.80),(60.94,3.1,1.80),.10,12,0,True)
FUR=[obj('furgo',f_)];FV=obj('fuera',[('box',T((60+i*3.4,8+(i%3),1.1+.5*(i%2))),[coral,cush,teal,wall][i%4],dict(s=(2.2,1,2.6+1.2*(i%3)),b=.05)) for i in range(-8,9)]+[bx(20,100,6,14,-.9,-.8,nieve)])
# ---------- reparto
NEG=('negra',(.17,.15,.22));beto=Beto('buzo','beto',('verdeaz',(.05,.50,.50),(.98,.72,.20)))
flaco=Beto('ladron','flaco',NEG);mora=Beto('ladron','mora',NEG);viejo=Beto('ladron','viejo',NEG);pulga=Beto('ladron','pulga',NEG);LAD=[flaco,mora,viejo,pulga]
comi=Beto('poli','comi');POL=[Beto('poli','poli1' if i%2 else 'poli2') for i in range(6)];guar=Beto('guardia','viejo');REH=[Beto('floreada','rubia'),Beto('traje','poli2'),Beto('buzov','mora'),Beto('traje','poli1')]
ALL=[beto]+LAD+[comi,guar]+POL+REH
PROPS=BO+TB+[BA,TA,MON,MT,PLA,PT,MESA,MEG,TOR,POR,CRE,FIE]+LLA+BIL+FAJ+LAG+VAH+COPOS+CO+SR_+SB+TP
# ---------- luces
LI={}
def light(n,kind,loc,e,col,size=.5,to=None):
    d=bpy.data.lights.new(n,kind);d.energy=e;d.color=col
    if kind=='AREA':d.size=size
    elif kind=='SUN':d.angle=.03
    else:d.shadow_soft_size=size
    o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.location=loc
    if to:o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
    LI[n]=(o,e);o.visible_camera=False;return o
light('sol','SUN',(0,0,10),4.2,(1,.70,.42),0,(7.0,6.2,5.2))
for i,(x,y) in enumerate(((0,42.7),(0,45.2))):light('ara%d'%i,'AREA',(x,y,3.3),70,(1,.80,.58),1.2,(x,y,0))
light('bov','AREA',(3.0,46.6,3.6),45,(1,.82,.62),1.,(3.2,48.8,1.4));light('ven','AREA',(-4.6,44.4,2.6),60,(1,.72,.46),2.,(0,44.6,.6))
light('fur','AREA',(60,1.6,1.82),16,(1,.82,.60),1.1,(60,1.6,0));light('furv','AREA',(60,3.1,1.25),16,(1,.62,.42),1.2,(60,0,.8))
light('sr','POINT',(-2.2,-6.6,2.0),0,(1,.12,.12),.3);light('sb','POINT',(2.2,-6.6,2.0),0,(.2,.35,1),.3)
light('fill','AREA',(0,0,0),0,(1,.82,.78),1.5);light('key','AREA',(0,0,0),0,(1,.84,.66),1.1);light('rim','AREA',(0,0,0),0,(.62,.5,1),.6)
GR={'calle':('sol',),'banco':('sol','ara0','ara1','bov','ven'),'furgo':('fur','furv')}
def put(n,loc,to,e=None,col=None):
    o,e0=LI[n];o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();o.data.energy=e0 if e is None else e;o.hide_render=o.data.energy<=1e-4
    if col:o.data.color=col
def donde(s,**k):
    for n,(o,e) in LI.items():o.data.energy=e*k.get(n,1) if n in GR[s] else 0;o.hide_render=o.data.energy<=1e-4
    for o in CALLE+HO:sh(o,s!='furgo')
    for o in BAN:sh(o,s=='banco')
    for o in FUR+[FV]:sh(o,s=='furgo')
    BG.inputs[1].default_value={'calle':.85,'banco':.55,'furgo':.9}[s]
# ---------- camara
cd=bpy.data.cameras.new('cam');CAM=bpy.data.objects.new('cam',cd);sc.collection.objects.link(CAM);sc.camera=CAM;cd.dof.use_dof=True;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.clip_start=.02
FK=[1]
def cam(t,p,to,lens=32,foc=None,f=2.2,shake=1,roll=0):
    p=V(p)+V((nz(t*.9,1),nz(t*.9,2),nz(t*.9,3)))*.022*shake;to=V(to)+V((nz(t*.8,4),nz(t*.8,5),nz(t*.8,6)))*.022*shake
    CAM.matrix_world=T(p)@(to-p).to_track_quat('-Z','Y').to_matrix().to_4x4()@R(roll+nz(t*.7,7)*.8*shake,'Z');cd.lens=lens;cd.dof.focus_distance=(V(foc)-p).length if foc else (to-p).length;cd.dof.aperture_fstop=f
    fp=V(foc) if foc else to;d_=min((fp-p).length,3.4);put('fill',p+V((0,0,.45)),fp,2.6*max(d_,.7)**2*FK[0])
ARG={'05':1,'08':2,'09':1} if len(W['05'])==14 else {}   # guion argentino: esas frases llevan menos palabras delante
def wt(l,w_,d=0):return W[l][w_-ARG.get(l,0)]+d
def blink(t,s=0):
    k=(t+s*1.7)%2.9;return 1 if k<.07 else .6 if k<.13 else 0
def talk(t,g=1.0):return cl(ENV[min(int(t*FPS),len(ENV)-1)]*g)
def nev(t):
    for i,o in enumerate(COPOS):sh(o,True);o.matrix_world=T((.25*math.sin(t*.8),.1*math.sin(t*.6),6*i-(t*.9)%6))
def reset():
    for c in ALL:c.hide()
    for o in PROPS:sh(o,False)
    FK[0]=1;puertaB(0)
def dentro(t,fiesta=False,bol=True):
    donde('banco');sh(FIE,fiesta)
    if bol:
        for i,(x,y,s) in enumerate(((2.3,47.6,1.15),(2.9,47.3,1.0),(4.0,47.4,1.2),(2.5,47.0,.85))):sh(BO[i],True);sh(TB[i],True);BO[i].matrix_world=T((x,y,0))@R(-12+i*9,'Z')@S(s)
def afuera(t,cops=False,cop_pos=None):
    donde('calle');nev(t)
    if cops:
        for o in CO+TP:sh(o,True)
        for i in range(len(SR_)):
            k=int(t*5+i*.5)%2;sh(SR_[i],k==0);sh(SB[i],k==1)
        k=int(t*5)%2
        for n,v in(('sr',k==0),('sb',k==1)):o,_=LI[n];o.data.energy=150 if v else 0;o.hide_render=not v
def H3(c):return c.H.translation.copy()
def dir_(yaw,lat=0,ad=1):   # (lateral, adelante) en mundo
    a=math.radians(yaw);return V((math.sin(a)*ad+math.cos(a)*lat,-math.cos(a)*ad+math.sin(a)*lat,0))
def ret(c,t,d=1.1,lat=.12,z=-.02,yaw=0,lens=38,dz=-.06,f=1.9,**k):   # primer plano de un personaje que mira hacia yaw
    h=H3(c);kd=dir_(yaw);put('key',h+dir_(yaw,-.75,.95)+V((0,0,.6)),h,7,(1,.82,.62));put('rim',h+dir_(yaw,.7,-.9)+V((0,0,.5)),h,9)
    cam(t,h+dir_(yaw,lat,d)+V((0,0,z)),h+V((0,0,dz)),lens,f=f,foc=h+dir_(yaw,0,.2),**k)
def camina(c,t,pos,yaw,sp=1.7,amp=.6,**k):
    ph=t*sp*math.tau
    def foot(p):s_=math.sin(p);return -.34*amp*math.cos(p),.08+max(0,s_)*.20*amp,(-30*max(0,math.sin(p+.8)) if math.cos(p)>0 else 10)
    a,za,pa=foot(ph);b_,zb,pb=foot(ph+math.pi);kk=dict(h=.80+.03*abs(math.sin(ph)),side=3*math.sin(ph),twist=7*math.cos(ph),fL=(.10,a,za),fR=(-.10,b_,zb),fpL=-pa,fpR=-pb,hL=(.30,.18*amp*math.cos(ph),.78),hR=(-.30,-.18*amp*math.cos(ph),.78));kk.update(k);c.pose(pos,yaw,**kk)
# ---------- PLANOS
def _frio(t,u,k=0):
    afuera(t);tr=math.sin(t*52)*.010;beto.pose((tr,-2.6,0),0,lean=4,buf=True,head=(3*math.sin(t*50)*.5,6-5*k,2*math.sin(t*47)),hL=(.12+tr,-.23,1.12),hR=(-.12-tr,-.23,1.10),lid=.22+blink(t)*.6,brow=10,browh=.008,mouth=.10+.08*abs(math.sin(t*26)),fL=(.06,0,.08),fR=(-.06,0,.08))
    h=H3(beto)
    for i,o in enumerate(VAH):
        p=(t*1.1+i/5)%1;sh(o,p<.8);o.matrix_world=T(h+V((.10+.42*p+.03*math.sin(i*3),-.26-.10*p,-.17+.13*p)))@S(.03+.075*p)
    return h
def calle_frio(t,u):
    h=_frio(t,u);put('key',h+V((-1,-1.2,.6)),h,10,(1,.78,.55));cam(t,(.32-.15*u,-5.1+.35*u,1.15),(.0,-2.6,1.24),34,f=2.6,foc=h)
def mascara(t,u):
    afuera(t);a=wt('01',5);k=sm(t,wt('01',2),a+.15);p=back(t,a+.12,a+.34)
    beto.pose((0,-2.6,0),0,lean=2,buf=True,masc=True,head=(0,-4+6*k-6*math.sin(p*3.14),0),hL=(.235,-.06,mix(1.98,1.36,k)),hR=(-.235,-.06,mix(1.98,1.36,k)),handrot=(-90,90),lid=.1+.9*(1 if .25<k<.95 else 0),brow=6-10*p,browh=.015*p,smile=.6*p,mouth=.05)
    if k<.97:
        beto.P['masc'].matrix_world=beto.H@T((0,0,.40*(1-k)));sh(beto.P['hair'],k<.55)
        for n in('brow','brow2'):beto.P[n].matrix_world=beto.P[n].matrix_world@T((0,.030*(1-k),-.012))
    h=H3(beto);put('key',h+V((-.9,-1.1,.5)),h,7,(1,.80,.58));cam(t,h+V((.10,-1.55+.15*u,.02)),h+V((0,0,.05-.06*k)),34,f=2,foc=h+V((0,-.2,0)),roll=-3+4*u)
def camina_banco(t,u):
    afuera(t);puertaB(70*sm(u,.5,.95));y=mix(-4.6,-1.7,u);camina(beto,t,(.0,y,0),180,buf=True,masc=True,sp=1.5);cam(t,(.95,-7.8+.7*u,.62),(.0,0,2.15),30,f=4,foc=(0,y,1.2))
def mala_idea(t,u):
    dentro(t);k=back(t,wt('01',11)-.1,wt('01',11)+.15);beto.pose((0,40.9,0),180,buf=True,masc=True,lid=.35*(1-k),brow=8*k,browh=.022*k,mouth=.04+.14*k,head=(0,0,6*k),hL=(.3,-.05,.75),hR=(-.3,-.05,.75));ret(beto,t,1.55-.55*eo(u,0,1),.06,.0,180,36,roll=-2+4*u)
LPOS=[(-1.15,44.9,0),(-.5,45.35,0),(.28,45.3,0),(1.05,45.0,0)]
def cuatro(t,u,):
    dentro(t);k=sm(t,wt('02',4),wt('02',4)+.3)
    for i,(c,p) in enumerate(zip(LAD,LPOS)):
        b_=c is pulga;c.pose((p[0]*.82+.16,p[1],0),200-i*14,scale=1.25 if b_ else 1,masc=True,lean=10+4*math.sin(t*6+i),head=(10*math.sin(t*2+i),10,0),hL=(.22,-.38,.86+.06*math.sin(t*9+i)),hR=(-.22,-.38,.86+.06*math.cos(t*9+i)))
    for i,o in enumerate(FAJ):sh(o,True);o.matrix_world=T((-1.9+i*.5,46.35,1.15+.055*(i%2)))@R(i*37,'Z')
    beto.pose((.02,41.95,0),180,buf=True,masc=True,hL=(.3,-.05,.75),hR=(-.3,-.05,.75));put('key',(-1.5,42.6,3),(0,45,1),40,(1,.82,.62));cam(t,mv((1.05,40.35,1.95),(.75,40.75,1.85),u),(.0,45.2,1.12),25,f=4,foc=(0,45,1.4))
def _fila(t,k,**kw):
    for i,(c,p) in enumerate(zip(LAD,LPOS)):
        q=back(t,k+i*.07,k+.28+i*.07);c.pose((p[0]*.86,p[1]-.3+(.35 if c is pulga else 0),0),mix(190-i*10,(-2*(p[0])),cl(q,0,1.1)),scale=1.25 if c is pulga else 1,masc=True,**{kk:(v(i) if callable(v) else v) for kk,v in kw.items()})
def miran(t,u):
    dentro(t);a=wt('02',7)-.12;_fila(t,a,lid=.04,brow=-6,hL=(.24,-.2,.85),hR=(-.24,-.2,.85),head=(0,-2,0));put('key',(-1.2,42.6,2.5),(0,45,1.4),26,(1,.82,.62));cam(t,(.0,42.2+.45*eo(u,.2,1),1.55),(.0,45,1.42),26,f=3,foc=(0,44.7,1.5))
def jefe(t,u):
    dentro(t);a=wt('02',10);j=back(t,a-.05,a+.22);m=talk(t,1.2)*(t>a-.05);b_=lambda i:abs(math.sin(t*11+i*1.3))*.06*j
    _fila(t,-9,lid=.0,brow=6,browh=.02*j,mouth=.1+m,smile=.9*j,hL=lambda i:(.24+.16*j,-.2,.85+.85*j+b_(i)),hR=lambda i:(-.24-.16*j,-.2,.85+.85*j-b_(i)),h=.83,head=lambda i:(0,-8*j,6*math.sin(t*9+i)*j));put('key',(-1.2,42.6,2.5),(0,45,1.4),28,(1,.82,.62))
    for i,o in enumerate(BIL[:20]):
        p=cl((t-a-.02*i)/1.9);sh(o,p>0);q=random.Random(i);o.matrix_world=T((q.uniform(-1.6,1.6),44.2+q.uniform(-.9,.5),1.2+2.6*p-3.6*p*p*q.uniform(.8,1.1)+.3))@R(t*300+i*50,'X')@R(i*40+t*120,'Z')
    cam(t,(.0,41.75-.25*eo(u,0,.4),1.25),(.0,45,1.55),25,f=3.5,foc=(0,44.6,1.5),shake=1.8,roll=2*math.sin(t*3))
def moneda(t,u):
    dentro(t);c=V((0,41.35,1.28));sh(MON,True);sh(MT,True);MON.matrix_world=T(c+V((0,0,.035)))@R(22*math.sin(t*2.6),'Z')@S(1.5)
    beto.pose((.12,41.95-.25,0),0,buf=True,masc=True,lid=.1,head=(0,10,0),hR=(-.11,-.34,1.20),hL=(.3,-.05,.8),handrot=(0,10));cam(t,c+V((.16-.10*u,-.95+.18*u,.10)),c+V((0,0,.06)),40,f=2,foc=c)
def soyyo(t,u):
    dentro(t);e=t>wt('03',10)-.03;s_=sm(t,wt('03',11)-.1,wt('03',11)+.1);lk=30*math.sin((t-wt('03',9))*5.2)*(1-s_);m=talk(t,1)*(1 if e else .0)
    beto.pose((0,41.6,0),180,buf=True,masc=True,lid=.05+blink(t,2)*.8,gaze=(lk,0),head=(lk*.25,8*math.sin(s_*3.14)+2,-5+8*s_),mouth=m*.8+.03,smile=.9*s_,brow=12-16*s_,browh=.016,hL=(.28,-.18,.9),hR=(-.28+.20*s_,-.18-.12*s_,.9+.28*s_));h=H3(beto)
    ret(beto,t,1.25-.2*u,.0,-.02,180,38,roll=2-3*u)
    for i,o in enumerate(LAG[:2]):p=((t*.55+i*.5)%1);sh(o,True);o.matrix_world=beto.H@T(((-1)**i*.17,-.19-.01*p,.15-.2*p))@S(.8)
def _ronda(t,mir=0):
    for c,p,y in zip((flaco,mora,viejo),((-.95,43.4,0),(.15,44.15,0),(1.15,43.5,0)),(70,0,-75)):c.pose(p,y,masc=True,lean=12,head=(4*math.sin(t*2+y),12-14*mir,10*mir),lid=.08,hL=(.2,-.36,.95),hR=(-.2,-.36,.95),brow=-4)
def plano_mesa(t,u):
    dentro(t);sh(MESA,True);MESA.matrix_world=T((.1,43.25,0));_ronda(t);pulga.pose((-.75,44.6,0),15,scale=1.25,masc=True,lean=10,head=(0,10,0),lid=.1);k=eo(u,0,.45);sh(PLA,True);sh(PT,True);PLA.matrix_world=T((.1,mix(43.75,43.1,k),.86+.12*(1-k)))@R(6-20*(1-k),'Z')@R(-88,'X')@S(1.45)
    beto.pose((.1,42.3,0),180,buf=True,masc=True,lean=8,head=(0,14,0),hL=(.25,-.35,.95),hR=(-.25,-.35,.95));put('key',(-.8,42.6,2.7),(.1,43.3,.9),22,(1,.84,.64));cam(t,mv((.95,41.45,2.55),(.75,41.7,2.45),u),(.08,43.5,1.08),25,f=3.5,foc=(.1,43.2,1))
def plano_reves(t,u):
    dentro(t);k=back(t,wt('04',9)-.1 if len(W['04'])>9 else wt('04',8),wt('04',8)+.3);beto.pose((0,42.6,0),0,buf=True,masc=True,lid=.12,brow=-10,gaze=(0,-14),head=(0,10,0),hL=(.40,-.34,1.05),hR=(-.40,-.34,1.05),handrot=(-60,60));sh(PLA,True);sh(PT,True);PLA.matrix_world=T((0,42.16,1.02))@R(180,'Y')@R(12,'X')@S(1.35)
    flaco.pose((.62,43.1,0),8,masc=True,lid=.05,head=(12,0,-6-22*k),brow=8,browh=.01,gaze=(-14,-14));viejo.pose((-.66,43.1,0),-8,masc=True,lid=.1,head=(-12,0,6+22*k),brow=8,gaze=(14,-14));h=H3(beto)
    put('key',(-.9,41.3,2.2),h,13,(1,.82,.62));cam(t,(.05,40.45+.25*u,1.42),(0,42.5,1.24),33,f=3,foc=(0,42.3,1.2))
def _par(t,**k):
    pulga.pose((.10,43.1,0),0,scale=1.32,masc=True,**k)
def pulga_(t,u):
    dentro(t);_par(t,lid=.18,brow=-14,hL=(.42,-.05,.80),hR=(-.42,-.05,.80),head=(0,6,0),h=.83+.006*math.sin(t*3));h=H3(pulga);beto.pose((-.42,42.35,0),150,buf=True,masc=True,lid=.0,head=(0,-22*sm(u,.35,.8),0),gaze=(0,12))
    put('key',(-.9,41.5,2.6),h,16,(1,.82,.62));put('rim',(1.2,44.2,2.6),h,16);z=eo(u,.05,.85);cam(t,(.55,40.75,mix(.45,.95,z)),(.05,43.0,mix(.62,1.62,z)),30,f=3,foc=(.1,43,1.5))
def pregunta(t,u):
    dentro(t);k=sm(t,wt('05',8),wt('05',10));m=talk(t,1.1)*(t>wt('05',10)-.05);lk=24*math.sin(t*4)*(1-k)
    pulga.pose((.52,42.55,0),-35,scale=1.25,masc=True,lean=18*k,lid=.1+blink(t,1),brow=8,browh=.012,gaze=(-10,-6),mouth=m,head=(-14,4,-8*k),hR=(-.16,-.38,1.18),hL=(.3,-.1,.8));beto.pose((-.28,42.25,0),12,buf=True,masc=True,lid=.0+blink(t,3),gaze=(18,8),brow=12,browh=.02,mouth=.05,head=(14,-6,0),hL=(.25,-.1,.8),hR=(-.25,-.1,.8));h=(H3(beto)+H3(pulga))/2
    put('key',(-.9,41.1,2.2),h,13,(1,.82,.62));put('rim',(1.3,43.6,2.4),h,13);cam(t,(.05,40.55+.3*u,1.52),h+V((0,0,-.06)),36,f=3,foc=H3(beto)+V((.1,-.1,0)))
def ocurre(t,u):
    dentro(t);lk=32*math.sin(t*6.5);beto.pose((0,42.4,0),0,buf=True,masc=True,lid=.02+blink(t),gaze=(lk,6),brow=14,browh=.022,mouth=.06+.05*abs(math.sin(t*20)),head=(lk*.2,-3,3*math.sin(t*3)),hL=(.07,-.30,1.18),hR=(-.07,-.30,1.16),handrot=(30,-30));ret(beto,t,1.25-.32*u,-.05,.0,0,38,roll=-4+7*u)
    for i,o in enumerate(LAG[:5]):p=((t*.7+i*.23)%1);sh(o,True);x=(.17,-.18,.13,-.12,.19)[i];o.matrix_world=beto.H@T((x,-.22+abs(x)*.5-.02,.17-.24*p))@S(.75)
def nadie(t,u):
    dentro(t);a=wt('06',9);m=talk(t,1.1)*(t>a-.05);k=back(t,a-.1,a+.2);d=sm(t,wt('06',13),wt('06',13)+.25)
    beto.pose((0,42.9,0),0,buf=True,masc=True,lid=0,brow=-8,mouth=m,hR=(-.34,-.20,.9+.75*k),hL=(.32,-.25,.95+.2*k),head=(0,-4,0))
    for i,(c,p,y) in enumerate(zip(LAD,((-1.15,43.7,0),(1.05,43.6,0),(-.62,44.6,0),(.70,44.75,0)),(25,-25,10,-10))):c.pose(p,y,scale=1.25 if c is pulga else 1,masc=True,lid=.0,brow=10*d,browh=.02*d,mouth=.3*d,hL=(.20+.2*d,-.30,1.0+.12*d),hR=(-.20-.2*d,-.30,1.0+.12*d),head=(0,-3,0))
    for i,o in enumerate(BIL):
        q=random.Random(i*3);c,p=LAD[i%4],((-1.15,43.4),(1.05,43.3),(-.62,44.2),(.70,44.3))[i%4];g_=max(0,t-wt('06',13)-.03*(i%5));sh(o,True);z=max(.03,1.12+.016*(i//4)-1.6*g_*g_-.25*g_);o.matrix_world=T((p[0]+q.uniform(-.3,.3)*min(1,g_*2.2),p[1]-.02+q.uniform(-.3,.3)*min(1,g_*2.2),z))@R(i*33*min(1,g_*3),'Z')@R((g_*400+i*30)*(z>.04)*(g_>0),'X')
    put('key',(-1.1,41.0,2.6),(0,43,1.3),24,(1,.82,.62));cam(t,(.25-.3*u,40.35+.25*u,1.30),(0,43.2,1.22),29,f=3.5,foc=(0,42.8,1.4))
def _quietos(t,k=0):
    beto.pose((0,42.9,0),0,buf=True,masc=True,lid=blink(t),brow=12,browh=.02,mouth=.05,gaze=(30*math.sin(t*5),0),hR=(-.34,-.20,1.65),hL=(.32,-.25,1.15))
    for c,p,y in zip(LAD,((-1.15,43.7,0),(1.05,43.6,0),(-.62,44.6,0),(.70,44.75,0)),(25,-25,10,-10)):c.pose(p,y,scale=1.25 if c is pulga else 1,masc=True,lid=blink(t,p[0]),brow=4,browh=.015,hL=(.4,-.30,1.12),hR=(-.4,-.30,1.12))
    for i,o in enumerate(BIL):q=random.Random(i*3);sh(o,True);o.matrix_world=T((q.uniform(-1.4,1.4),42.9+q.uniform(-.7,1),.03+.002*i))@R(i*33,'Z')
def silencio(t,u):
    dentro(t);_quietos(t);sh(BIL[0],True);BIL[0].matrix_world=T((.45+.22*math.sin(t*6),42.3,1.75-.85*u))@R(25*math.sin(t*6),'Y')@R(40,'Z')@S(1.3);put('key',(-1.1,41.0,2.6),(0,43,1.3),22,(1,.82,.62));cam(t,(0,39.95+.05*u,1.5),(0,43.2,1.3),24,f=5,foc=(0,42.8,1.4),shake=.3)
def genio(t,u):
    dentro(t);a=wt('07',4);k=back(t,a-.1,a+.25);m=talk(t,1)*(t>a-.05);pulga.pose((0,42.6,0),0,scale=1.3,masc=True,lid=.0,brow=12*k,browh=.026*k,mouth=m*.8+.06,smile=.9*k,head=(0,-5*k,9*k),hL=(.09,-.30,1.15),hR=(-.09,-.30,1.15),handrot=(40,-40),gaze=(0,8*k));flaco.pose((-.85,43.5,0),15,masc=True,lid=.1,head=(0,8*math.sin(t*6),0));mora.pose((.85,43.6,0),-15,masc=True,lid=.1,head=(0,8*math.sin(t*6+1),0))
    ret(pulga,t,1.75-.35*u,.0,-.08,0,36,dz=-.10)
    for i,o in enumerate(LAG[:2]):p=cl((t-a)/1.3);sh(o,p>.0 and p<1);o.matrix_world=pulga.H@T(((-1)**i*.10,-.235,.0-.10*p))@S(1)
CPO=[(-4.6,-5.0,160),(-2.0,-4.9,175),(1.9,-5.0,190),(5.4,-4.9,200),(-.6,-7.8,178),(3.3,-7.7,185)]
def _polis(t,**k):
    for i,(c,(x,y,a)) in enumerate(zip(POL,CPO)):c.pose((x,y,-.08 if y<-4.2 else 0),a,cap=True,lid=.1+blink(t,i*.4),**{kk:(v(i) if callable(v) else v) for kk,v in k.items()})
def policia(t,u):
    afuera(t,True);k=eo(u,0,.5);_polis(t,hL=(.22,-.35,1.15),hR=(-.22,-.35,1.15),brow=-8);comi.pose((.2,-4.3,0),180,cap=True,brow=-14,lid=.15,hR=(-.40,-.05,.92),hL=(.40,-.05,.92),head=(0,4,0))
    for i in(0,1,2):   # llegan derrapando
        (x,y),a=CPOS[i];M1=T((x+(1-k)*7*(1 if i!=0 else -1),y,-.08))@R(a+(1-k)*14,'Z');CO[i].matrix_world=M1;SR_[i].matrix_world=M1;SB[i].matrix_world=M1;[setattr(TP[2*i+j],'matrix_world',M1@T((.10,-q*.878,.50))@R(0 if q>0 else 180,'Z')@R(90,'X')) for j,q in enumerate((1,-1))]
    put('key',(-3,-1,3.2),(0,-5,1),60,(1,.80,.60));cam(t,mv((-1.2,-.9,1.1),(.5,-.75,2.0),eo(u,0,1)),(.3,-5.6,1.15),24,f=5,foc=(.2,-4.5,1.3),shake=1.5)
def _llanto(t,c,n=8):
    for i,o in enumerate(LAG[:n]):
        p=(t*1.7+i/n)%1;q=(-1)**i;sh(o,True);o.matrix_world=c.H@T((q*(.10+.16*p),-.225-.10*p,.03+.14*p-.50*p*p))@S(1.05)
def llora(t,u):
    dentro(t);a=wt('08',12)-.1;k=sm(t,a-.3,a);s_=abs(math.sin(t*13));pulga.pose((0,42.6,0),0,scale=1.3,masc=True,lid=.2+.45*k,low=.35*k,brow=16,browh=.01,mouth=.15+k*(.55+.25*s_),head=(0,-10*k+3*s_,4*math.sin(t*7)),hL=(.20,-.28,1.28),hR=(-.20,-.28,1.28),torsoz=.012*s_)
    if k>.5:_llanto(t,pulga)
    ret(pulga,t,1.45-.15*u,.05,-.04,0,37,dz=-.08,shake=1.5)
def cumple(t,u):
    dentro(t);s_=abs(math.sin(t*9));pulga.pose((.0,43.0,0),0,scale=1.25,h=.30,masc=True,gorro=True,lid=.45,low=.25,brow=16,mouth=.20+.12*s_,head=(4*math.sin(t*3),12,5),hL=(.12,-.36,.50),hR=(-.12,-.36,.50),fL=(.24,-.62,.08),fR=(-.24,-.62,.08),torsoz=.01*s_,knee=(0,-.4,1));_llanto(t,pulga,6)
    pt=.05*abs(math.sin(t*7));k=sm(t,wt('08',18),wt('08',18)+.35);beto.pose((-.78,43.15,0),42,buf=True,masc=True,lean=10,lid=.15+blink(t,2),brow=12,gaze=(0,-16),head=(8,12,0),hL=(.42,-.52,mix(.95,1.02,k)+pt),hR=(-.3,-.05,.8))
    flaco.pose((.95,43.9,0),-30,masc=True,lid=.1,brow=14,head=(0,10,8),hL=(.1,-.3,1.1),hR=(-.1,-.3,1.1));mora.pose((.25,44.6,0),-5,masc=True,lid=.1,brow=14,head=(0,10,-8))
    put('key',(-.9,41.1,2.3),(0,43,.9),15,(1,.82,.62));cam(t,(.25,40.35+.45*u,1.0),(-.12,43,.94),31,f=3,foc=(0,42.7,1.0))
def _megaf(c,t,yaw,up=0):
    sh(MEG,True);h=c.H;MEG.matrix_world=h@T((0,-.34,-.13))@R(-4-up,'X')@S(1.05)
def megafono(t,u):
    dentro(t);k=back(t,wt('09',2)-.1,wt('09',4)+.1);beto.pose((0,42.3,0),25*(1-sm(u,.3,.7)),buf=True,masc=True,lid=.05,brow=-14*k,hR=(-.14,-.42,mix(.9,1.22,k)),hL=(.30,-.10,.85),head=(0,0,0),mouth=.05);h=beto.HR.translation.copy();sh(MEG,True);yw=math.radians(25*(1-sm(u,.3,.7)));MEG.matrix_world=T(h+V((0,0,.14)))@R(math.degrees(yw)-35,'Z')@R(-10,'X')
    for c,p,y in((pulga,(-.72,43.3,0),15),(flaco,(.74,43.2,0),-15),(mora,(.25,44.0,0),0)):c.pose(p,y,scale=1.25 if c is pulga else 1,masc=True,gorro=c is pulga,lid=.05,brow=8,browh=.01,head=(0,0,0))
    put('key',(-1,40.8,2.3),(0,42.3,1.3),14,(1,.82,.62));cam(t,(.35-.2*u,40.0+.35*u,1.30),(0,42.6,1.38),31,f=3,foc=(0,42.1,1.4))
def torta_grito(t,u):
    afuera(t);puertaB(78);m=talk(t,1.2);j=.02*m;beto.pose((0,-1.25,.1),0,buf=True,masc=True,lean=10,lid=.0+.3*m,brow=-14,mouth=m,head=(0,-8,4*math.sin(t*8)),hR=(-.07,-.44,1.22),hL=(.42,-.25,1.55+.06*math.sin(t*15)));_megaf(beto,t,0,0);h=H3(beto);pulga.pose((.62,-.45,.2),0,scale=1.2,masc=True,gorro=True,lid=.1,brow=12,head=(0,0,8));put('key',h+V((-1,-1.3,.7)),h,12,(1,.8,.58))
    cam(t,h+V((.42,-1.85+.35*eo(u,0,1),-.28)),h+V((.05,0,-.10)),31,f=2.6,foc=h+V((0,-.2,0)),shake=2.5,roll=4*math.sin(t*4))
def polis_miran(t,u):
    afuera(t,True);k=sm(t,wt('09',11),wt('09',11)+.25);comi.pose((0,-5.0,0),180,cap=True,lid=.0,brow=6,browh=.02,mouth=.18,head=(30*k,0,8*k),gaze=(18*k,0),hL=(.3,-.05,.8),hR=(-.3,-.05,.8));POL[0].pose((-.80,-5.2,0),180,cap=True,lid=.05,browh=.02,brow=8,mouth=.1,head=(28*k,0,0));POL[1].pose((.80,-5.2,0),180,cap=True,lid=.05,browh=.02,brow=8,mouth=.1,head=(-28*k,0,0))
    h=H3(comi);put('key',h+V((.9,1.3,.7)),h,13,(1,.82,.62));cam(t,(.0,-2.55-.2*u,1.45),h+V((0,0,-.12)),33,f=3,foc=h)
def torta_va(t,u):
    afuera(t,True);y=mix(-4.6,-2.6,u);sh(TOR,True)
    for o in LLA:sh(o,True)
    p=V((.0,y,0));camina(POL[0],t,p,180,sp=1.6,amp=.45,cap=True,smile=.7,mouth=.05,lid=.1,hL=(.17,-.40,1.02),hR=(-.17,-.40,1.02),handrot=(-70,70));TOR.matrix_world=T(p+V((0,.46,1.05+.012*math.sin(t*20))))@R(3*math.sin(t*10),'Y')
    comi.pose((.95,-4.6,0),190,cap=True,hL=(.06,-.3,1.15),hR=(-.06,-.3,1.15),smile=.6,lid=.2,brow=6);POL[1].pose((-1.05,-4.7,0),170,cap=True,smile=.8,lid=.1);h=H3(POL[0]);put('key',h+V((.9,1.2,.6)),h,11,(1,.80,.58))
    cam(t,(.45,y+2.1,1.15),(.03,y+.1,1.20),31,f=2.8,foc=(0,y+.45,1.15))
def _fl(t):
    for i,o in enumerate(LLA):sh(o,True);o.matrix_local=T((.065*math.cos(i*1.257),.065*math.sin(i*1.257),.445))@S(1,1,1+.25*math.sin(t*23+i*2))
def velitas(t,u):
    dentro(t,True);sh(TOR,True);_fl(t);sh(MESA,True);MESA.matrix_world=T((0,42.9,0));TOR.matrix_world=T((0,42.9,.83))@R(t*18,'Z')@S(1.15);pulga.pose((0,43.85,0),0,scale=1.25,masc=True,gorro=True,lid=.0,browh=.025,brow=8,smile=1,mouth=.35,head=(0,12,0),gaze=(0,-10),hL=(.1,-.28,1.05),hR=(-.1,-.28,1.05))
    c=V((0,42.9,1.15));put('key',c+V((-.9,-.9,.9)),c,7,(1,.78,.5));cam(t,c+V((.30-.3*u,-1.62+.22*u,.30)),c+V((0,.3,.20)),29,f=2.6,foc=c+V((0,-.1,0)))
def _canto(c,t,p,y,i,s=1,**k):
    b_=math.sin(t*9.2+i*.0);c.pose(p,y,scale=s,side=6*b_,head=(0,-5,10*b_),mouth=.25+.5*abs(math.sin(t*9.2+i)),smile=.9,lid=.25,brow=8,browh=.015,gorro=True,**k)
def _confeti(t,c,n=28):
    for i,o in enumerate(BIL[:n]):q=random.Random(i*5);p=(t*.45+q.random())%1;sh(o,True);o.matrix_world=T(V(c)+V((q.uniform(-1.6,1.6),q.uniform(-.8,1.2),2.0-2.2*p)))@R(t*200+i*40,'X')@R(i*50,'Z')@S(.55)
def canta_l(t,u):
    dentro(t,True);_confeti(t,(0,43.2,.9))
    for i,(c,p,y) in enumerate(zip([beto,pulga,flaco,mora,viejo],((-.42,42.9,0),(.42,43.35,0),(-1.05,43.5,0),(1.10,43.2,0),(-.2,44.1,0)),(6,0,15,-15,0))):_canto(c,t,p,y,i,1.25 if c is pulga else 1,masc=True,hL=(.30,-.15,1.15+.1*math.sin(t*9.2)),hR=(-.30,-.15,1.15-.1*math.sin(t*9.2)),**(dict(buf=True) if c is beto else {}))
    put('key',(-1,41,2.5),(0,43.1,1.4),20,(1,.82,.62));cam(t,(.25-.3*u,40.6,1.35),(0,43.2,1.38),29,f=4,foc=(0,42.9,1.4),roll=3*math.sin(t*4.6))
def canta_r(t,u):
    dentro(t,True);_confeti(t,(-1,45.0,.7))
    for i,(c,x) in enumerate(zip(REH,(-2.5,-1.75,-1.0,-.25))):_canto(c,t,(x,45.55+.1*(i%2),0),4-i*3,i,h=.30,fL=(.12,-.62,.08),fR=(-.12,-.62,.08),hL=(.13,-.30,.72+.08*abs(math.sin(t*9.2))),hR=(-.13,-.30,.72+.08*abs(math.sin(t*9.2))),knee=(0,-.4,1))
    put('key',(-2,43.4,2.2),(-1.4,45.5,.9),18,(1,.82,.62));cam(t,mv((-2.1,43.15,1.05),(-.75,43.15,1.05),u),(mix(-1.75,-1.0,u),45.5,.95),27,f=3,foc=(-1.4,45.4,1))
def canta_c(t,u):
    afuera(t,True);_canto(comi,t,(0,-4.9,-.08),180,0,1,hR=(-.07,-.42,1.20),hL=(.45,-.15,1.45+.15*math.sin(t*9.2)),cap=True);sh(comi.P['gorro'],False);_megaf(comi,t,180)
    for c,x,i in((POL[0],-.95,1),(POL[1],.95,2)):_canto(c,t,(x,-5.3,-.08),180,i,cap=True);sh(c.P['gorro'],False)
    h=H3(comi);put('key',h+V((.9,1.3,.7)),h,13,(1,.82,.62));cam(t,(1.55-.25*u,-3.15,1.35),h+V((.10,.1,-.10)),29,f=3,foc=h,roll=3*math.sin(t*4.6))
def aplauden(t,u):
    afuera(t,True);p_=.07*abs(math.sin(t*16));_polis(t,smile=.9,mouth=.2,brow=6,browh=.015,hL=lambda i:(.03+p_,-.34,1.20),hR=lambda i:(-.03-p_,-.34,1.20),handrot=(60,-60),head=lambda i:(0,-2,6*math.sin(t*5+i)));comi.pose((.1,-4.5,0),180,cap=True,smile=1,mouth=.25,lid=.4,brow=10,hL=(.03+p_,-.34,1.20),hR=(-.03-p_,-.34,1.20),handrot=(60,-60),head=(0,-4,6*math.sin(t*5)))
    put('key',(-2,-1.5,2.8),(0,-4.6,1.2),45,(1,.82,.62));cam(t,mv((-1.9,-1.9,1.35),(-.9,-1.8,1.35),u),(mix(-.8,.2,u),-4.8,1.22),28,f=4,foc=(0,-4.6,1.4))
def _tren(t,x0,y,yaw=90):
    L_=[beto,pulga,flaco,mora,viejo,REH[0]];prev=None;bt=t*2.3
    for i,c in enumerate(L_):
        s=1.25 if c is pulga else 1;p=V((x0-i*.78-(.12 if i>1 else 0),y,0));ph=bt*math.pi*2/2+i*.0;k_=math.sin(ph);hop=.05*abs(math.sin(ph*2))
        fw=.18*k_;kw=dict(h=.80+hop,side=9*k_,twist=6*k_,lean=4,head=(0,-4,-10*k_),smile=1,mouth=.25+.2*abs(k_),lid=.2,brow=8,browh=.015,fL=(.12+.12*max(0,k_),-.12*max(0,k_),.08+.22*max(0,k_)),fR=(-.12-.12*max(0,-k_),-.12*max(0,-k_),.08+.22*max(0,-k_)),gorro=True,scale=s)
        if c in LAD or c is beto:kw['masc']=True
        if c is beto:kw.update(buf=True,hL=(.42,-.2,1.55+.12*k_),hR=(-.42,-.2,1.55-.12*k_))
        else:
            zz=(1.62 if prev is pulga else 1.28)/s;kw.update(hL=(.17,-.52/s,zz),hR=(-.17,-.52/s,zz))
        c.pose(tuple(p),yaw,**kw);prev=c
def trencito(t,u):
    afuera(t);puertaB(80);x=mix(.9,2.5,u);_tren(t,x,-1.75);_confeti(t,(0,-2.2,1.0));put('key',(-1,-5,2.8),(0,-1.8,1.2),40,(1,.82,.62));cam(t,(x-.8,-6.2,1.05),(x-1.0,-1.75,1.22),28,f=5,foc=(x-1.3,-1.8,1.3),roll=2*math.sin(t*7.2))
def trencito2(t,u):
    afuera(t,True);x=mix(1.0,2.5,u);_tren(t,x,-2.2);_confeti(t,(x-.5,-2.4,1.0))
    for i,c in enumerate(POL[:3]):c.pose((x-3.4+i*1.5,-4.6,0),180,cap=True,smile=.8,hL=(.06,-.34,1.2),hR=(-.06,-.34,1.2))
    put('key',(x+1.6,-3.3,2.4),(x-.3,-2.2,1.4),18,(1,.82,.62));cam(t,(x+2.15,-2.62,1.38),(x-.6,-2.16,1.34),29,f=4,foc=(x-.2,-2.2,1.4),shake=2,roll=4*math.sin(t*7.2))
def _furgo(t,**k):
    donde('furgo');sh(FV,True);FV.matrix_world=T((-((t*7)%13.6)+6,0,0));b_=.012*math.sin(t*19)
    for i,(c,x,y,a) in enumerate(((pulga,59.30,2.25,62),(flaco,60.74,2.35,-62),(mora,60.74,1.55,-62),(beto,59.27,1.30,62))):
        s=1.08 if c is pulga else 1;c.pose((x,y,b_*(1+.3*i)),a,scale=s,h=.56,masc=True,gorro=c is pulga,fL=(.14,-.46,.08),fR=(-.14,-.46,.08),**({**dict(lid=.12+blink(t,i),smile=.8,head=(0,6,4*math.sin(t*4+i)),hL=(.16,-.38,.72),hR=(-.16,-.38,.72)),**(dict(buf=True) if c is beto else {}),**k}))
    sh(BA,True);sh(TA,True);BA.matrix_world=T((60.02,1.75,b_))@R(0,'Z')
def furgo(t,u):
    _furgo(t,gaze=(0,-10));k=sm(t,wt('13',4),wt('13',6));
    for i,c in enumerate((beto,mora)):pass
    put('key',(60,.3,1.7),(60,1.8,.9),8,(1,.82,.62));cam(t,(60.05,-.95+.35*u,1.45),(60.0,1.9,.84),27,f=4,foc=(60,1.7,1),shake=2.5)
def _guardia(t,k,come=0):
    guar.pose((60.02,1.80,mix(-.62,-.02,k)),0,h=.42,cap=True,lid=.15+.5*come,smile=1,mouth=.08+.25*abs(math.sin(t*12))*(1-come),brow=8,browh=.015,head=(0,0,6*math.sin(t*3)),hR=(-.10,-.30,.86),hL=(.30,-.24,.72),fL=(.1,-.1,.08),fR=(-.1,-.1,.08));sh(CRE,k>.3);CRE.matrix_world=guar.H;sh(POR,k>.3);POR.matrix_world=T(guar.HR.translation+V((.02,-.02,.07)))@S(1.2)
def bolsa_(t,u):
    k=back(t,wt('13',14)-.15,wt('13',14)+.25);_furgo(t,lid=0,browh=.02*min(1,k),brow=10*min(1,k),mouth=.3*min(1,k),smile=0,gaze=(0,-8));_guardia(t,k);put('key',(59.7,.2,1.6),(60,1.8,.9),8,(1,.82,.62));cam(t,(60.1,-.25+.1*u,1.42),(60.01,1.8,.92),27,f=3.5,foc=(60,1.6,1),shake=2)
def rica(t,u):
    a=wt('13',19);m=talk(t,1.1)*(t>a-.05);_furgo(t,lid=0,browh=.02,brow=10,smile=0,mouth=.1);_guardia(t,1,0);ch=abs(math.sin(t*13))*(t<a-.1);guar.pose((60.02,1.80,-.02),0,h=.42,cap=True,lid=.1+.5*(t<a-.1),smile=1,mouth=.10*ch+m,brow=10,browh=.02,head=(0,-4,8*math.sin(t*3)),hR=mv((-.05,-.34,1.0),(-.34,-.28,1.10),sm(t,a-.2,a)),hL=(.30,-.24,.72),fL=(.1,-.1,.08),fR=(-.1,-.1,.08));CRE.matrix_world=guar.H;POR.matrix_world=T(guar.HR.translation+V((.0,-.03,.07)))@S(1.2);h=H3(guar)
    put('key',h+V((-.5,-1,.45)),h,6,(1,.82,.62));cam(t,h+V((.06,-1.35+.2*u,-.02)),h+V((0,0,-.10)),36,f=2.4,foc=h+V((0,-.2,0)),shake=1.6)
def vuelve(t,u):
    afuera(t);x=mix(-3.6,-1.6,u);camina(beto,t,(x,-2.3,0),90,sp=1.6,buf=True,lid=.12+blink(t),smile=.6,brow=4);h=H3(beto);put('key',(x+.6,-4.6,2.3),h,18,(1,.80,.58));cam(t,(x+.75,-5.5,1.2),(x+.35,-2.0,1.42),29,f=4,foc=(x,-2.3,1.4))
def moneda2(t,u):
    afuera(t);c=V((0,-3.02,1.28));sh(MON,True);sh(MT,True);MON.matrix_world=T(c+V((0,0,.035)))@R(22*math.sin(t*2.6),'Z')@S(1.5);beto.pose((.12,-2.62,0),0,buf=True,lid=.3,smile=.3,head=(0,12,0),gaze=(0,-10),hR=(-.11,-.38,1.20),hL=(.3,-.05,.8));cam(t,c+V((.18-.1*u,-1.05+.2*u,.08)),c+V((0,0,.10)),38,f=2.2,foc=c)
def otra_vez(t,u):
    a=wt('14',13);k=sm(t,a-.1,a+.35);h=_frio(t,u,1-k)
    if k>.0:beto.pose((math.sin(t*52)*.010*k,-2.6,0),0,lean=4,buf=True,lid=.15,brow=10-12*k,browh=.01,smile=.8*k,mouth=.08,gaze=(-24*k*(1-sm(t,a+.5,a+.8)),0),head=(3*math.sin(t*50)*.5*k,2,4*k),hL=(.12,-.23,1.12),hR=mv((-.12,-.23,1.10),(-.30,-.36,1.42),k),fL=(.06,0,.08),fR=(-.06,0,.08));sh(beto.P['masc'],k>.15);beto.P['masc'].matrix_world=T(beto.HR.translation+V((-.03,-.03,-.06)))@R(14*math.sin(t*5),'Y')@T((0,0,-.30))@S(.9,.55,.9)
    h=H3(beto);put('key',h+V((-1,-1.2,.6)),h,10,(1,.78,.55));cam(t,(.32-.15*u,-5.1+.35*u,1.15),(.0,-2.6,1.24),34,f=2.6,foc=h)
NOM={'pulga':pulga_,'bolsa':bolsa_}
SH=[(a,b_,NOM.get(n,globals().get(n))) for a,b_,n in TL['shots']]
def plano(fn,t,a,b_):
    reset();fn(t,(t-a)/(b_-a))
    sc.camera.data.clip_start=1.1 if fn.__name__=='policia' else .45 if not COPOS[0].hide_render and fn.__name__ not in('torta_grito','megafono') else .02
def frame(f):
    t=(f+.5)/FPS
    for a,b_,fn in SH:
        if a<=t<b_:break
    plano(fn,t,a,b_)
if __name__=='__main__':
    mode=sys.argv[1];out=sys.argv[3]
    if mode=='frames':fr=[round(float(x)*FPS) for x in sys.argv[2].split(',')]
    elif mode=='plan':   # solo lo que no se puede reutilizar: [fotograma, modo, fotograma_viejo, plano]
        PL=[p for p in json.load(open(sys.argv[2])) if p[1]!='copia'];fr=[p[0] for p in PL]
    elif mode=='planos':
        u_,sel=(sys.argv[2].split(':')+[''])[:2];fr=[int((a+(b_-a)*float(u_))*FPS) for i,(a,b_,_) in enumerate(SH) if not sel or i in[int(x) for x in sel.split(',')]]
    else:a,b_,st=map(int,sys.argv[2].split(':'));fr=range(a,b_,st)
    os.makedirs(out,exist_ok=True)
    OTRO=json.load(open(HERE+'/tl_es.json')) if mode=='plan' else None;ARG0=dict(ARG)
    for iq,f in enumerate(fr):
        fp=f'{out}/{f:05d}.jpg'
        if os.path.exists(fp) and mode in('range','plan'):continue
        sc.cycles.seed=f;T0=time.time()
        if mode=='plan' and PL[iq][1]=='alarga':   # sigue el plano viejo mas alla de su corte
            ENV_,W_,AR_=ENV,W,ARG;ENV,W,ARG=OTRO['env'],OTRO['w'],{};a,b_=[(x,y) for x,y,n in OTRO['shots'] if n==PL[iq][3]][0];plano(NOM.get(PL[iq][3],globals().get(PL[iq][3])),(PL[iq][2]+.5)/FPS,a,b_);ENV,W,ARG=ENV_,W_,AR_
        else:frame(f)
        r.filepath=fp+'.tmp.jpg';bpy.ops.render.render(write_still=True);os.rename(fp+'.tmp.jpg',fp);print('T',f,round(time.time()-T0,1),flush=True)
