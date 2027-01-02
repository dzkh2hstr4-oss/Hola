import mido,json,subprocess,random
TL=json.load(open('tl.json'));S={l['id']:l['s'] for l in TL['lines']};CT={n:a for n,a,b in json.load(open('cuts.json'))};TOT=TL['total']
ev=[]  # (time,msg)
PR=dict(pizz=45,bass=32,vib=11,cla=71,bsn=70,str=48,trem=44,brs=61,tim=47,cel=8,gtr=28,tba=58,pno=0)
CH={k:i if i<9 else i+1 for i,k in enumerate(PR)}
def n(i,p,t,d,v): c=CH[i];ev.append((t,mido.Message('note_on',channel=c,note=p,velocity=max(1,min(127,int(v))))));ev.append((t+d,mido.Message('note_off',channel=c,note=p)))
def dr(p,t,v): ev.append((t,mido.Message('note_on',channel=9,note=p,velocity=int(v))));ev.append((t+.1,mido.Message('note_off',channel=9,note=p)))
R=random.Random(7)
def sneaky(t0,t1,b=.5,lead='pizz',root=38,drums=1,lv=82):
    """D minor tiptoe: i - i - iv - V"""
    prog=[(0,[0,3,7]),(0,[0,3,7]),(5,[5,8,12]),(7,[7,11,14])];mel=[[12,None,15,14,12,None,7,None],[12,None,15,17,18,17,15,None],[17,None,20,19,17,None,12,None],[19,18,17,14,11,None,7,None]]
    t=t0;bar=0
    while t<t1-.05:
        r,ch=prog[bar%4]
        for k in range(4):
            tt=t+k*b
            if tt>=t1-.05: break
            n('bass',root+r+(0,7,12 if r<5 else 0,7)[k]-(12 if root+r>45 else 0),tt,b*.7,88)
            if k%2: [n('pizz',root+24+x,tt,.18,58) for x in ch]
            if drums:
                if k%2: dr(37,tt,54)
                dr(42,tt,34);dr(42,tt+b*.66,24)
        for k,m in enumerate(mel[bar%4]):
            tt=t+k*b/2+(.04 if k%2 else 0)
            if m is not None and tt<t1-.05: n(lead,root+24+m,tt,.22,lv+R.randint(-8,8));(bar%2 and n('cel',root+36+m,tt,.3,42))
        t+=4*b;bar+=1
def spy(t0,t1,b=.44):
    t=t0;bar=0;line=[0,0,1,1,2,2,1,1]
    while t<t1-.05:
        for k in range(8):
            tt=t+k*b/2
            if tt>=t1-.05:break
            n('bass',40+(0 if k%4<2 else 12 if k%4==2 else 7),tt,.16,92 if k%2==0 else 70);n('gtr',52+7+line[(bar*2+k//4)%8],tt,.14,62)
            dr(42,tt,44 if k%2==0 else 28)
            if k in(0,5):dr(36,tt,80)
            if k in(2,6):dr(39,tt,46)
            if k in(3,7):dr(61,tt,46)
        m=[(0,76),(1.5,75),(2,71),(3,67)] if bar%2==0 else [(0,76),(1,79),(1.5,78),(3,71)]
        for o,p in m:
            if t+o*b<t1-.1:n('vib',p,t+o*b,.5,72);n('brs',p-12,t+o*b,.12,40)
        t+=4*b;bar+=1
def hit(t,root=38,v=112,d=.5):
    for i,p in (('brs',root+12),('brs',root+15),('brs',root+18),('brs',root+24),('tim',root),('tba',root),('str',root+24),('str',root+30)): n(i,p,t,d,v)
    dr(49,t,86);dr(36,t,110)
sneaky(0,CT['s10'],.5)
hit(CT['s10']+.05,38,92,.35);[n('trem',p,CT['s10']+.3,S['a5']-CT['s10']+1.4,70) for p in (62,65,68,71)]
for k in range(8):n('cla',86-k*2,S['a5']+k*.11,.1,80)
sneaky(S['a6'],CT['s14']-.1,.5,'cla',drums=0,lv=66);[n('trem',p,CT['s14'],2.3,58) for p in (50,57,62,65)];n('cel',86,CT['s14']+.45,.6,90);n('cel',93,CT['s14']+.6,.9,84)
spy(S['b1'],CT['s22']);[n('str',p,CT['s22'],3.0,48) for p in (52,59,64)];[n('cel',p,CT['s22']+.3*k,.5,60) for k,p in enumerate((88,83,79,76,79,83,88,91))]
hit(CT['s24']+.1,40,84,.3);sneaky(S['c2'],S['c7']+1.6,.52,'bsn',root=36,lv=88)
[n('tba',p,S['c7']+1.75+k*.28,.24,84) for k,p in enumerate((43,42,41))]
hit(CT['s38'],38,80,.25);[n('trem',p,CT['s38']+.2,S['d3']-CT['s38'],66) for p in (57,60,63,66)]
for k in range(int((S['e1']-CT['s39'])/.25)):n('pizz',(50,51,53,51)[k%4],CT['s39']+k*.25,.1,66+k*1.2);k%4==0 and n('tim',38,CT['s39']+k*.25,.3,60)
T0,T1=S['e1'],CT['s52']
for k in range(int((T1-T0)/1.0)):
    t=T0+k;n('tim',33,t,.3,62);n('tim',33,t+.22,.3,46)
    if k%2==0:[n('str',p,t,2.0,40) for p in ((33,45,46) if k%4==0 else (33,45,48))]
    n('cel',(81,80,77,76,81,84,80,76)[k%8],t+.5,.8,52)
for k in range(12):[n('trem',45+k+o,T1+k*.16,.2,36+k*6) for o in (0,6,12)]
F=S['f1'];hit(F,36,122,1.1);hit(F+1.1,35,118,.9)
def heavy(t0,t1,b=.4):
    t=t0;k=0
    while t<t1-.05:
        p=(36,36,39,36,42,41,39,35)[k%8];n('tba',p,t,.3,100);n('brs',p+12,t,.22,86);n('str',p+24,t,.2,76)
        dr(36 if k%2==0 else 41,t,96);k%4==2 and dr(38,t,70);k%4==3 and n('brs',p+19,t+b/2,.15,80);t+=b;k+=1
heavy(S['f2'],S['f3']);[n('trem',p,S['f3'],2.6,64) for p in (48,54,57,63)];[n('pizz',60+k%3,S['f3']+.2*k,.1,50+k*3) for k in range(13)]
hit(CT['s59']+.6,34,110,.3);[n('bsn',48-k,CT['s60']+.2+k*.18,.16,84) for k in range(3)];n('bsn',60,CT['s60']+.7,.2,96)
def chase(t0,t1,b=.34,root=40):
    t=t0;bar=0
    while t<t1-.05:
        r=(0,0,-2,-4,0,3,5,7)[bar%8]
        for k in range(8):
            tt=t+k*b/2
            if tt>=t1-.03:break
            n('str',root+24+r+(0,7,12,7,15,12,7,3)[k],tt,.13,88);n('bass',root+r-(0 if root+r<46 else 12),tt,.13,94)
            dr(42,tt,52);k%4==0 and dr(36,tt,104);k%4==2 and dr(38,tt,86)
        if bar%2==0:n('brs',root+24+r,t,.3,92);n('brs',root+31+r,t,.3,88);n('brs',root+27+r,t+b*1.5,.2,84)
        t+=4*b;bar+=1
chase(S['g1'],CT['s70']+.6);dr(49,S['g1'],96)
x=CT['s70']+.62;[n('tba',p,x+.15*k,.14,96) for k,p in enumerate((48,42,36))]
def funk(t0,t1,b=.46):
    t=t0;bar=0
    while t<t1-.05:
        for k in range(8):
            tt=t+k*b/2
            if tt>=t1-.03:break
            (n('bass',(38,0,38,50,0,41,43,36)[k],tt,.16,98) if (38,0,38,50,0,41,43,36)[k] else None);dr(42,tt,46);k in(0,3)and dr(36,tt,104);k in(2,6)and dr(38,tt,84)
            k in (1,4) and [n('brs',p,tt,.11,86) for p in (62,65,69,72)]
        t+=4*b;bar+=1
funk(S['h1'],CT['s74']);hit(CT['s74']+.22,34,124,1.2)
[n('cel',p,CT['s75']+.12*k,.4,64) for k,p in enumerate((98,93,89,86,81,77,74,69,65,62))];[n('str',p,CT['s75'],1.6,44) for p in (50,57,62,65)]
sneaky(S['h3'],S['h5']+.1,.5,'cla',drums=1,lv=74);n('cel',91,CT['s78']+.75,.5,90)
E0=S['i1']
for k,(r,c) in enumerate(((38,(57,60,65)),(43,(59,62,65)),(36,(55,59,64)),(36,(57,60,64)))):
    t=S['h5']+.15+k*1.0
    if t>E0+2.0:break
    n('bass',r,t,.45,88);n('bass',r+7,t+.5,.4,78);[n('pno',p+12,t+.5,.2,60) for p in c];[n('vib',p+12,t,.8,50) for p in c];dr(42,t,44);dr(37,t+.5,56);dr(42,t+.83,30)
t=E0+2.75
for k,p in enumerate((72,76,79,84,83,79,76,74)):n('vib',p,t+k*.2,.35,76);n('pizz',p-12,t+k*.2,.2,70)
n('bass',43,t,.5,90);n('bass',36,t+.8,.5,90);e=min(TOT-.55,t+1.75);[n(i,p,e,.45,v) for i,p,v in (('bass',36,105),('brs',60,82),('brs',64,80),('brs',67,80),('brs',71,76),('pno',74,86),('vib',88,80),('tim',36,86))];dr(36,e,106);dr(49,e,62)
mid=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();mid.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=500000))
PAN=dict(pizz=44,bass=64,vib=84,cla=78,bsn=50,str=40,trem=70,brs=90,tim=64,cel=96,gtr=30,mar=80,tba=56,flt=70,pno=46,ob=60)
for k,c in CH.items():tr.append(mido.Message('program_change',channel=c,program=PR[k]));tr.append(mido.Message('control_change',channel=c,control=10,value=PAN[k]));tr.append(mido.Message('control_change',channel=c,control=91,value=55))
last=0
for t,m in sorted(ev,key=lambda x:(x[0],x[1].type=='note_on')):
    k=int(max(t,0)*960);tr.append(m.copy(time=max(0,k-last)));last=max(k,last)
mid.save('music.mid')
subprocess.run('fluidsynth -ni -g 0.5 -r 44100 -F music.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 music.mid',shell=True,capture_output=True)
