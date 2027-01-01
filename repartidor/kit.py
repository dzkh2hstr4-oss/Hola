# Modelado: primitivas facetadas, materiales, personaje "Beto" (sin esqueleto: matrices por pieza) 
import bpy,bmesh,math,random
from mathutils import Matrix as M,Vector as V,noise
T=M.Translation
def R(a,ax):return M.Rotation(math.radians(a),4,ax)
def S(x,y=None,z=None):
    y=x if y is None else y;z=x if z is None else z
    return M.Diagonal((x,y,z,1))
MATS={}
def mat(name,col,rough=.6,bump=0,scale=60,var=.0,vscale=3,metal=0,emit=0,stripes=None,sheen=0,coat=0):
    if name in MATS:return MATS[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF');L=nt.links.new
    c=tuple(x**2.2 for x in col)+(1,)
    b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Sheen Weight'].default_value=sheen;b.inputs['Coat Weight'].default_value=coat
    if emit:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=emit
    tc=nt.nodes.new('ShaderNodeTexCoord')
    if stripes or var:
        mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA'
        mx.inputs[6].default_value=c
        if stripes:
            c2,ax,fr=stripes;w=nt.nodes.new('ShaderNodeTexWave');w.bands_direction=ax;w.inputs['Scale'].default_value=fr
            r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.48;r.color_ramp.elements[1].position=.54
            L(tc.outputs['Object'],w.inputs['Vector']);L(w.outputs['Fac'],r.inputs['Fac']);L(r.outputs['Color'],mx.inputs[0])
            mx.inputs[7].default_value=tuple(x**2.2 for x in c2)+(1,)
        else:
            n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=vscale;n.inputs['Detail'].default_value=5
            r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.7
            L(tc.outputs['Object'],n.inputs['Vector']);L(n.outputs['Fac'],r.inputs['Fac']);L(r.outputs['Color'],mx.inputs[0])
            mx.inputs[7].default_value=tuple(x*(1-var) for x in c[:3])+(1,)
        L(mx.outputs[2],b.inputs['Base Color'])
    if bump:
        n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3
        bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.01
        L(tc.outputs['Object'],n.inputs['Vector']);L(n.outputs['Fac'],bp.inputs['Height']);L(bp.outputs['Normal'],b.inputs['Normal'])
    MATS[name]=m;return m
def pulir(rings,n):   # loft suave: más lados y curva entre anillos
    Q=[tuple(q[:3])+((q[3] if len(q)>3 else 0),) for q in rings];out=[Q[0]]
    for i in range(len(Q)-1):
        a,b=Q[i],Q[i+1];p=Q[i-1] if i else a;c=Q[i+2] if i+2<len(Q) else b;m=4 if abs(b[0]-a[0])>.03 else 2
        for j in range(1,m+1):
            t=j/m;v=[]
            for d in range(4):
                if d==0:v.append(a[0]+(b[0]-a[0])*t);continue
                x=.5*(2*a[d]+(b[d]-p[d])*t+(2*p[d]-5*a[d]+4*b[d]-c[d])*t*t+(3*a[d]-p[d]-3*b[d]+c[d])*t**3);lo,hi=min(a[d],b[d]),max(a[d],b[d]);e=(hi-lo)*.15;v.append(max(lo-e,min(hi+e,x)))
            out.append(tuple(v))
    return out
def obj(name,prims,smooth=True):
    """prims: (tipo, matriz, material, params)"""
    bm=bmesh.new();ms=[]
    for k,mx,mt,p in prims:
        b=bmesh.new()
        if k=='box':
            bmesh.ops.create_cube(b,size=1);bmesh.ops.transform(b,matrix=S(*p['s']),verts=b.verts)
            if p.get('b'):bmesh.ops.bevel(b,geom=b.edges[:],offset=p['b'],segments=max(3,p.get('seg',1)),profile=.5,affect='EDGES')
        elif k=='ico':bmesh.ops.create_icosphere(b,subdivisions=min(4,p.get('n',2)+1),radius=p.get('r',1))
        elif k=='uv':bmesh.ops.create_uvsphere(b,u_segments=p.get('u',20),v_segments=p.get('v',12),radius=p.get('r',1))
        elif k=='cyl':
            bmesh.ops.create_cone(b,cap_ends=True,segments=max(20,p.get('n',20)) if p['r']>.008 else 8,radius1=p['r'],radius2=p.get('r2',p['r']),depth=p['h'])
            if p.get('b'):bmesh.ops.bevel(b,geom=[e for e in b.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6],offset=p['b'],segments=3,profile=.5,affect='EDGES')
        elif k=='loft':
            n=p.get('n',8);rings=[];RG=p['rings']
            if n>=6:n=24;RG=pulir(RG,n)
            for q in RG:
                z,rx,ry=q[:3];oy=q[3] if len(q)>3 else 0
                rings.append([b.verts.new((rx*math.cos((i+.5)*math.tau/n),ry*math.sin((i+.5)*math.tau/n)+oy,z)) for i in range(n)])
            for a,c in zip(rings,rings[1:]):
                for i in range(n):b.faces.new((a[i],a[(i+1)%n],c[(i+1)%n],c[i]))
            b.faces.new(rings[0][::-1]);b.faces.new(rings[-1])
        elif k=='hoja':   # hoja curva con nervio
            l_,w_=p['l'],p['w'];vs=[]
            for i in range(9):
                u=i/8;x=w_*math.sin(math.pi*min(1,u*.93+.05))**.8*(1-.25*u);z=l_*u*(1-.18*u);y=-.34*l_*u**2.2;vs.append([b.verts.new((-x,y-x*.35,z)),b.verts.new((0,y,z)),b.verts.new((x,y-x*.35,z))])
            for a,c in zip(vs,vs[1:]):
                for i in(0,1):b.faces.new((a[i],a[i+1],c[i+1],c[i]))
        elif k=='torus':
            n,mn,r,q=max(24,p.get('n',16)),max(10,p.get('m',6)),p['r'],p['q'];arc=p.get('arc',360);cl=arc==360;vs=[]
            for i in range(n if cl else n+1):
                a=math.radians(arc*i/n);vs.append([b.verts.new(((r+q*math.cos(j*math.tau/mn))*math.cos(a),(r+q*math.cos(j*math.tau/mn))*math.sin(a),q*math.sin(j*math.tau/mn))) for j in range(mn)])
            for i in range(n):
                A=vs[i];B=vs[(i+1)%len(vs)]
                for j in range(mn):b.faces.new((A[j],B[j],B[(j+1)%mn],A[(j+1)%mn]))
        if p.get('f'):
            for v in b.verts:v.co=p['f'](v.co)
        bmesh.ops.transform(b,matrix=mx,verts=b.verts)
        if mx.determinant()<0:bmesh.ops.reverse_faces(b,faces=b.faces[:])
        if mt not in ms:ms.append(mt)
        for f in b.faces:f.material_index=ms.index(mt);f.smooth=p.get('smooth',smooth)
        me=bpy.data.meshes.new('t');b.to_mesh(me);b.free();bm.from_mesh(me);bpy.data.meshes.remove(me)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.set_sharp_from_angle(angle=math.radians(38))
    for m in ms:me.materials.append(m)
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=80;dg=bpy.context.evaluated_depsgraph_get();m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);o.modifiers.clear();o.data=m2;return o
def text(s,size,mt,mx,ext=.002,font=None):
    c=bpy.data.curves.new(s,'FONT');c.body=s;c.size=size;c.extrude=ext;c.align_x='CENTER';c.align_y='CENTER'
    if font:c.font=font
    c.materials.append(mt);o=bpy.data.objects.new(s,c);bpy.context.scene.collection.objects.link(o);o.matrix_world=mx;return o
def sh(o,v):
    if o.hide_render==v:o.hide_render=not v
SKIN=lambda:mat('piel',(.98,.70,.52),.50,.05,90,.05,5)
NOSE=lambda:mat('nariz',(.96,.49,.33),.42,.1,90)
HAIR=lambda:mat('pelo',(.36,.15,.08),.6,.25,120,.35,9,sheen=.3)
WH=lambda:mat('ojo',(.97,.96,.92),.12,coat=.6)
def limb(l,r0,r1,m,n=8,mid=1.05):return ('loft',M(),m,dict(n=n,rings=[(-r0*.55,r0*.55,r0*.55),(0,r0,r0),(l*.4,(r0*.6+r1*.4)*mid,(r0*.6+r1*.4)*mid),(l,r1,r1),(l+r1*.5,r1*.55,r1*.55)]))
def ik(a,t,l1,l2,pole):
    d=t-a;L=min(max(d.length,.05),(l1+l2)*.998);n=d.normalized();x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(l1*l1-x*x,0))
    p=(pole-n*pole.dot(n));p=p.normalized() if p.length>1e-5 else V((0,1,0))
    return a+n*x+p*h,a+n*L
def aim(a,b,up):
    z=(b-a).normalized();x=up.cross(z);x=x.normalized() if x.length>1e-4 else V((1,0,0));y=z.cross(x)
    m=M((x,y,z)).transposed().to_4x4();m.translation=a;return m
GEO={}
class Beto:
    U,F,TH,SHN=.29,.27,.40,.40
    def __init__(s,outfit,k=0):
        s.o=outfit;s.P={};rnd=random.Random(5)
        O={'buzo':dict(top=('mostaza',(.93,.63,.13)),sl=1,leg=('pijama',(.20,.42,.50)),shoe=('pantufla',(.80,.34,.36))),
           'repa':dict(top=('campera',(.05,.60,.62)),sl=1,leg=('jean',(.13,.17,.30)),shoe=('zapa',(.93,.92,.88))),
           'calzon':dict(top=('musculosa',(.94,.93,.89)),sl=0,leg=None,shoe=None),
           'bata':dict(top=('bata',(.50,.28,.62)),sl=1,leg=None,shoe=('pantuflaV',(.35,.65,.55))),
           'traje':dict(top=('traje',(.13,.14,.20)),sl=1,leg=('trajep',(.12,.13,.19)),shoe=('negro',(.05,.05,.06))),
           'buzov':dict(top=('verde',(.18,.55,.36)),sl=1,leg=('pijama',(.20,.42,.50)),shoe=('pantufla',(.80,.34,.36)))}[outfit]
        fab=lambda q:mat(q[0],q[1],.88,.28,330,.18,5,sheen=.35)
        top=fab(O['top']);skin=SKIN();leg=fab(O['leg']) if O['leg'] else skin;shoe=mat(*O['shoe'],.8,.4,140) if O['shoe'] else skin
        if outfit in('buzo','buzov'):leg=mat('pijama',(.20,.42,.50),.85,.4,160,stripes=((.80,.86,.84),'X',9))
        white=mat('blanco',(.93,.92,.88),.7);dark=mat('oscuro',(.05,.03,.04),.5);red=mat('rojo',(.80,.10,.10),.7,.25,260);tq=mat('gorra',(.05,.60,.62),.75,.25,260)
        def part(n,pr,key=None):
            key=(key or outfit,n)
            if key in GEO:o=bpy.data.objects.new(n,GEO[key]);bpy.context.scene.collection.objects.link(o)
            else:o=obj(n,pr);GEO[key]=o.data
            s.P[n]=o;return o
        fat=1.1 if outfit=='bata' else 1
        tor=[('loft',M(),top,dict(n=12,rings=[(-.03,.15,.115),(.0,.185,.135),(.05,.19,.14),(.07,.185,.138),(.25,.20*fat,.15*fat),(.42,.215,.14),(.49,.17,.115),(.53,.085,.08)]))]
        if outfit in('buzo','buzov'):
            tor+=[('torus',T((0,.05,.53))@R(18,'X')@S(1,1.1,1.5),top,dict(r=.105,q=.042,n=14)),('box',T((0,-.145,.14))@R(4,'X'),top,dict(s=(.24,.03,.13),b=.012))]
            tor+=[('cyl',T((x,-.158,.40))@R(6,'X'),white,dict(r=.007,h=.15,n=6)) for x in(-.045,.045)]
            tor+=[('loft',M(),top,dict(n=12,rings=[(-.05,.19,.14),(-.045,.197,.147),(.015,.197,.147),(.02,.18,.13)]))]
        if outfit=='repa':
            tor+=[('box',T((0,-.147,.26)),white,dict(s=(.016,.012,.46),b=.003)),('box',T((.105,-.142,.36))@R(-4,'X'),white,dict(s=(.085,.014,.055),b=.006)),('cyl',T((.105,-.15,.36))@R(90,'X'),red,dict(r=.018,h=.01,n=12)),
                  ('torus',T((0,.01,.52))@R(8,'X')@S(1,1,1.7),top,dict(r=.088,q=.026,n=12)),('loft',M(),white,dict(n=12,rings=[(.185,.10,.08),(.19,.2025,.1515),(.225,.2045,.1525),(.23,.1,.08)]))]
        if outfit=='calzon':
            bx=mat('boxer',(.33,.62,.80),.85,.4,150);tor+=[('loft',M(),bx,dict(n=12,rings=[(-.12,.12,.1),(-.11,.188,.14),(.05,.196,.147),(.06,.18,.13)]))]
            tor+=[('ico',T((x,-.148 if abs(x)<.1 else -.125,z))@S(1,.4,1),mat('lunar',(.9,.25,.3),.8),dict(r=.016,n=1)) for x,z in((-.06,0),(.07,.02),(.0,-.05),(.13,-.04),(-.13,-.06))]
            tor+=[('uv',T((x*.15,0,.475))@S(1,1,.8),skin,dict(r=.08,smooth=False,u=10,v=6)) for x in(-1,1)]
        if outfit=='traje':
            tor+=[('box',T((0,-.138,.36))@R(-5,'X'),white,dict(s=(.10,.02,.26),b=.006)),('box',T((0,-.155,.33))@R(-5,'X'),red,dict(s=(.035,.012,.24),b=.006))]
        if outfit=='bata':
            tor+=[('box',T((.03,-.155,.34))@R(18,'Y'),white,dict(s=(.045,.014,.34),b=.006)),('torus',T((0,0,.09))@S(1,.78,1),white,dict(r=.215,q=.018,n=14)),('loft',M(),top,dict(n=12,rings=[(-.42,.26,.20),(-.40,.265,.205),(.05,.20,.15),(.06,.1,.1)]))]
        part('torso',tor)
        part('hip',[('loft',M(),leg if outfit!='calzon' else mat('boxer',(.33,.62,.80),.85),dict(n=10,rings=[(-.13,.07,.07),(-.10,.155,.115),(.0,.18,.13),(.06,.16,.11)]))])
        part('neck',[('loft',M(),skin,dict(n=8,rings=[(0,.07,.07),(.1,.06,.06),(.16,.06,.06)]))],'all')
        sl=top if O['sl'] else skin
        cuff=[('torus',T((0,0,s.F-.03)),top,dict(r=.042,q=.014,n=10))] if O['sl'] else []
        if outfit=='calzon':cuff=[]
        part('ua',[limb(s.U,.068 if O['sl'] else .056,.054 if O['sl'] else .044,sl)]);part('fa',[limb(s.F,.056 if O['sl'] else .045,.043 if O['sl'] else .032,sl)]+cuff)
        s.P['ua2']=s.dup('ua');s.P['fa2']=s.dup('fa')
        def hand(cu,point=False):
            pr=[('box',T((0,0,.045))@S(1,1,1),skin,dict(s=(.078,.036,.085),b=.012))]
            for i in range(4):
                x=-.029+i*.0195;c=8 if point and i==3 else cu
                l=.042;a=T((x,0,.088))@R(c,'X');pr+=[('box',a@T((0,0,l/2)),skin,dict(s=(.0175,.02,l+.008),b=.005)),('box',a@T((0,0,l))@R(c*1.2,'X')@T((0,0,.016)),skin,dict(s=(.016,.018,.036),b=.005))]
            pr+=[('box',T((.046,-.01,.045))@R(38,'Y')@R(20,'X'),skin,dict(s=(.021,.022,.06),b=.006))];return pr
        part('h',hand(38),'all');s.P['h2']=s.dup('h');part('hp',hand(85,True),'all')
        lr=(.088,.064,.066,.05) if O['leg'] else (.072,.05,.054,.036)
        part('th',[limb(s.TH,lr[0],lr[1],leg)]);part('sn',[limb(s.SHN,lr[2],lr[3],leg)]);s.P['th2']=s.dup('th');s.P['sn2']=s.dup('sn')
        ft=[('box',T((0,-.06,-.045)),shoe,dict(s=(.095,.25,.075),b=.028,seg=2))]
        if O['shoe']:ft+=[('box',T((0,-.06,-.075)),white if outfit!='traje' else dark,dict(s=(.10,.26,.022),b=.008))]
        if 'pantufla' in str(O['shoe']):ft+=[('ico',T((0,-.15,.0)),white,dict(r=.03,n=2))]
        part('ft',ft);s.P['ft2']=s.dup('ft')
        # cabeza
        def hf(v):
            z=v.z;j=1-.20*max(0,-z)**1.3;f=V((v.x*.205*j,v.y*.20*(1-.12*max(0,-z)),z*.245));
            q=min(1,max(0,(-v.y-.1)/.5))*min(1,max(0,(-z-.25)/.45));f.y-=.016*q*q*(3-2*q)
            return f
        H=[('ico',M(),skin,dict(n=3,f=hf))]
        H+=[('ico',T((x*.205,.015,-.01))@S(.4,.8,1),skin,dict(r=.055,n=1)) for x in(-1,1)]
        H+=[('ico',T((0,-.232,-.028))@S(1,.95,1.05),NOSE(),dict(r=.052,n=2)),('ico',T((.036,-.208,-.045)),NOSE(),dict(r=.026,n=1)),('ico',T((-.036,-.208,-.045)),NOSE(),dict(r=.026,n=1))]
        pk=mat('peca',(.80,.44,.30),.6)
        H+=[('ico',T((x,-.172-abs(z)*.1+abs(x)*.28-.022,z))@S(1,.4,1),pk,dict(r=.0065,n=1)) for q in(-1,1) for x,z in((q*.105,-.055),(q*.125,-.04),(q*.12,-.07))]
        for q in(-1,1):H+=[('box',T((q*(.022+i*.022),-.214+i*.011+(.006 if i>1 else 0),-.083-i*i*.0035))@R(q*(12+i*13),'Y')@R(q*(8+i*9),'Z'),HAIR(),dict(s=(.036,.032,.036-.005*i),b=.011)) for i in range(4)]
        curls=[]
        for i in range(150):
            z=1-2*(i+.5)/150;a=i*2.39996;r=math.sqrt(1-z*z);d=V((r*math.cos(a),r*math.sin(a),z))
            lim=.64 if d.y<-.35 else(.05 if d.y<.1 else -.45)
            if z<lim:continue
            p=V((d.x*.215,d.y*.212+.012,d.z*.255));rr=.05+rnd.random()*.018
            if z>.55:p*=1.07;rr*=1.15
            curls.append((z,d.y,('ico',T(p)@R(rnd.random()*360,'Z')@R(rnd.random()*360,'X'),HAIR(),dict(r=rr,n=2 if rnd.random()<.5 else 1))))
        part('head',H,'all');part('hair',[c for _,_,c in curls],'all');part('hairc',[c for z,y,c in curls if z<.36 and y>-.3],'all')
        cap=[('ico',T((0,.012,.112))@S(1,1.03,.85),tq,dict(n=3,f=lambda v:V((v.x*.232,v.y*.228,max(v.z,0)*.235))))]
        cap+=[('box',T((0,-.275,.119))@R(9,'X'),tq,dict(s=(.25,.19,.016),b=.007,f=lambda v:V((v.x*(1-.35*max(0,(-v.y-.02)/.1)),v.y,v.z-abs(v.x)**2*1.6)))),('cyl',T((0,-.226,.20))@R(68,'X'),white,dict(r=.05,h=.014,n=20)),('ico',T((0,.01,.30)),white,dict(r=.018,n=1))]
        cap+=[('loft',T((0,-.233,.201))@R(68,'X')@R(90,'Z'),mat('queso',(.97,.72,.20),.5),dict(n=3,rings=[(-.008,.03,.03),(.012,.03,.03)]))]
        part('cap',cap,'all')
        ir=mat('iris',(.13,.42,.40),.15,coat=.8)
        part('eye',[('uv',S(.052),WH(),dict(u=36,v=24,smooth=True)),('uv',T((0,-.0345,0))@S(.0265,.0195,.0265),ir,dict(u=32,v=24,smooth=True)),('uv',T((0,-.0435,0))@S(.0165,.0125,.0165),mat('pupila',(.01,.01,.015),.08,coat=1),dict(u=32,v=20,smooth=True)),('uv',T((.012,-.056,.014)),mat('brillo',(1,1,1),.1,emit=1.6),dict(r=.0048,u=8,v=6,smooth=True))],'all');s.P['eye2']=s.dup('eye')
        lid=lambda v:V((v.x,v.y,max(v.z,0)))*.0575
        part('lid',[('uv',M(),mat('parpado',(.86,.55,.42),.55),dict(u=18,v=12,f=lid,smooth=True))],'all');s.P['lid2']=s.dup('lid');s.P['lod']=s.dup('lid');s.P['lod2']=s.dup('lid')
        part('brow',[('box',T((x,abs(x)*.25,-abs(x)*.28)),HAIR(),dict(s=(.030,.026,.026),b=.008)) for x in(-.04,-.02,0,.02,.04)],'all');s.P['brow2']=s.dup('brow')
        part('mouth',[('uv',M(),mat('boca',(.25,.03,.05),.4),dict(u=18,v=10,smooth=True)),('torus',R(90,'X')@S(1,1,.9),mat('labio',(.80,.40,.34),.5),dict(r=1,q=.13,n=18,m=6)),],'all')
        part('teeth',[('box',M(),WH(),dict(s=(1.25,.5,.42),b=.1)),],'all')
        part('salsa',[('ico',T((x,-.184+abs(x)*.42+(-.125-z)*.25,z))@S(1.5,.28,1),mat('salsa',(.93,.30,.08),.25,coat=.6),dict(r=r,n=2)) for x,z,r in((.075,-.125,.02),(.06,-.155,.013),(-.07,-.14,.017),(.09,-.10,.010))],'all')
        s.hide()
    def dup(s,n):o=bpy.data.objects.new(n+'2',s.P[n].data);bpy.context.scene.collection.objects.link(o);return o
    def hide(s):
        for o in s.P.values():sh(o,False)
    def pose(s,pos,yaw,h=.83,lean=0,side=0,twist=0,head=(0,0,0),hL=(.28,-.06,.72),hR=(-.28,-.06,.72),fL=(.10,0,.08),fR=(-.10,0,.08),fpL=0,fpR=0,mouth=0,smile=0,lid=.22,low=0,brow=0,browh=0,gaze=(0,0),cap=False,salsa=False,point=False,world=False,wob=0,scale=1,knee=(0,-1,.1),elb=(0,.6,-.6),handrot=(0,0),torsoz=0):
        root=T(pos)@R(yaw,'Z')@S(scale);P=s.P
        for k,o in P.items():sh(o,True)
        sh(P['cap'],cap);sh(P['hair'],not cap);sh(P['hairc'],cap);sh(P['salsa'],salsa);sh(P['hp'],point);sh(P['h2'],not point)
        pel=T((0,0,h))@R(side,'Y')@R(lean,'X');tor=pel@T((0,0,.02+torsoz))@R(twist,'Z')
        P['hip'].matrix_world=root@T((0,0,h));P['torso'].matrix_world=root@tor
        nk=tor@T((0,0,.48));P['neck'].matrix_world=root@nk
        hd=nk@R(-lean*.7,'X')@T((0,-.015,.32))@T((0,0,-.2))@R(head[0],'Z')@R(head[1],'X')@R(head[2],'Y')@T((0,0,.2));H=root@hd;s.H=H
        for k in('head','hair','hairc','cap','salsa'):P[k].matrix_world=H
        for q,e,l,lo,b in((1,'eye','lid','lod','brow'),(-1,'eye2','lid2','lod2','brow2')):
            c=H@T((q*.073,-.150,.045));P[e].matrix_world=c@R(gaze[0],'Z')@R(-gaze[1],'X')
            P[l].matrix_world=c@R(62-min(max(lid,0),1)*118,'X')@R(180,'Z') if 0 else c@R(-8+min(max(lid,0),1)*98-70,'X')
            P[lo].matrix_world=c@R(70-low*60,'X')@S(1,1,-1)
            P[b].matrix_world=H@T((q*.078,-.197,.118+browh-(.022 if cap else 0)))@R(q*brow,'Y')@R(q*14,'Z')
        mw=.046+.012*smile-.010*min(mouth,1)*(1-smile);mh=.007+.044*mouth
        mc=H@T((0,-.196+.02*mouth,-.128-.022*mouth))@R(-10,'X');P['mouth'].matrix_world=mc@S(mw,.022,mh);P['teeth'].matrix_world=mc@T((0,-.012,mh*.55))@S(mw*.85,.014,min(mh,.02));sh(P['teeth'],mouth>.12)
        for q,t,a,f,hn in((1,hL,'ua','fa','h'),(-1,hR,'ua2','fa2','hp' if point else 'h2')):
            sho=root@tor@V((q*.205,0,.435));tg=V(t) if world else root@V(t);el=(root.to_3x3()@V((q*.5,elb[1],elb[2])))
            sc=scale;m,e=ik(sho,tg,s.U*sc,s.F*sc,el);ax=(root.to_3x3()@V((q,0,0)))
            fw=(root.to_3x3()@V((0,-1,0)))
            P[a].matrix_world=aim(sho,m,fw)@S(sc);P[f].matrix_world=aim(m,e,fw)@S(sc)
            hm=aim(m,e,fw);hm.translation=e;P[hn].matrix_world=hm@R(handrot[0 if q>0 else 1],'Z')@S(sc*(1 if q<0 else -1),sc,sc)
            setattr(s,'HL' if q>0 else 'HR',hm)
        for q,t,a,f,ft,fp in((1,fL,'th','sn','ft',fpL),(-1,fR,'th2','sn2','ft2',fpR)):
            hp=root@V((q*.095,0,h-.05));tg=root@V(t);m,e=ik(hp,tg,s.TH*scale,s.SHN*scale,root.to_3x3()@V(knee))
            fw=root.to_3x3()@V((0,-1,0));P[a].matrix_world=aim(hp,m,fw)@S(scale);P[f].matrix_world=aim(m,e,fw)@S(scale)
            P[ft].matrix_world=T(e)@R(yaw+q*6,'Z')@R(fp,'X')@S(scale)
