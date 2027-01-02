from film import *
MX,MY=.35,-1.0
import film
t=lambda:st.t
def w(i,k): return WD[i][k]['s']
# ============ 1. el like
def s1():
    SET('A','A','P','ph');lampA(.8,10);act('P',**Phold(lidlow=.35,look=(0,-.5)))
    c=V((-1.2,1.76,.73));CAM(c+V((.06,-.38,.03)),(-1.02,.35,1.18),c,(-1.02,1.8,.92),40,31,(-6,0),'c',1.2,foc=c)
def s2():
    SET('A','P','ph');lampA(.5,20);act('P',**Phold(pz=1.3,lidlow=.3-.3*sm(st.u),look=(0,-.45),brow=-.2,head=(.1,0,0)))
    CAM((BX+.18,.28,1.62),(BX-.35,-1.5,1.75),(BX,1.4,1.72),(BX,1.4,1.45),38,30,(5,-2),foc=(BX,1.25,1.72))
def pov(y=1.5,**k):
    b=Phold(y,**k);act('P',**b);show(P.neck,False);show(P.ring,False);show(P.tail,False);front(A);A.scr.data.energy=9;A.scr.location=(BX-.15,1.75,2.05);A.key.data.energy=130
def s3():
    SET('A','P','ph');pov(look=(0,0));screen(ui.profile(st.s))
    CAM((BX+.05,1.56,1.64),(BX-.01,1.39,1.55),(BX,1.02,1.46),(BX,1.02,1.45),30,30,(4,-2),fs=3)
def s4():
    SET('A','P','ph');lampA(1,12);act('P',**Phold(lidlow=.35,look=(.1,-.5),browin=-.3,brow=.6,head=(.12,0,.1)))
    CAM((BX+1.1,1.0,1.75),(BX+1.9,-.9,2.0),(BX-.05,1.3,1.62),(BX-.1,1.3,1.35),34,28,(-5,2),foc=(BX,1.3,1.65))
def s5():
    SET('A','P','ph');z=sm(st.s,.0,.25);pov();screen(ui.feed(0))
    CAM((BX-.1,1.6,1.62),(BX+.02,1.38,1.52),(BX,1.02,1.47),(BX,1.02,1.49),30,31,(-4,2),fs=3)
def s6():
    SET('A','P','ph');q=sm(st.s,.02,.38);r=sm(st.s,.3,.55);pov(tap=scr(290,640-380*q+620*r)+V((0,.05*r,0)));screen(ui.feed(q))
    CAM((BX+.08,1.37,1.5),(BX-.05,1.5,1.6),(BX,1.02,1.49),(BX,1.02,1.47),30,30,(3,-3),fs=3)
def s7():
    q=back(st.s,.35,.6);SET('A','P','ph');lampA(.5,26);act('P',**Phold(pz=1.25,lidlow=.6*(1-q),eyek=1+.17*q,brow=-.3+1.5*q,look=(0,-.35),head=(.2-.2*q,0,0),mouth=.3*q,pupil=1-.35*q))
    CAM((BX-.15,.2,1.66),(BX+.05,.55 if 0 else .42,1.72),(BX,1.4,1.72),(BX,1.4,1.76),42,46,(-3,3),foc=(BX,1.25,1.72))
def s8():
    SET('A','P','ph');pov();[show(x,False) for x in (P.arms[1][0],P.arms[1][1],P.arms[1][2].root)];screen(ui.feed(1,date_hl=sm(st.s,.15,.35)))
    c=scr(110,668);CAM((BX,1.42,1.56),(BX-.01,1.24,1.44),(BX,1.02,1.46),tuple(c+V((.0,0,.03))),30,32,(0,-7),'out',fs=4)
def s9():
    SET('A','P','ph');q=sm(st.u,.05,.95);tr=.006*shk(t(),45);c=scr(50,566);pov(tap=c+V((tr,.11*(1-q)+.012,.03*(1-q)+tr)));screen(ui.feed(1))
    CAM((BX+.28,1.3,1.5),(BX+.2,1.17,1.45),tuple(c+V((0,.05,.01))),tuple(c),34,36,(8,2),fs=4)
def s10():
    SET('A','P','ph');x=st.s-.05;pov(tap=scr(50,566)+V((0,.05*sm(x,.2,.5)+.008,0)));screen(ui.feed(1,x>0,math.exp(-x*5)*math.cos(x*16) if x>0 else 0,back(x,.05,.3)*(1-sm(x,.85,1.05))))
    CAM((BX-.02,1.24,1.5),(BX+.1,1.66,1.68),(BX,1.02,1.48),(BX,1.02,1.45),30,28,(-5,5),'out',fs=4,shake=.006*math.exp(-st.s*4))
def s11():
    SET('A','P','ph');lampA(.6,34);j=.02*shk(t(),40);b=Phold(pz=1.2,eyek=1.22,brow=1.6,pupil=.55,look=(0,-.2),mouth=.55,head=(-.1,0,.28*math.sin(t()*19)))
    act('P',**b);CAM((BX,.5,1.72),(BX+.1,-1.6,1.9),(BX,1.4,1.72),(BX,1.3,1.5),30,24,(0,10),'out',foc=(BX,1.25,1.72),shake=.012)
def s12():
    SET('A','P','ph');x=st.s-.3;pov(tap=scr(50,566)+V((0,.008+.06*abs(x)*1.2,0)));screen(ui.feed(1,x<0,0 if x<0 else .4*math.exp(-x*7)))
    CAM((BX-.1,1.3,1.44),(BX+.02,1.5,1.6),tuple(scr(80,540)),(BX,1.02,1.46),33,29,(6,-3),fs=4)
def s13():
    SET('A','P','ph');lampA(.9,14);q=sm(st.u,.1,.5);act('P',**Phold(pz=1.22,lidlow=.7*q,brow=-.5*q,head=(-.18*q,0,.1),spine=(-.12-.12*q,0,0),mouth=.25*(1-q)))
    CAM((BX-1.0,.5,1.7),(BX-1.3,-.6,1.95),(BX,1.4,1.7),(BX,1.4,1.5),36,32,(-4,3),foc=(BX,1.25,1.72))
def s14():
    SET('R','ph','E');st.amb=.6;act('E',**Esleep());doors(0,0);rlight(90,16);on=sm(st.s,.35,.55);nphone()
    screen(ui.lock(on) if st.s>.3 else ui.Image.new('RGB',(ui.W,ui.H),'#07070c'))
    buzz=.004*shk(t(),90)*(.3<st.s<1.1);ph.root.location.x+=buzz;c=V((-.3,1.8,.66))
    CAM(c+V((.0,-.3,.62)),c+V((-.05,-.62,1.0)),c+V((0,.02,0)),c+V((.12,.05,0)),34,32,(-8,4),'c',2.2)
# ============ 2. infiltracion
def s15():
    SET('A','P');lampA(1.3,0);A.key.data.energy=170;q=back(st.s,.05,.45)
    act('P',loc=(.9,.2,0),rot=(0,0,-.1),lh=(-.33,-.06,-.27),rh=(.33,-.06,-.27),elbow=(0,.3,0),lcurl=.9,rcurl=.9,head=(-.06,0,.15),brow=-.6*q,browin=.7*q,lidlow=.25*q,spine=(-.05,0,0))
    CAM((.5,-.9,.55),(1.3,-2.3,.85),(.9,.2,1.35),(.9,.2,1.15),30,27,(6,-4),foc=(.9,0,1.6))
def s16():
    SET('A','P');masked(True);show(P.curl,st.s<.27);lampA(1.3,0);A.key.data.energy=170;q=sm(st.s,.05,.62);z=.62*(1-q)
    P.mask.location=(0,.008,z);hy=.84-.0+z*.9
    act('P',loc=(.9,.2,0),lh=(-.24,-.03,min(.36+z*.5,.44)),rh=(.24,-.03,min(.36+z*.5,.44)),lcurl=.7,rcurl=.7,blink=1 if .3<st.s<.66 else 0,brow=-.5,browin=.8*sm(st.s,.7,.9),lidlow=.35*sm(st.s,.7,.9),elbow=(0,.1,0))
    st.pm=True;CAM((.9,-1.25,1.95),(.9,-.95,1.7),(.9,.1,1.85),(.9,.1,1.72),34,42,(-3,2),foc=(.9,0,1.75))
def climb(z,**k):
    c=t()*7;a=math.sin(c);b=math.cos(c)
    d=dict(loc=(.25,-.52,z-1.0),rot=(0,0,math.pi),hips=(.02*a,.02,0),spine=(.08,.08*a,0),head=(-.45,0,.15*a),lh=(-.24,-.3,.34+.13*a),rh=(.24,-.3,.34-.13*a),lcurl=.6,rcurl=.6,lf=(-.17,-.24,.28+.16*b),rf=(.17,-.24,.28-.16*b),knee=(0,-1,.2),lfr=(-.9,0,0),rfr=(-.9,0,0));d.update(k);return d
def s17():
    SET('A','P');P.mask.location=(0,.008,0);lampA(1.3,0);A.key.data.energy=170
    act('P',loc=(.9,.2,0),lh=(-.1,-.32,.05),rh=(.1,-.32,.05),lcurl=.8+.2*math.sin(t()*12),rcurl=.8,browin=1,lidlow=.35,head=(.12,0,-.2+.4*sm(st.u)))
    CAM((.55,-.75,1.45),(1.5,-1.5,1.35),(.9,.1,1.68),(.9,.1,1.5),36,32,(8,-5),foc=(.9,0,1.7))
def s18():
    SET('B','P');act('P',**climb(1.5+st.s*.75));z=1.9+st.s*.6;q=1-math.exp(-st.s*9)
    CAM((2.2,-4.2,.2+1.2*q),(1.4,-5.4,2.0),(.3,0,-3+5.2*q),(.1,0,3.3),27,25,(-10,3),foc=(.3,-.4,z))
def s19():
    SET('B','P');act('P',**climb(2.45+st.s*.7,head=(-.75,0,.2)));z=3.2+st.s*.7
    CAM((-.15,-.95,WZ+.75),(-.55,-1.7,WZ+1.5),(.25,-.5,z-.2),(.25,-.6,z-1.2),30,26,(12,-6),foc=(.25,-.5,z+.1))
def Pwin(x,**k): d=dict(loc=(-1.65,2.75,-.0),lh=(-.3,-.3,-.13),rh=(.3,-.3,-.13),lcurl=.5,rcurl=.5);d['loc']=(-1.65,2.78,-1.15+x*1.0);d.update(k);return d
def s20():
    SET('R','P');doors(0,0);q=back(st.s,.1,.55,1.2);rlight(150,34)
    act('P',**Pwin(q,look=(math.sin(t()*7),0),lidlow=.2,head=(0,0,.3*math.sin(t()*3.5)),lh=(-.3,-.42,-.18+.25*(1-q)),rh=(.3,-.42,-.18+.25*(1-q))))
    CAM((-1.45,.9,1.45),(-.9,-.6,1.6),(-1.65,2.5,1.5),(-1.5,2.5,1.45),34,29,(-5,4),foc=(-1.65,2.5,1.6))
def s21():
    SET('R','P','E');doors(0,0);rlight(150,34);act('E',**Esleep());s=t()*6.5;q=st.u;x=-1.6+.75*q;a=math.sin(s)
    act('P',loc=(x,.55,0),rot=(0,0,D(75)),hrot=(.3,0,0),hips=(0,.08,-.13+.03*abs(a)),lf=(-.1,-.26*a,.07+.16*max(0,math.cos(s))),rf=(.1,.26*a,.07+.16*max(0,-math.cos(s))),lh=(-.3,-.34,.1),rh=(.3,-.34,.1),lhr=(-.4,0,0),rhr=(-.4,0,0),lcurl=.7,rcurl=.7,head=(-.1,0,.1),browin=.4,look=(.3,0),lidlow=.15)
    CAM((-.9,-1.6,.6),(.2,-2.9,1.3),(x,.5,1.1),(-.4,.7,1.05),27,26,(5,-3),foc=(x,.4,1.4))
def s22():
    SET('R','E');rlight(110,26);act('E',**Esleep());CAM((EBX-.3,1.3,1.75),(EBX-.9,.2,2.4),(EBX,1.95,1.05),(EBX-.1,1.6,.95),38,32,(14,2),foc=(EBX,1.75,1.15))
def s23():
    SET('R','P','ph','E');rlight(110,22);act('E',**Esleep());nphone();screen(ui.lock(1));c=V((-.3,1.84,.66));q=sm(st.u,0,.9)
    b=dict(loc=(-1.25,1.35,0),rot=(0,0,D(100)),hrot=(.55,0,0),hips=(0,.1,-.12),head=(-.1,0,0),lidlow=.1,brow=.4);tip=V(mix((-.85,1.6,1.0),(-.42,1.8,.8),q))+V((0,0,.006*shk(t(),30)))
    b['lh']=chest(P,b,tip);b['lhr']=dirE(tuple(chest(P,b,tip+V((.5,.1,-.42)))[i]-b['lh'][i] for i in range(3)),(0,0,-1));b['lcurl']=.18+.1*math.sin(t()*9);b['rh']=(.3,-.2,-.15)
    act('P',**b);CAM((.1,.85,1.25),(.35,.5,1.45),(-.5,1.7,.85),(-.65,1.55,1.05),32,30,(-6,3),foc=tip if 0 else (-.42,1.8,.75))
# ============ 3. complice
def s24():
    SET('R','C','E');rlight(170,34);act('E',**Esleep());q=back(st.s,.1,.6,1.1);act('C',**Ccrawl(-.65+1.65*q,head=(-1.32+.5*(1-q),0,0),brow=.5))
    CAM((.3,-2.1,.2),(.55,-2.5,.32),(.75,-.4,.4),(.75,-.5,.5),34,29,(7,-3),foc=(.75,-.9,.5))
def s25():
    SET('R','C','E','P');rlight(190,34);act('E',**Esleep());act('C',**Ccrawl(1,look=(-.6,.4),head=(-1.35,0,-.25)));q=sm(st.s,0,.14)*(1-sm(st.s,.2,.42))
    act('P',**Pcr(loc=(-.45,-.6,.28*q),hrot=(.1-.25*q,0,0),lh=(-.48,-.1,.28),rh=(.48,-.1,.28),lcurl=.05,rcurl=.05,spread=1,eyek=1.2,brow=1.6,pupil=.6,mouth=.55*(1-sm(st.s,.5,.9)),head=(-.05,0,0),hips=(0,.05,-.03),lf=(-.13,0,.07+.1*q),rf=(.13,0,.07+.1*q)))
    CAM((.5,-2.8,1.0),(.7,-3.9,1.5),(.1,-.3,.95),(.2,-.1,1.0),29,26,(-6,4),'out',foc=(0,-.7,1),shake=.02*math.exp(-st.s*5))
def s26():
    SET('R','P','C');rlight(190,34);act('C',**Ccrawl());act('P',**Pcr(hrot=(.5,0,0),brow=.9,eyek=1.08,rh=(.1,-.34,.02),lh=(-.12,-.34,.02),lhr=PALML,rhr=PALMR))
    CAM((.72,-.95,.62),(1.0,-1.15,.55),(-.05,-.68,1.6),(-.02,-.66,1.52),36,31,(-8,3),foc=(.1,-.75,1.55))
def Cst(k,**q): return act('C',**Ccrawl(1,**q))
def s27():
    SET('R','C','E');rlight(190,34);act('E',**Esleep());act('C',**Ccrawl(1,head=(-1.45,0,-.2),look=(-.5,.7),brow=.6,lidlow=.3,rh=(.34,-.42,.28),rhr=dirE((.25*math.sin(t()*11),1,.2),(0,0,-1)),rcurl=.05,spread=.6))
    CAM((.2,-1.75,1.35),(.0,-2.1,1.7),(.75,-.95,.5),(.75,-.85,.45),38,32,(9,-2),foc=(.75,-1.0,.55))
def s28():
    SET('R','C');rlight(190,34);act('C',**Ccrawl(1,head=(-1.36,0,.1+.15*math.sin(t()*4)),look=(-.6,.3),lidlow=.35,brow=.3))
    CAM((.45,-2.0,.35),(.95,-1.75,.5),(.75,-.95,.5),(.75,-.95,.52),40,40,(-5,5),foc=(.75,-1.05,.55))
def s29():
    SET('R','P','C');rlight(190,34);act('C',**Ccrawl());act('P',**Pcr(hrot=(.35,0,0),brow=1,eyek=1.08,lh=(-.05,-.35,.0),rh=(.15,-.36,.05),lcurl=.1,rcurl=.8,rpoint=1,rhr=(-.9,.5,0)))
    CAM((1.2,-1.5,1.3),(1.5,-2.1,1.45),(-.05,-.6,1.5),(-.05,-.6,1.35),38,33,(5,-3),foc=(.0,-.7,1.6))
def insert(kind,liked):
    SET('A','P','ph');pov();front(A);screen(ui.feed(kind,liked))
def s30():
    insert(1,True);CAM((BX-.08,1.3,1.5),(BX+.1,1.62,1.66),(BX,1.02,1.5),(BX,1.02,1.46),32,29,(-7,4),fs=4)
def s31():
    SET('R','C');rlight(190,34);act('C',**Ccrawl(1,head=(-1.5,0,.25),look=(-.3,.2),lidlow=.55,brow=.2,browin=-.4,mouth=.1));CAM((1.35,-1.95,.6),(.9,-2.15,.7),(.75,-.95,.52),(.75,-.95,.52),40,38,(6,-4),foc=(.75,-1.05,.55))
def s32():
    insert(2,False);screen(ui.cop(True,0) if 0 else ui.feed(2));CAM((BX+.1,1.52,1.6),(BX-.02,1.33,1.52),(BX,1.02,1.48),(BX,1.02,1.5),30,33,(5,-4),fs=4)
def s33():
    SET('R','C','E');rlight(200,34);act('E',**Esleep());act('C',**Ccrawl(1,head=(-1.52,0,-.05),lidlow=.5,brow=.7,rh=(.05,-.3,.3),rhr=(-2.2,0,0),look=(-.4,.5)));CAM((.6,-1.75,.6),(.2,-3.0,1.2),(.75,-.95,.55),(.75,-.4,.7),38,30,(-4,4),'c',foc=(.75,-1.05,.55))
def s34():
    SET('R','P');rlight(190,34);act('P',**Pcr(hrot=(.12,0,0),browin=.9,lidlow=.4,brow=.2,head=(.15,0,.22*math.sin(t()*6)),lh=(-.1,-.33,-.05),rh=(.1,-.33,.02)));CAM((.95,-1.1,1.15),(1.35,-1.6,1.1),(-.1,-.6,1.68),(-.1,-.6,1.55),38,34,(-7,3),foc=(-.05,-.65,1.7))
def s35():
    SET('R','P','C','E');rlight(190,34);act('E',**Esleep());act('C',**Ccrawl(1,look=(-.5,.6)));act('P',**Pcr(hrot=(.1,0,0),lh=(-.05,-.3,.36),lhr=(-2.6,0,-.2),lcurl=.5,blink=1,head=(.35,0,.2*math.sin(t()*5)),rh=(.33,0,-.25)));CAM((.9,-2.5,1.5),(1.3,-3.2,1.9),(.1,-.5,1.1),(.2,-.3,.95),30,27,(3,-3),foc=(0,-.7,1.3))
def s36():
    SET('R','C');rlight(190,34);act('C',**Ccrawl(1,head=(-1.4,0,0),lidlow=.5,look=(0,0),brow=-.3));CAM((.7,-2.15,.5),(.75,-1.8,.52),(.75,-.95,.52),(.75,-.95,.54),42,46,(0,0),'lin',foc=(.75,-1.05,.55),jit=.002)
def s37():
    SET('R','P','C','E');rlight(200,34);act('E',**Esleep());act('C',**Ccrawl(1,look=(0,0),lidlow=.5,head=(-1.4,0,0)));act('P',**Pcr(hrot=(.05,0,0),look=(.5,0),lidlow=.5,rot=(0,0,D(20)),lh=(-.33,0,-.3),rh=(.33,0,-.3),lcurl=.2,rcurl=.2));CAM((.4,-2.6,.8),(.3,-4.6,2.2),(.4,-.3,.85),(.3,.6,1.0),29,25,(0,0),foc=(.4,-.7,.8))
# ============ 4. despertar
def s38():
    SET('R','E');rlight(230,40);q=back(st.s,.0,.3,1.6);act('E',**Esit(spine=(1-0 and -1.3*(1-q),0,0),eyek=1.1+.1*q,brow=1.3,pupil=.7,look=(.8*math.sin(t()*6),0),lh=(-.12,-.3,-.1),rh=(.12,-.3,-.1)))
    CAM((EBX,.35,1.65),(EBX-.5,-1.3,1.95),(EBX,1.5,1.55),(EBX,1.5,1.45),36,31,(-6,3),'out',foc=(EBX,1.35,1.75))
def s39():
    SET('R','E');rlight(230,40);act('E',**Esit(blink=0,head=(0,0,mix(.1,-.75,back(st.s,.1,.35))),look=(-.7,0),brow=.9,eyek=1.08,pupil=.75,lh=(-.14,-.32,.0),rh=(.14,-.32,.0)))
    CAM((EBX-.9,.4,1.75),(EBX-.55,.62,1.72),(EBX,1.45,1.72),(EBX,1.45,1.74),36,38,(4,-4),foc=(EBX,1.35,1.75))
def s40():
    SET('R','E','P','C');rlight(210,40);q=back(st.s,.15,.4);act('E',**Esit(loc=(EBX,1.45,0),head=(0,0,mix(-.6,.75,q)),look=(.7*q,0),brow=.9,eyek=1.08,pupil=.75))
    # the two intruders frozen behind, arms like coat racks
    act('P',loc=(-2.1,1.55,0),rot=(0,0,.25),lh=(-.44,0,.28),rh=(.44,0,.28),lhr=(0,2.6,0),rhr=(0,-2.6,0),lcurl=.05,rcurl=.05,spread=1,eyek=1.15,pupil=.6,blink=0,look=(.6,0),rf=(.12,.1,.42))
    act('C',loc=(-1.2,1.75,0),rot=(0,0,-.1),lh=(-.4,-.1,-.1),rh=(.2,0,.42),lhr=(-1.5,0,1),rhr=(0,-2.8,0),eyek=1.12,pupil=.6,blink=0,look=(.7,0))
    CAM((1.9,-.3,1.6),(1.0,-1.7,1.6),(-.2,1.5,1.6),(-.45,1.6,1.35),27,23,(-3,3),foc=(-.4,1.6,1.6))
def s41():
    SET('R','E','ph');rlight(200,36);b=Esit(look=(0,-.4),brow=.6);pp=V((EBX,1.0,1.5));phone(pp,(-.25,0,math.pi));grip(E,b,pp,(-.25,0,math.pi),'l');d=V((-.25,-.75,.35)).normalized();k=abs(math.sin(t()*11))
    taps(E,b,pp+V((-.02,.02+.05*k,.0)));act('E',**b);show(E.neck,False);front(R);screen(ui.call(st.s))
    CAM((EBX+.1,1.35,1.58),(EBX-.06,1.62,1.68),(EBX,1.0,1.5),(EBX,1.0,1.47),30,29,(5,-5),fs=3)
def Ecall(**k):
    b=Esit(lh=(-.1,-.3,-.1),brow=1,eyek=1.07,pupil=.75);pp=V((EBX+.3,1.42,1.72));phone(pp,(.1,.25,R90+.2));b['rh']=chest(E,b,(EBX+.385,1.36,1.52));b['rhr']=dirE((-.1,.2,1),(-1,0,0));b['rcurl']=.06;b.update(k);return b
def s42():
    SET('R','E','ph');rlight(220,40);act('E',**Ecall(look=(.7*math.sin(t()*5),0)));CAM((EBX-.3,.2,1.6),(EBX-.1,.0,1.66),(EBX+.05,1.4,1.7),(EBX+.05,1.4,1.66),40,37,(-5,2),foc=(EBX,1.25,1.75))
def s43():
    SET('R','E','ph','P','C');rlight(210,40);act('E',**Ecall(head=(0,0,-.4),look=(-.6,0)));q=sm(st.u,.15,.75);doors(1.7*(1-q)+.0,1.7*(1-q))
    act('P',loc=(2.2,1.97,.12),rot=(0,0,0),lh=(-.1,-.2,-.1),rh=(.1,-.2,-.1),eyek=1.15,pupil=.6,brow=1);act('C',loc=(2.68,1.95,.12),lh=(-.1,-.2,0),rh=(.1,-.2,0),brow=1,pupil=.7)
    CAM((.5,-.4,1.5),(.9,-2.9,1.9),(1.2,1.5,1.5),(1.6,1.4,1.3),30,26,(3,-3),foc=(1.8,1.4,1.5))
# ============ 5. armario
def duo(pk={},ck={}):
    p=dict(loc=(-.36,.05,0),rot=(0,0,.16),lh=(-.16,-.28,-.05),rh=(.1,-.28,-.02),hips=(0,0,.0),brow=1.1,eyek=1.08,pupil=.7);p.update(pk);p['loc']=(p['loc'][0]+.004*shk(t(),38),)+p['loc'][1:]
    c=dict(loc=(.42,.1,0),rot=(0,0,-.16),lh=(-.12,-.3,-.05),rh=(.14,-.3,-.05),brow=1,eyek=1.06,pupil=.75);c.update(ck);c['loc']=(c['loc'][0]+.003*shk(t(),33),)+c['loc'][1:]
    act('P',**p);act('C',**c)
def wl(k=75,r=60,s=28): W.key.data.energy=k;W.rim.data.energy=r;W.slit.data.energy=s
def s44():
    SET('R','E');rlight(150,30);act('E',**Esit(look=(.6,0)));doors(.05+.03*shk(t(),25)*(st.s<.6),.05);CAM((1.7,-1.6,1.3),(2.2,-.3,1.5),(2.45,1.5,1.4),(2.45,1.5,1.5),29,33,(-6,4),foc=(2.45,1.45,1.5))
def s45():
    SET('W','P','C');wl();duo();CAM((0,-1.6,1.6),(.15,-3.0,1.45),(0,0,1.45),(0,0,1.25),34,30,(-4,3),foc=(0,-.15,1.5))
def s46():
    SET('W','P','C');wl(70,60,45);duo(dict(look=(.8*math.sin(t()*7),0),mouth=.12));CAM((-.05,-1.15,1.6),(-.55,-1.35,1.7),(-.34,0,1.72),(-.3,0,1.72),40,37,(6,-3),foc=(-.36,-.1,1.72))
def s47():
    SET('W','P','C');wl(70,60,45);duo({},dict(look=(.7*math.sin(t()*6+2),.2),head=(0,0,.15),mouth=.15));[(show(s,True),setattr(s,'location',V((x,-.19,.43-.12*((t()*.8+k*.33)%1))))) for k,(s,x) in enumerate(zip(sweat,(-.12,.1,.14)))]
    CAM((.75,-1.25,1.25),(.45,-1.5,1.4),(.42,0,1.52),(.38,0,1.5),40,35,(-6,4),foc=(.42,-.1,1.55))
def s48():
    SET('W','P','C');wl();duo(dict(head=(.15,0,.3),lidlow=.4,look=(.6,-.1)),dict(head=(0,0,-.55),look=(-.6,.2),brow=.4,eyek=1));CAM((-.35,-1.5,1.85),(.1,-1.9,1.75),(.1,0,1.55),(.1,0,1.5),36,32,(5,-2),foc=(.35,-.1,1.55))
def tears(on=True):
    [(show(s,on),setattr(s,'location',V((.1*k,-.222,.27-.1*((t()*.9+.5*i)%1))))) for i,(s,k) in enumerate(zip(tear,(-1,1)))]
def claw(q,**k):
    """monster lurks behind; its left (viewer-left) paw rests on P's shoulder"""
    o=V((-.16,.92,.28));h=V(mix((-.86,.5,1.85),(-.64,.24,1.5),q));M.pose(loc=o,lh=tuple(h-o),lhr=dirE(mix((.1,-.7,.7),(.12,-.9,-.42),q),(0,-.3,-1)),rh=(.5,-.3,.3),curl=.05+.3*q,**k)
def s49():
    SET('W','P','C');tears();wl(75,60,45);duo(dict(lidlow=.3,browin=-.9,brow=.8,head=(.05,0,-.1),look=(.3,.2)));CAM((-.3,-1.2,1.6),(-.45,-1.7,1.68),(-.36,0,1.72),(-.4,0,1.6),40,35,(-4,2),foc=(-.36,-.15,1.72))
def s50():
    SET('W','P','C','M');tears();wl(75,110,45);duo(dict(lidlow=.3,browin=-.9,brow=.8,look=(.3,.2)));claw(sm(st.u,.0,.55));CAM((-.98,-1.25,1.85),(-.86,-1.0,1.74),(-.5,.05,1.5),(-.56,.05,1.46),36,38,(8,-3),foc=(-.6,0,1.45))
def s51():
    SET('W','P','C');wl();duo({},dict(lh=(-.34,-.3,.2),rh=(.34,-.3,.2),lhr=PALML,rhr=PALMR,lcurl=.05,rcurl=.05,spread=1,brow=1.2,head=(0,0,-.3),look=(-.4,0)));CAM((.3,-1.4,1.45),(.25,-2.0,1.5),(.38,0,1.45),(.3,0,1.35),36,32,(4,-4),foc=(.42,-.2,1.5))
def s52():
    SET('W','P','C','M');q=sm(st.s,.35,1.3);wl(70,70+120*q,20);duo(dict(head=(-.1*q,0,-.7*q),look=(-.7*q,.4*q),eyek=1.08+.14*q,pupil=.7-.2*q),dict(head=(-.1*q,0,.7*q),look=(.7*q,.4*q),eyek=1.06+.14*q))
    claw(1);M.root.location=(-.02,.98,.3+.5*q);CAM((0,-1.35,1.55),(0,-2.7,1.75),(0,0,1.6),(0,.5,1.75),34,30,(0,5),foc=(0,-.1,1.7))
# ============ 6. monstruo
def mroar(i='f1'): return env('M')
def s53():
    SET('W','M');wl(150,120,60);o=.25+.75*env('M');M.pose(loc=(0,.5,.25),open=o,lh=(-.75,-.45,1.35),rh=(.75,-.45,1.35),curl=.3,headx=-.12,look=(0,-.3),stretch=1+.05*env('M'));CAM((.15,-1.35,1.0),(-.1,-.95,1.1),(0,.3,1.5),(0,.3,1.55),27,24,(-8,5),'out',foc=(0,0,1.5),shake=.02*env('M'))
def s54():
    SET('W','M','P','C');wl(110,120,40);o=.2+.8*env('M');M.pose(loc=(0,1.1,.45),open=o,lh=(-.85,-.5,1.2),rh=(.85,-.5,1.2),look=(0,-.5));duo(dict(rot=(0,0,math.pi-.4),loc=(-.5,-.25,-.25),lh=(-.35,-.1,.35),rh=(.35,-.1,.35),spine=(-.15,0,0)),dict(rot=(0,0,math.pi+.4),loc=(.52,-.25,-.25),lh=(-.35,-.1,.35),rh=(.35,-.1,.35),spine=(-.15,0,0)))
    CAM((0,-1.4,1.5),(.1,-3.1,1.6),(0,.9,1.65),(0,.9,1.35),28,26,(5,-5),'out',foc=(0,1.0,1.7),shake=.02*env('M'))
def s55():
    SET('W','M');wl(150,120,60);a=-.7+1.3*st.u;M.pose(loc=(0,.7,0),open=.18+.1*math.sin(t()*5),lh=(-.72,-.35,.55),rh=(.72,-.35,.55),look=(.6*math.sin(a),0),rot=(0,0,.15*math.sin(t()*4)));CAM((1.0*math.sin(a),-2.3,.5),(.95*math.sin(a+.2),-2.6,1.1),(0,.5,1.1),(0,.5,1.0),27,25,(-6,6),foc=(0,.2,1.3))
def s56():
    SET('W','M');wl(170,120,70);M.pose(loc=(0,.5,.1),open=.1+.12*abs(math.sin(t()*16)),headx=.1,look=(.5*math.sin(t()*4),-.2),lh=(-.6,-.2,.35));CAM((-.25,-1.15,1.75),(.15,-1.6,1.6),(0,.2,1.5),(0,.2,1.4),36,31,(7,-4),foc=(0,0,1.55))
def s57():
    SET('W','C','M');wl(100,80,50);M.pose(loc=(.1,1.35,.5),open=.15,look=(0,-.4),lh=(-.7,-.4,.9),rh=(.7,-.4,.9));act('C',loc=(.1,-.1,-.05),lh=(-.33,-.3,.12),rh=(.33,-.3,.12),lhr=PALML,rhr=PALMR,lcurl=.05,rcurl=.05,spread=1,brow=1.2,eyek=1.12,pupil=.6,lidlow=0,head=(-.05,0,.1*math.sin(t()*8)),wide=1.5)
    [(show(s,True),setattr(s,'location',V((x,-.19,.43-.12*((t()*.9+k*.33)%1))))) for k,(s,x) in enumerate(zip(sweat,(-.12,.1,.14)))];CAM((.25,-1.3,1.25),(.0,-1.9,1.35),(.1,0,1.5),(.1,.1,1.5),34,30,(-5,4),foc=(.1,-.2,1.5))
def s58():
    SET('W','C','M');wl(150,40,30);show(W.front,True);W.ml.data.energy=34;q=sm(st.u,.1,.9);loc=(0,1.0,.25);M.pose(loc=loc,open=.55+.45*q,rot=(0,0,0),headx=.12,lh=(-.9,0,.6),rh=(.9,0,.6))
    act('C',loc=(0,-.72+.1*q,.0),rot=(0,0,math.pi),look=(0,.5),head=(-.35,0,.08*shk(t(),20)),lh=(-.35,-.15,.35),rh=(.35,-.15,.35),lcurl=.1,rcurl=.1,eyek=1.25,pupil=.5,brow=1.6,mouth=.9)
    CAM((.0,1.18,1.42),(0,1.3,1.44),(0,-.7,1.3),(0,-.7,1.32),20,18,(-4,4),fs=5,foc=(0,-.6,1.45))
def s59():
    SET('W','C','M');wl(150,120,60);a=sm(st.s,.0,.32);b=sm(st.s,.56,.7);M.pose(loc=(0,.7,0),open=1.15*(1-b),headx=.35*(1-b),stretch=1+.12*a*(1-b)-.16*b*math.exp(-max(0,st.s-.7)*5),lh=(-.75,-.5,.9),rh=(.75,-.5,.9))
    if b<.95: act('C',loc=(0,mix(-.5,.78,a),mix(0,2.7,a)-1.3*b),rot=(mix(0,math.pi*.98,a),0,0),lh=(-.4,0,.3),rh=(.4,0,.3),eyek=1.2,mouth=.9,lf=(-.2,-.25*shk(t(),25),.1),rf=(.2,.25*shk(t(),25),.1))
    else: show(C.root,False)
    CAM((.6,-2.6,1.5),(-.3,-2.15,1.45),(0,.5,1.45),(0,.5,1.25),27,27,(-8,5),foc=(0,.2,1.3),shake=.03*math.exp(-abs(st.s-.7)*8))
def s60():
    SET('W','M','pomf');wl(160,120,60);x=st.s;g=math.exp(-((x-.2)/.12)**2);p=sm(x,.62,.72);M.pose(loc=(0,.7,0),open=.3*p*(1-sm(x,.9,1.1)),stretch=1-.12*g+.08*math.exp(-((x-.68)/.07)**2),lh=(-.2,-.5,.5),rh=(.25,-.5,.45),look=(0,-.2),headx=-.1*p)
    y=x-.66;pomf.location=(.05+.35*y,.1-1.5*y,1.35+1.6*y-3*y*y) if y>0 else (0,.9,1.1);pomf.rotation_euler=(9*y,5*y,0);CAM((-.2,-1.9,1.5),(.15,-2.7,1.25),(0,.4,1.3),(0,.4,1.1),30,27,(5,-5),foc=(0,.1,1.3))
# ============ 7. caos
def s61():
    SET('W','P');wl(120,100,70);act('P',loc=(0,.0,0),lh=(-.3,-.16,.52),rh=(.3,-.16,.52),lhr=PALML,rhr=PALMR,lcurl=.1,rcurl=.1,mouth=1.15,eyek=1.3,pupil=.45,brow=1.8,head=(-.15,0,.1*shk(t(),45)),elbow=(0,.2,-.5))
    CAM((0,-1.7,1.5),(0,-.62,1.62),(0,0,1.65),(0,0,1.62),30,26,(-6,10),'in',foc=(0,-.2,1.65),shake=.02)
def s62():
    SET('R','E','P');rlight(230,40);q=back(st.s,.0,.22);doors(1.8*q,1.8*q);act('P',loc=(2.45,1.7,.12),lh=(-.3,-.25,.2),rh=(.3,-.25,.2),lcurl=.1,rcurl=.1,eyek=1.2,pupil=.55,brow=1.5)
    act('E',loc=(1.75,.45,0),rot=(0,0,D(145)),lh=(-.34,-.3,.15),rh=(.34,-.05,-.2),lcurl=.1,rcurl=.9,browin=1,hrot=(.1,0,0),head=(0,0,.1));CAM((2.9,-.75,1.75),(2.5,-1.7,1.8),(2.15,1.0,1.55),(2.15,1.0,1.4),31,27,(6,-4),foc=(1.9,.7,1.6))
def s62b():
    SET('R','E');rlight(230,60);doors(1.8,1.8);act('E',loc=(1.75,.3,0),rot=(0,0,D(20)),browin=1.2,lidlow=.3,brow=-.2,lh=(-.33,-.1,-.25),rh=(.33,-.1,-.25),lcurl=.9,rcurl=.9,head=(.12,0,.05),mouth=.1)
    CAM((2.1,-.95,1.5),(1.95,-.7,1.6),(1.8,.25,1.66),(1.8,.25,1.68),36,40,(-5,4),foc=(1.8,.1,1.7))
def s63():
    SET('R','P');rlight(230,50);doors(1.8,1.8);act('P',loc=(2.45,1.5,.12),lh=(-.34,-.32,.1),rh=(.34,-.32,.1),lhr=PALML,rhr=PALMR,lcurl=.05,rcurl=.05,spread=1,brow=1.4,eyek=1.14,pupil=.65,head=(-.05,0,0));CAM((2.1,-.3,1.7),(1.7,-1.1,1.6),(2.45,1.4,1.7),(2.45,1.4,1.45),33,29,(5,-5),'out',foc=(2.45,1.3,1.75))
def s64():
    SET('R','P','M');rlight(150,40,40);doors(1.8,1.8);q=sm(st.u,.1,.8);M.pose(loc=(2.45,2.05,.1+.75*q),scale=.9,open=.1+.25*q,look=(0,-.3),lh=(-.55,-.5,1.0),rh=(.55,-.5,1.0));act('P',loc=(2.45,1.25,.05),lh=(-.33,-.32,.05),rh=(.33,-.32,.05),lhr=PALML,rhr=PALMR,lcurl=.05,rcurl=.05,head=(0,0,.5*math.sin(st.s*5)),look=(0,.5*q),brow=1.4,eyek=1.1+.15*q)
    CAM((2.3,-.4,1.35),(2.15,-1.3,1.2),(2.45,1.4,1.7),(2.45,1.5,1.65),31,27,(-4,6),foc=(2.45,1.1,1.75))
def s65():
    SET('R','E','M');rlight(190,45,60);doors(1.9,1.9);a=sm(st.u,.0,.85);z=.1+1.25*math.sin(math.pi*min(1,a*.9));M.pose(loc=(mix(2.45,.55,a),mix(1.2,-.85,a),z),rot=(.25,0,D(-45)),scale=.95,open=.4+.6*a,jaw=.2,lift=.07*a,lh=(-.9,-.5,1.3),rh=(.9,-.5,1.3),stretch=1.1);act('E',loc=(-.68,-1.1,0),rot=(0,0,D(115)),lh=(-.35,-.1,.4),rh=(.35,-.1,.4),lcurl=.1,rcurl=.1,spine=(-.25,0,0),eyek=1.2,brow=1.6,mouth=.7)
    CAM((-.9,-3.0,.5),(-1.1,-3.1,.75),(.9,0,1.4),(-.1,-.9,1.35),25,24,(8,-6),foc=(.4,-.1,1.4))
def s66():
    SET('R','E','M','maskE');rlight(210,45,40);doors(1.9,1.9);b=sm(st.s,.62,.76);M.pose(loc=(MX,MY,0),open=1.15*(1-b),jaw=.2,lift=.07*(1-b),headx=.15*(1-b),stretch=1+.1*(1-b)-.15*b*math.exp(-max(0,st.s-.76)*5),lh=(-.8,-.45,.9),rh=(.8,-.45,.9))
    a=sm(st.s,0,.3)
    if b<.95: act('E',loc=(MX,mix(-1.9,MY+.08,a),mix(.1,2.9,a)-1.4*b),rot=(mix(.3,math.pi*.98,a),0,0),lh=(-.4,0,.3),rh=(.4,0,.3),eyek=1.2,mouth=.9,lf=(-.2,.25*shk(t(),25),.1),rf=(.2,-.25*shk(t(),25),.1))
    else: show(E.root,False)
    y=max(0,st.s-.7);show(maskE,y>0);maskE.location=(MX+.05+.5*y,MY-.5-1.0*y,1.5+2.2*y-4*y*y);maskE.rotation_euler=(4*y,3*y,7*y);CAM((MX-.9,MY-2.6,1.2),(MX-.1,MY-3.3,1.5),(MX,MY,1.5),(MX,MY,1.15),26,25,(-6,6),foc=(MX,MY-.3,1.3),shake=.03*math.exp(-abs(st.s-.76)*8))
def run(x,y,r,**k):
    c=t()*17;a=math.sin(c);d=dict(loc=(x,y,.05+.07*abs(math.cos(c))),rot=(0,0,r),hrot=(.35,0,0),lf=(-.1,-.38*a+.1,.1+.3*max(0,math.cos(c))),rf=(.1,.38*a+.1,.1+.3*max(0,-math.cos(c))),lh=(-.36,-.28,.42+.12*a),rh=(.36,-.28,.42-.12*a),lcurl=.05,rcurl=.05,spread=1,eyek=1.2,pupil=.55,brow=1.6,mouth=.7,head=(-.3,0,.1*a));d.update(k);return d
def s67():
    SET('R','P','M');rlight(210,45,50);doors(1.9,1.9);q=st.u;M.pose(loc=(1.0-.5*q,-.95,0),rot=(0,0,D(-70)),open=.3+.4*abs(math.sin(t()*8)),lh=(-.8,-.6,1.1),rh=(.8,-.6,1.1));act('P',**run(.2-1.3*q,-1.05+.5*q,D(-75)))
    CAM((-1.5,-2.3,.8),(-2.3,-2.5,1.0),(.2-1.0*q,-.9,1.2),(-.3,-.8,1.2),26,26,(-6,6),foc=(-.3,-1,1.3),shake=.012)
def s68():
    SET('R','P');rlight(190,40,30);q=sm(st.u,.05,.9);act('P',loc=(mix(-1.3,-1.65,q),mix(.2,2.6,q),mix(.3,1.2,math.sin(q*1.6))),rot=(D(-62)*sm(q,.0,.4),0,math.pi),lh=(-.15,-.2,.62),rh=(.15,-.2,.62),lhr=(math.pi,0,0),rhr=(math.pi,0,0),lcurl=.05,rcurl=.05,lf=(-.12,.3*shk(t(),15),.1),rf=(.12,-.3*shk(t(),15),.1),head=(-.5,0,0)) 
    CAM((-.9,-1.9,1.1),(-1.3,-.9,1.3),(-1.55,1.6,1.4),(-1.65,2.4,1.5),26,28,(8,-5),foc=(-1.5,1.3,1.4),shake=.01)
def s69():
    SET('B','P');q=st.u;act('P',loc=(mix(0,.15,q),mix(.75,-1.9,q),WZ+mix(.35,.0,q)-.35*q*q),rot=(D(78),0,0),lh=(-.42,-.1,.35),rh=(.42,-.1,.35),lcurl=.05,rcurl=.05,spread=1,mouth=1,eyek=1.28,pupil=.45,brow=1.8,head=(-1.0,0,.1*shk(t(),14)),lf=(-.2,.25*shk(t(),13),.1),rf=(.2,-.25*shk(t(),13),.1))
    CAM((.7,-4.2,WZ-.9),(.9,-5.9,WZ-1.5),(0,-.3,WZ+.2),(.1,-1.2,WZ-.1),30,25,(-8,8),'lin',foc=(.1,-1.6,WZ+.1))
def s70():
    SET('B','P');q=lin(st.s,0,.62);im=max(0,st.s-.6);z=mix(5.5,1.62,q*q);act('P',loc=(.2,-2.1,z+.12*math.exp(-im*6)*math.sin(im*22)),rot=(math.pi,0,.3),lh=(-.4,0,.3),rh=(.4,0,.3),lcurl=.05,rcurl=.05,spread=1,mouth=.9,eyek=1.25,brow=1.6,lf=(-.25,.16*shk(t(),20),.12),rf=(.25,-.16*shk(t(),20),.12))
    CAM((1.3,-4.9,1.0),(1.8,-5.9,1.5),(.2,-2,mix(3.6,1.3,q)),(.2,-2,1.1),26,25,(5,-4),foc=(.2,-2.2,1.2),shake=.05*math.exp(-im*7)*(im>0))
# ============ 8. policia
def siren(k=1):
    a=math.sin(t()*9);R.red.data.energy=230*k*max(0,a);R.blue.data.energy=230*k*max(0,-a)
def s71():
    SET('R','K');rlight(140,36,hall=170);siren();q=back(st.s,.0,.2,1.2);R.door.rotation_euler=(0,0,D(95)*q);doors(1.9,1.9);b=dict(loc=(-2.35-.35*(1-q),-.85,0),rot=(0,0,D(72)),browin=1,lf=(-.2,-.15,.07),rf=(.2,.12,.07),hips=(0,0,-.07));b.update(lh=(-.02,-.46,.02),rh=(.02,-.47,.0),rhr=(-R90,0,0),lhr=(-R90,0,.4),lcurl=.8,rcurl=.95)
    act('K',**b);CAM((-.35,-1.5,1.2),(.5,-1.9,1.5),(-2.4,-.85,1.55),(-2.2,-.8,1.35),33,29,(-7,4),'out',foc=(-2.1,-.9,1.7),shake=.02*math.exp(-st.s*6))
def Kshoot(rec=1,**k):
    s=math.floor(t()*11);ph_=(t()*11)%1;r=rec*math.exp(-ph_*4);b=dict(loc=(-1.9,-.85,0),rot=(0,0,D(80)),browin=1.1,lidlow=.25,lf=(-.2,-.2,.07),rf=(.2,.18,.07),hips=(0,.03*r,-.08),spine=(-.06*r,0,0),lh=(-.02,-.46+.05*r,.05),rh=(.02,-.47+.05*r,.03+.03*r),rhr=(-R90-.25*r,0,0),lhr=(-R90,0,.4),lcurl=.8,rcurl=.95);b.update(k);act('K',**b)
    show(K.flash,rec>0 and ph_<.45);K.flash.rotation_euler=(0,0,s*1.3);K.flash.scale=(1+.3*(s%2),)*3;R.hall.data.energy=170+500*(ph_<.45)*rec
def s72():
    SET('R','K');rlight(120,30,hall=170);siren();R.door.rotation_euler=(0,0,D(95));Kshoot();CAM((-.9,-1.75,1.25),(-.5,-2.3,1.1),(-1.65,-.85,1.5),(-1.6,-.85,1.35),30,27,(-8,6),foc=(-1.55,-.85,1.5),shake=.02)
def s73():
    SET('R','M');rlight(190,40);siren(.8);doors(1.9,1.9);j=.05*shk(t(),60);fl=(t()*11)%1<.4;R.hall.data.energy=300*fl;M.pose(loc=(.9+j,-.95,0),rot=(0,.05*shk(t(),50),D(-60)),open=.5+.3*shk(t(),31),lh=(-.85,-.2,1.3+.1*shk(t(),40)),rh=(.85,-.2,1.3-.1*shk(t(),44)),stretch=1+.06*shk(t(),37),look=(shk(t(),30),shk(t(),22)),scale=1+.12*sm(st.u));CAM((-.9,-2.1,1.0),(-.5,-1.95,1.1),(.85,-.95,1.25),(.85,-.95,1.3),27,29,(6,-7),foc=(.7,-1.1,1.3),shake=.03)
def s74():
    SET('R','M','cu');rlight(210,40);siren(.6);doors(1.9,1.9);x=st.s-.22;show(M.root,x<0);show(CU.root,x>=0)
    if x<0: M.pose(loc=(.9,-.9,0),rot=(0,0,D(-35)),scale=1.12+.5*sm(st.s,.0,.22),open=.8,lh=(-.95,-.2,1.3),rh=(.95,-.2,1.3))
    else: CU.pose((.9,-.9,0),x*.75);R.key.data.energy=210+1600*math.exp(-x*12)
    CAM((.4,-3.1,1.0),(.1,-4.1,1.4),(.9,-.9,1.1),(.7,-.6,1.2),27,24,(-6,8),'out',foc=(.8,-1.3,1.2),shake=.07*math.exp(-max(0,x)*5)*(x>0))
def s75():
    SET('R','K','cu');rlight(200,40,hall=170);siren(.7);R.door.rotation_euler=(0,0,D(95));doors(1.9,1.9);CU.pose((.9,-.9,0),.95+st.s*.8);Kshoot(0,loc=(-1.1,-.6,0),rot=(0,0,D(50)),brow=1,lidlow=0,browin=0,eyek=1.1,lh=(-.3,-.1,-.2),rh=(.25,-.35,.1),head=(-.1,0,0));CAM((-.3,-2.4,1.0),(.4,-4.3,1.9),(-.6,0,1.2),(-.1,0,1.05),27,24,(5,-3),foc=(-1.0,-.8,1.5))
def cubesat(): CU.pose((.9,-.9,0),7.0)
def s76():
    SET('R','K','cu','ph');cubesat();rlight(190,42,hall=120);siren(.35);show(K.gun,False);R.door.rotation_euler=(0,0,D(95));doors(1.9,1.9);q=sm(st.u,.1,.6);b=dict(loc=(-1.05,1.3,0),rot=(0,0,D(115)),hrot=(.42-.35*q,0,0),hips=(0,.08*(1-q),-.08*(1-q)),brow=.5)
    pp=V(mix((-.38,1.78,.72),(-.62,1.22,1.42),q));phone(pp,(mix(-R90,-.3,q),0,mix(.3,D(115)+math.pi,q)));screen(ui.lock(1));b['lh']=chest(K,b,pp+V((-.06,-.05,-.17)));b['lhr']=dirE((.1,-.3,1),(0,1,0));b['lcurl']=.2;b['rh']=(.34,-.05,-.28)
    act('K',**b);CAM((.9,-.6,1.2),(1.3,-1.5,1.5),(-.7,1.3,1.2),(-.7,1.3,1.25),32,28,(-4,4),foc=(-.75,1.3,1.6))
def Kphone(pz=1.18,**k):
    b=dict(loc=(-.6,-.1,0),rot=(0,0,0),head=(.1,0,0));pp=V((-.6,-.58,pz));phone(pp,(-.3,0,math.pi));b.update(k);grip(K,b,pp,(-.3,0,math.pi),'l');b['lcurl']=.12;b.setdefault('rh',(.3,-.15,-.15));return b
def s77():
    SET('R','K','ph','cu');cubesat();rlight(200,44,hall=120);siren(.35);show(K.gun,False);q=-.75*back(st.s,.1,.3)+1.5*back(st.s,.85,1.1);act('K',**Kphone(head=(.05,0,q),look=(.9*q,0),lidlow=.3,browin=.2,mouth=.05));CAM((-.3,-1.5,1.5),(-.75,-1.25,1.65),(-.6,-.2,1.75),(-.6,-.2,1.78),36,40,(5,-4),foc=(-.6,-.3,1.8))
from kit import *
import sets as _sets
R.scr=_sets.point(R,(-.85,.15,2.0),0,(1,.9,.84),.15)
def s78():
    SET('R','K','ph');rlight(200,44,hall=0);show(K.gun,False);R.scr.data.energy=24;x=st.s-.75;b=Kphone(1.42);pp=V((-.6,-.58,1.42));tl=Matrix.Translation(pp)@Euler((-.3,0,math.pi)).to_matrix().to_4x4();tip=tl@V(((42/ui.W-.5)*.184,-.012-.07*min(1,abs(x)*2.2),(.5-560/ui.H)*.404));d=V((-.25,-.75,.35)).normalized();taps(K,b,tip)
    act('K',**b);show(K.neck,False);front(R);screen(ui.cop(x<0,0 if x<0 else .5*math.exp(-x*6)));CAM((-.52,-.0,1.62),(-.62,-.2,1.5),(-.6,-.58,1.42),(-.6,-.58,1.41),30,31,(6,-5),fs=4)
def s79():
    SET('R','K','ph','cu');R.scr.data.energy=0;cubesat();rlight(210,46,hall=120);siren(.3);show(K.gun,False);q=sm(st.u,.0,.5);act('K',**Kphone(blink=q,brow=.8*q,head=(-.2*q,0,.05),mouth=.3*math.sin(math.pi*lin(st.u,.2,.9)),rh=(.3,-.2,-.05)));CAM((-.9,-1.2,1.55),(-.4,-1.9,1.75),(-.6,-.2,1.75),(-.6,-.2,1.5),38,32,(-5,3),foc=(-.6,-.3,1.8))
def s80():
    SET('R','K','cu');cubesat();rlight(200,46,hall=200);siren(.5);show(K.gun,False);R.door.rotation_euler=(0,0,D(95));doors(1.9,1.9);act('K',loc=(-.9,-.75,0),rot=(0,0,D(-10)),lidlow=.45,look=(.2,0),lh=(-.34,-.3,.12),rh=(.34,-.3,.12),lhr=PALML,rhr=PALMR,lcurl=.05,rcurl=.05,brow=.6)
    CAM((-.6,-2.0,1.6),(-.3,-2.6,1.6),(-.85,-.8,1.7),(-.8,-.7,1.45),36,31,(4,-3),foc=(-.9,-1.0,1.75))
def s80b():
    SET('R','K','cu');cubesat();rlight(200,46,hall=220);siren(.5);show(K.gun,False);R.door.rotation_euler=(0,0,D(95));doors(1.9,1.9);s=t()*8;a=math.sin(s);q=st.u;act('K',loc=(-1.5-1.3*q,-.9,.02*abs(a)),rot=(0,0,D(-90)),lf=(-.1,-.3*a,.07+.12*max(0,math.cos(s))),rf=(.1,.3*a,.07+.12*max(0,-math.cos(s))),lh=(-.33,-.15*a,-.22),rh=(.33,.15*a,-.22),hips=(0,0,-.03),lidlow=.3)
    CAM((-.1,-2.2,1.1),(1.5,-3.0,2.3),(-1.9,-.8,1.2),(-.8,0,.9),28,25,(-4,3),foc=(-1.9,-.9,1.4))
# ============ 9. moraleja
def Pbin(up=1,**k): d=dict(loc=(.2,-2.1,-.35-.9*(1-up)),lh=(-.3,-.36,.13),rh=(.3,-.36,.13),lhr=(-.6,0,0),rhr=(-.6,0,0),lcurl=.6,rcurl=.6);d.update(k);return d
def s81():
    SET('B','P');show(ban,True);q=back(st.s,.1,.45,1.5);B.key.data.energy=900;act('P',**Pbin(q,lidlow=.55,look=(0,0),brow=-.2,head=(0,.15,.1)));CAM((.0,-3.5,1.25),(.35,-4.4,1.5),(.2,-2.1,1.3),(.2,-2.1,1.15),32,29,(-5,4),foc=(.2,-2.4,1.4))
def s82():
    SET('B','P','ph');show(ban,True);b=Pbin(1,head=(.2,0,0));pp=V((.2,-2.62,1.25));phone(pp,(-.3,0,math.pi));grip(P,b,pp,(-.3,0,math.pi),'l');x=st.s-.55;tip=Matrix.Translation(pp)@Euler((-.3,0,math.pi)).to_matrix().to_4x4()@V(((190/ui.W-.5)*.184,-.012-.07*min(1,abs(x)*2.5),(.5-575/ui.H)*.404));d=V((-.25,-.75,.35)).normalized();taps(P,b,tip)
    act('P',**b);show(P.neck,False);screen(ui.plane(sm(x,0,.15)));CAM((.26,-2.1,1.44),(.19,-2.24,1.35),tuple(pp),tuple(pp),30,31,(-5,5),fs=4)
def s83():
    SET('B','P');show(ban,True);act('P',**Pbin(1,lidlow=.5 if st.s<.9 else .15,look=(0,.1),brow=.3,rh=(.3,-.34,.26),rhr=dirE((-.9,-.2,.15),(0,1,0)),rcurl=1,head=(.05*math.sin(st.s*6),0,-.1)));P.arms[1][2].th[0].rotation_euler=(0,-1.2,0)
    CAM((.25,-3.6,1.35),(1.1,-9.6,4.6),(.2,-2.1,1.3),(.1,-.4,3.1),32,25,(3,-3),'c',foc=(.2,-2.3,1.4),fs=2.5)
SH.clear()
shots(['a1'],s1,s2);shots(['a2'],s3,s4);shots(['a3'],s5,s6,s7,s8);shots(['a4'],s9,s10);shots(['a5'],s11);shots(['a6'],s12,s13,s14)
shots(['b1'],s15,s16);shots(['b2'],s17,s18);shots(['b3'],s19,s20,s21);shots(['b4'],s22,s23)
shots(['c1'],s24,s25);shots(['c2'],s26);shots(['c3'],s27,s28);shots(['c4'],s29,s30);shots(['c5'],s31,s32,s33);shots(['c6'],s34,s35);shots(['c7'],s36,s37)
shots(['d1'],s38);shots(['d2'],s39,s40,s41);shots(['d3'],s42,s43)
shots(['e1'],s44,s45,s46,s47);shots(['e2'],s48);shots(['e3'],s49,s50);shots(['e4'],s51,s52)
shots(['f1'],s53,s54);shots(['f2'],s55,s56);shots(['f3'],s57,s58);shots(['f4'],s59,s60)
shots(['g1'],s61);shots(['g2'],s62);shots(['g3'],s63);shots(['g4'],s64,s65,s66);shots(['g5'],s67,s68,s69,s70)
shots(['h1'],s71,s72);shots(['h2'],s73,s74,s75);shots(['h3'],s76,s77);shots(['h4'],s78,s79);shots(['h5'],s80,s80b)
shots(['i1'],s81,s82,s83)
CUT={'a3':[w('a3',4)-.05,w('a3',8)-.05,w('a3',11)-.1],'a4':[w('a4',7)-.05],'a6':[w('a6',5)-.05,w('a6',9) if 0 else w('a6',7)],'b4':[w('b4',2)-.05],'d2':[w('d2',2)-.05,w('d2',9)-.05],
     'h1':[ST['h1']+1.45],'h2':[w('h2',2)-.05,w('h2',4)+.55],'e4':[ST['e4']+1.25],'i1':[w('i1',1)+.55,w('i1',8)+.55 if 0 else ST['i1']+2.75],'f4':[w('f4',4)-.03]}
LIST=[]
for i,(ids,t0,fs) in enumerate(SH):
    t1=SH[i+1][1] if i+1<len(SH) else TOT
    cu=CUT.get(ids[0]) or [t0+(t1-t0)*k/len(fs) for k in range(1,len(fs))]
    b=[t0]+cu+[t1]
    for f,a,c in zip(fs,b,b[1:]): LIST.append((round(a*FPS)/FPS,round(c*FPS)/FPS,f))
st.vis=None;st.amb=1;st.pm=False;st.cur=None;st.s=0
def setup(f):
    """f = frame index"""
    T=f/FPS
    for k,(a,b,fn) in enumerate(LIST):
        if a<=T+1e-6<b or k==len(LIST)-1: break
    st.f=f;st.t=T;st.s=T-a;st.d=b-a;st.u=cl((T-a)/(b-a))
    if st.cur!=k:
        st.cur=k;st.vis=None;st.amb=1;st.pm=k>=[x[2] for x in LIST].index(s16) and k<[x[2] for x in LIST].index(s81) or k>=[x[2] for x in LIST].index(s81)
        P.mask.location=(0,.008,0);B.key.data.energy=900;R.door.rotation_euler=(0,0,0);doors(0,0);A.key.data.energy=120
    fn();return k,fn.__name__
if __name__=='__main__':
    print(len(LIST),'planos; media',round(TOT/len(LIST),2));print(' '.join(f'{fn.__name__}:{b-a:.2f}' for a,b,fn in LIST))
