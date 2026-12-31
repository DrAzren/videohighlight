"""The choreography: one continuous flight through the edit, one minute long and locked to the recap's own soundtrack.
t is this film's time, T is the recap's time. While the timeline plays, T = T0 + t, so what is seen is what is heard.
This file moves the things (panels, clips, camera); the light that lives between them is in glow.py."""
from fx import *
import stage as ST
b20,b21,b22,b23,b24,b25,b26,b27,b28,b29,b30,b31,b32,b33,b34,b35,b36,b37,b38,b39,b40,b41,b42=[B(k) for k in range(20,43)]
BT=2/3;ST16=1/6;ST32=1/12
CL=b38;bT=b27+BT;bS=b28+BT                              # closing titles; transitions; speed and zoom
#   0 title | 3.3 the room | b20 the library | b21 the film is dealt out | b22 cutting | WL the studio wall | b24 waveform | b25 cuts on the beat | b26 sound tracks
#   bT transitions | bS speed | b29 colour | b30 titles | b31 the layers float | b32 the line crosses the year | b35 the clips fly into the screen | b37 the recap | CL closing titles
WL=b23+BT;TW=b(16);WS_=1/9                              # the wall of studio clips, where it stands in the recap, and the time from one of its clips to the next: six on a beat
ZO,ZI=b31-.02,b31+1.75                                  # the view opens from one shot to the whole film between these
TO=3.00                                                 # the title opens; the line falls and the workspace unfolds round it
cgo=lambda k:3.50+.050*k                                # opening card k sets out for the library ...
cin=lambda k:4.25+.060*k                                # ... and lies in its place
# ================================================================== where everything is, as a function of time
FIRST=[(0,b21-BT),(1,b21)]                              # the first two clips are placed one by one
D0,D1=b21,b21+3*BT                                      # then the year is dealt out ...
DS,DE,RATE=D1-.36,D1+.45,24.                            # ... at RATE seconds of film a second, so that every picture can be seen; from DS to DE the view draws back and sweeps over the rest, to the hall recording
RAW0=116.;CUTT=[b22,b22+BT,b22+2*BT,b22+3*BT];CUTS_=[11.6,12.667,19.95,21.3];NC=len(CUTT);KEEP=(4,6);GO=(0,2)          # the hall recording lies after the film's end; it is cut on four beats. KEEP: the shots its two kept pieces become; GO: the pieces that go
KB=CUTT[-1]+.05                                         # the kept pieces close up
def calm(t):x=max(t-D0-.30,0.);return 2.7067+RATE*(x-.16*(1-math.exp(-x/.16)))
def sweep(t):          # leaves at the speed of the deal and arrives at the speed of the hall recording
    n=DE-DS;u=clamp((t-DS)/n);p0=calm(DS);p1=RAW0+src_t(DE);d=p1-p0;a=RATE*n/d;z=(src_t(DE+.001)-src_t(DE))*1000*n/d;return p0+d*(a*u+(10-6*a-4*z)*u**3+(-15+8*a+7*z)*u**4+(6-3*a-3*z)*u**5)
def front(t):return calm(t) if t<DS else min(sweep(t),113.6)
def src_t(t):          # moment of the hall recording under the fixed line
    if t<CUTT[0]:return lerp(8.2,CUTS_[0],eo((t-D1)/(CUTT[0]-D1),2.2))
    for (a,z),(p,q),k in zip(zip(CUTT,CUTT[1:]),zip(CUTS_,CUTS_[1:]),range(9)):
        if t<z:x=(t-a)/(z-a);return lerp(p,q,x*.5+.5*ss(x) if k%2==0 else ss5(x))
    return CUTS_[-1]
_ft=np.linspace(D0,DE,900);_fv=np.array([front(x) for x in _ft])
LAND={i:L for i,L in FIRST}
for i,s in enumerate(SHOTS):
    if i in LAND or s['kind']=='wall':continue
    if i in KEEP:LAND[i]=KB+.46;continue
    LAND[i]=float(np.interp(s['t0'],_fv,_ft))+.03
WALL=next(i for i,s in enumerate(SHOTS) if s['kind']=='wall');LAND[WALL]=b24-.14
LLAND={l['id']:(WL+int(l['id'][1:])*WS_ if l['id'][0]=='w' else float(np.interp(l['t0'],_fv,_ft))+.10+.05*l['lane']) for l in LAY}
def wallT(t):return TW+min(clamp(t-WL,0,b24-WL)*ST16/WS_,2.66)          # the wall is stacked half as fast again as in the recap
def Tp(t):
    if t<D0:return keys(t,[(5.45,1.9),(6.45,0.,eio),(FIRST[0][1],0.),(FIRST[0][1]+.20,1.3733,eo)])
    if t<DS:return lerp(1.3733,front(t),eo(ramp(t,D0,D0+.20)))
    if t<DE:return sweep(t)
    if t<KB+.02:return RAW0+src_t(t)
    if t<WL:return lerp(RAW0+CUTS_[-1],TW,ss5((t-KB-.02)/(WL-KB-.02)))
    if t<b24-.16:return wallT(t)
    if t<b24:return lerp(wallT(b24-.16),T0+b24,ss5((t-b24+.16)/.16))
    if t<b26:return T0+t
    if t<bT-.24:return keys(t,[(b26,T0+b26),(b26+.52,14.97,ss5),(HOOKC+.12,14.97),(b26+2*BT-.02,11.35,ss5),(b26+3*BT,15.55,lambda x:x),(b26+4*BT,19.34,lambda x:x),(bT-.24,21.6,lambda x:x)])          # to the cut in the opening music, back to the first voice, and from there in one even run over all three
    if t<bT+.12:return lerp(21.6,T0+bT+.12,ss5((t-bT+.24)/.36))
    if t<b32-.42:return T0+t
    if t<b32:return lerp(T0+b32-.42,0.,ss5((t-b32+.42)/.42))
    if t<b35:return (t-b32)/(b35-b32)*113.6
    return 113.6
WHIP=[(DS,DE),(b24-.20,b24+.12),(b26,b26+.60),(bT-.24,bT+.34)]
def Tc(t):             # moment under the middle of the panel; when the view jumps, the line stays put and the film runs past it
    for a,z in WHIP:
        if a<t<z:return Tp(t)-lerp((Tp(a)-tc_(a))*pps(a),(Tp(z)-tc_(z))*pps(z),ss5((t-a)/(z-a)))/pps(t)
    return tc_(t)
def tc_(t):
    if t<D0-.2:return 1.9
    if t<=DS:return lerp(1.9,front(t)-keys(t,[(D0-.2,184.),(D0+.5,320.),(DS,320.)])/pps(t),ss5((t-D0+.2)/1.15))
    if t<WL:return Tp(t)
    if t<b24-.20:return lerp(TW,TW+1.30,ss((t-WL)/.35))
    if t<b24+.12:return lerp(TW+1.30,T0+b24+.12,ss5((t-b24+.20)/.32))
    if t<b26:return Tp(t)
    if t<bT-.24:return lerp(T0+b26,11.2,ss5((t-b26)/.60))+4.6*ss((t-b26-2*BT)/1.45)
    if t<bT+.34:return lerp(15.8,T0+bT+.34,ss5((t-bT+.24)/.58))
    if t<ZO:return T0+t
    if t>=ZI:return 52.1
    return T0+t-(T0+ZI-52.1)*9.1*ss5((t-ZO)/(ZI-ZO))/pps(t)          # the line itself glides from the middle to its place in the whole film
LG=math.log
def pps(t):return math.exp(keys(t,[(0,LG(230)),(D0-.10,LG(230)),(D0+1.05,LG(62),ss),(DS-.10,LG(62)),(DS+.38,LG(27),ss),(DE+.06,LG(172),ss),(KB,LG(172)),(WL-.02,LG(222),ss),(b24-.18,LG(222)),(b24+.45,LG(168),ss),(b25-.25,LG(168)),(b25+.6,LG(250),ss),(b26,LG(250)),(b26+.60,LG(48),ss5),(bT-.24,LG(48)),(bT+.34,LG(236),ss5),(bS-.1,LG(236)),(bS+.7,LG(290),ss),(b29-.45,LG(290)),(b29+.35,LG(236),ss),(ZO,LG(236)),(ZI,LG(9.1),ss5)]))
LY=dict(base=dict(t1=44,t2=40,fx=34,lk=30,ov=66,v1=128,a1=96,a2=60,a3=54,a4=48,a5=48),
        deal=dict(t1=34,t2=30,fx=24,lk=20,ov=84,v1=190,a1=86,a2=52,a3=46,a4=42,a5=42),
        blade=dict(t1=30,t2=26,fx=20,lk=18,ov=60,v1=300,a1=110,a2=60,a3=50,a4=44,a5=44),
        wall=dict(t1=20,t2=18,fx=14,lk=12,ov=420,v1=96,a1=64,a2=38,a3=34,a4=30,a5=30),
        city=dict(t1=22,t2=20,fx=16,lk=14,ov=34,v1=120,a1=250,a2=44,a3=40,a4=36,a5=36),
        beat=dict(t1=26,t2=24,fx=18,lk=16,ov=40,v1=180,a1=190,a2=46,a3=42,a4=38,a5=38),
        audio=dict(t1=20,t2=18,fx=14,lk=12,ov=26,v1=96,a1=250,a2=116,a3=78,a4=70,a5=70),
        home=dict(t1=54,t2=50,fx=36,lk=32,ov=46,v1=148,a1=92,a2=52,a3=52,a4=46,a5=46),
        full=dict(t1=42,t2=42,fx=32,lk=26,ov=96,v1=128,a1=112,a2=52,a3=48,a4=48,a5=48))
HT=[(0,'base'),(D0-.05,'base'),(D0+.75,'deal'),(D1-.35,'deal'),(D1+.40,'blade'),(KB+.05,'blade'),(WL-.05,'wall'),(b24-.18,'wall'),(b24+.50,'city'),(b25-.35,'city'),(b25+.45,'beat'),(b26-.05,'beat'),(b26+.60,'audio'),(bT-.24,'audio'),(bT+.34,'home'),(ZO,'home'),(ZI,'full')]
def ht(t):
    for (a,p),(z,q) in zip(HT,HT[1:]):
        if t<=z:k=ss5((t-a)/(z-a));return {r:lerp(LY[p][r],LY[q][r],k) for r in ROW}
    return LY[HT[-1][1]]
def nl(t):return keys(t,[(KB+.05,3.),(WL-.05,15.),(bT-.24,15.),(bT+.34,3.),(ZO,3.),(ZI-.1,15.)])
def tilt(t):return keys(t,[(b24-.30,50.),(b24+.70,84.),(b25-.25,84.),(b25+.80,58.),(b26-.2,58.),(b26+.6,71.),(bT-.24,71.),(bT+.50,57.),(ZO,57.),(ZI,68.),(b34+.6,68.),(b35+.6,58.)])
def hw(t):return keys(t,[(D0-.05,560.),(D0+.80,2100.),(KB,2100.),(WL-.05,640.),(b24-.3,640.),(b24+.6,1500.),(b25-.25,1500.),(b25+.85,900.),(b26-.1,900.),(b26+.60,566.)])
# in the quiet bar before the drop the rows come apart and hang above each other; on the drop they snap together
XZ=dict(t1=560.,t2=505.,fx=452.,lk=404.,ov=340.,v1=258.,a1=176.,a2=128.,a3=86.,a4=46.,a5=8.)
def apart(t):return keys(t,[(b31+.25,0.),(b31+1.85,1.,lambda x:back(x,.7)),(b32-.20,1.04,lambda x:x),(b32,0.,lambda x:ei(x,2.6))])
def tline(t):
    o=TL(pps(t),Tc(t),ht(t),nl(t),hw(t),tilt(t));e=apart(t)
    if e:o.z={r:XZ[r]*e for r in ROW};o.ex=e
    return o
# ------------------------------------------------------------------ camera: drifting poses that melt into each other, never at rest
#   start  melt  x  y  z  dist  yaw pitch roll  f  sx  sy    -> the same at the end of the drift
CAMS=[(0.0,0.,3.5,(0,-330,0,2090,-7,2.0,0,2000,540,960),(0,-330,0,1890,5,-1.5,0,2000,540,960)),
      (3.12,1.50,5.7,(0,-300,60,2560,8,10,0,2000,540,975),(-6,-318,80,2340,-5,12,0,2000,540,965)),
      (5.42,1.45,D0+.1,(-30,-295,90,2200,-4,12.5,0,2000,540,960),(-60,-240,130,2175,-13,17.5,-.4,2000,540,960)),
      (D0-.05,1.20,D1,(60,60,230,1660,-32,25,-2,1700,560,1060),(110,90,230,1520,-24,27,-2,1700,560,1050)),
      (D1-.25,.95,KB,(10,196,250,990,-8,33,0,1900,540,925),(-10,200,250,890,6,36,0,1900,540,915)),
      (KB+.02,.90,b24,(-28,-225,90,2440,-13,13,0,2000,540,975),(-30,-205,90,2330,-4,14.5,0,2000,540,975)),
      (b24-.26,1.10,b25-.1,(-150,-70,330,1240,56,13,3,1500,590,1230),(-110,-90,330,1040,36,10,2,1500,560,1230)),
      (b25-.36,1.20,b26,(0,-95,230,1560,-17,19,0,1900,540,1050),(10,-90,230,1470,-4,21,0,1900,540,1050)),
      (b26-.15,1.00,bT,(-10,290,390,1010,20,21,2,1750,540,1090),(20,300,395,940,-10,25,-1,1750,540,1080)),
      (bT-.32,1.20,b29,(6,-222,90,2360,13,13,0,2000,540,975),(-20,-226,100,2280,-11,14,0,2000,540,970)),
      (b29-.42,1.25,b31,(-18,-335,85,2520,9,11,0,2000,540,1035),(-14,-292,90,2350,-7,12.5,0,2000,540,1035)),
      (b31-.12,1.75,b32,(0,-250,120,2480,-29,20,-2,2000,540,985),(0,-260,120,2390,-20,21,-2,2000,540,985)),
      (b32-.30,1.25,b33+.4,(-250,-95,170,1900,-48,24,-6,1900,560,1010),(-60,-80,180,1740,-40,25,-5,1900,545,1010)),
      (b33+.05,1.85,b34+.6,(120,-90,180,1800,-22,27,-3,1900,540,1010),(190,-90,170,1890,13,25,2,1900,540,1010)),
      (b34+.05,1.75,b35,(0,-240,90,2480,8,15,0,2000,540,975),(0,-300,80,2560,2,14,0,2000,540,965)),
      (b35-.10,1.5,b36,(0,-330,40,2620,-9,15,0,2000,540,965),(0,-380,20,2420,5,11,0,2000,540,960)),
      (b36+.07,2.52,b37,(0,-604,0,1000,0,0,0,2000,540,960),(0,-604,0,1000,0,0,0,2000,540,960))]
def pose(t):
    o=None
    for s,m,e,A,Z in CAMS:
        if t<s and o is not None:break
        k=clamp((t-s)/(e-s),-.1,1.25);p=[lerp(a,z,k) for a,z in zip(A,Z)];p[3]=math.log(p[3])
        o=p if o is None or m==0 else [lerp(a,z,ss5((t-s)/m)) for a,z in zip(o,p)]
    o=list(o);o[3]=math.exp(o[3]);return o
def shake(t):          # the big hits move the camera a little
    a=0.
    for h,g in((0.,9.),(4.,5.),(b20,6.),(b21,6.),(b22,8.),(b24,9.),(b26,5.),(b30,7.),(b32,11.)):
        if 0<=t-h<.6:a+=g*math.exp(-(t-h)*8)*math.sin((t-h)*62)
    return a
def camera(t):p=pose(t);k=shake(t);o=Cam(p[0],p[1],p[2],p[3],math.radians(p[4]),math.radians(p[5]),math.radians(p[6]+k*.045),p[7],p[8]+k*.5,p[9]+k);o.dist=p[3];o.yaw=p[4];o.pitch=p[5];return o
# ------------------------------------------------------------------ panels in space
def away(t):          # the camera flies off along the timeline and comes back: the panels stay where they were
    return keys(t,[(D0+.12,0.),(D0+1.20,-3400.,lambda x:ei(x,2.2)),(KB-.02,-3400.),(b23+.05,0.,lambda x:eo(x,2.6))])
def monx(t):return away(t)+keys(t,[(3.95,0.),(5.10,-290.),(b24-.14,-290.),(b24+.6,-250.,ss5),(b25-.47,-210.),(b25+.45,-20.,ss),(b26-.2,-10.),(b26+.6,-290.,ss5),(ZO,-290.),(ZO+1.6,0.)])
def msc(t):return keys(t,[(b24-.14,1.),(b24+.6,.60,ss5),(b25-.30,.60),(b25+.47,.49,ss5),(b26-.2,.50),(b26+.6,1.,ss5),(ZO,1.),(ZO+1.7,.60,ss5),(b32-.2,.60),(b32+1.0,.64,ss5),(b34+.4,.66),(b35+.9,.88,ss5),(b36,.90),(b36+1.37,1.,ss5)])
def mrot(t):return math.radians(keys(t,[(b24-.1,0.),(b24+.9,34.),(b25-.37,22.),(b25+.65,0.),(ZO,0.),(ZO+1.7,-14.),(b32-.2,-10.),(b32+1.0,-30.),(b33+.8,-27.),(b34+.4,2.),(b35-.3,0.)]))          # the monitor turns towards the camera
def mlift(t):return keys(t,[(ZO,0.),(ZO+1.7,520.),(b32-.15,530.),(b32+.9,74.),(b34+.2,74.),(b35+.7,70.),(b36+.02,70.),(b36+1.37,0.)])
def monitor_plane(t):
    x=monx(t);s=msc(t);w=keys(t,[(TO+.36,0.02),(TO+1.20,1.,lambda q:eo(q,4))])*s;a=mrot(t);U=np.array([math.cos(a),0,-math.sin(a)]);return Plane(np.array([x,-40-mlift(t)-MH*s,0.])-U*MW/2*w,U*w,(0,s,0)),w
def side_plane(t):          # hinged on the monitor's right edge, like a door
    q=keys(t,[(TO+.66,0.),(TO+1.75,1.,lambda x:back(x,.9)),(b24-.16,1.),(b24+.30,0.,lambda x:ei(x,2)),(b26-.10,0.),(b26+.75,1.,lambda x:back(x,.8)),(b31-.06,1.),(b31+.90,0.,lambda x:ei(x,2))]);a=math.radians(96*(1-q));x=monx(t)+MW/2+20;return Plane((x,-40-LH,2),(math.cos(a),0,math.sin(a)),(0,1,0)),q
TABC=[bT-.24,bS-.18,b29-.16,b30-1.10];HT0=b30-.58          # the mouse opens Speed; the panel turns to Transitions, to Colour and to Text with the work itself; HT0: the title card is picked
def tabpos(t):return keys(t,[(b25,0.),(b25+.5,1.)]+[k for i,x in enumerate(TABC) for k in((x,1.+i),(x+.34,2.+i))])
# ------------------------------------------------------------------ the library: fifteen opening cards first, then every other clip
HOOK15=['a2_talk','a5_gmi','a4_m2','a6_step','a5_tkc','a5_kpt','a5_jakim','p_meet','a5_era','a2_sign','a5_usim','a6_talk','a5_ml','a5_smnyih','a5_uis']
ORDER=[next(i for i,s in enumerate(SHOTS) if s['id']==k) for k in HOOK15]
ORDER+=[i for i,s in enumerate(SHOTS) if i not in ORDER and s['kind']=='shot'];CELL={i:k for k,i in enumerate(ORDER)}
SRCD=json.load(open(os.path.join(AS,'srcdur.json'))) if os.path.exists(os.path.join(AS,'srcdur.json')) else {}
def srcdur(i):return SRCD.get(str(SHOTS[i]['src']),0)
def dtext(i):d=srcdur(i);return 'Photo' if SHOTS[i]['still'] else f'{int(d)//60}:{int(d)%60:02d}' if d else ''
WHEEL=[5.56,5.70,5.84,5.98,6.12]          # five turns of the mouse wheel bring the first shots of the film into view
def scroll(t):return sum(LIBY/5*eo(ramp(t,x,x+.26),2.6) for x in WHEEL)+keys(t,[(D0-.2,0.),(D0+.9,2300.,ss)])
LIBY=1058.
def still_t(i,k=.45):s=SHOTS[i];return lerp(s['t0'],s['t1'],k)
def live(i,t):s=SHOTS[i];d=s['t1']-s['t0']-.10;return s['t0']+.05+(t%(2*d) if t%(2*d)<d else 2*d-t%(2*d))          # a clip playing back and forth inside its own length
# ------------------------------------------------------------------ the mouse: the editor nobody sees. Every click of it starts something
PICK=[FIRST[0][1]-.62,FIRST[1][1]-.62]                  # the first two clips are clicked in the library
GRP=WL-.50                                              # the group of studio clips is clicked
HOOKC=b26+BT                                            # the opening music is cut here, on the beat ...
FADE=(HOOKC+.20,HOOKC+.56)                              # ... and its new end is drawn into a fade
PLAY=b32-.46                                            # the play button, just before the drop
# ================================================================== drawing
BACK=[None]          # what lies behind everything: light, far film strips and air; painted once per frame by glow.py
def backdrop(c,cam,t,a=1.):
    X,Y,Z=cam.pt([(-500,-900,-1500),(700,-200,-1300)])
    lit(c,glow('#24384f',1.3),X[0]-1500,Y[0]-1300,3000,2600,.42*a);lit(c,glow('#4a3414',1.3),X[1]-1300,Y[1]-1200,2600,2400,.40*a)
def seg(c,cam,A,Z,w=3.6,a=1.,g=1.,f0=0.,f1=0.):          # glowing gold line between two points in space
    X,Y,D=cam.pt([A,Z])
    if (D<20).any():return
    dx,dy=X[1]-X[0],Y[1]-Y[0];L=math.hypot(dx,dy)
    if L<1:return
    c.save();c.translate(float(X[0]),float(Y[0]));c.rotate(math.degrees(math.atan2(dy,dx))-90)
    if g>0:softbeam(c,-120*g,0,240*g,L,GOLD,2.6,a*.30*g,f0,f1);softbeam(c,-22,0,44,L,GOLD,2.0,a*.55,f0*.7,f1*.7)
    if f0 or f1:c.drawRect(R(-w/2,0,w,L),grad(0,0,0,L,[(GOLDL,0 if f0 else a),(GOLDL,a),(GOLDL,a),(GOLDL,0 if f1 else a)],[0,min(f0*.45/L,.49),1-min(f1*.45/L,.49),1]))
    else:c.drawRRect(rr(-w/2,0,w,L,w/2),P(GOLDL,a))
    c.restore()
def picture(c,im,w,h,a=1.,flash=0.,r=9,edge=.16,name=None,dur=None):          # a clip as a card
    q=rr(0,0,w,h,r);c.drawRRect(q,P('#1a1d22',a));c.save();c.clipRRect(q,True);iw,ih=im.width(),im.height();k=max(w/iw,h/ih);sw,sh=w/k,h/k;c.drawImageRect(im,R((iw-sw)/2,(ih-sh)*.35,sw,sh),R(0,0,w,h),SAMP,skia.Paint(Alphaf=a))
    if dur:c.drawRect(R(0,h-52,w,52),grad(0,h-52,0,h,[('#000000',0),('#000000',.7*a)]));text(c,dur,w-9,h-11,21,INK,a,UIB,tn=True,al=1)
    if flash>0:c.drawRect(R(0,0,w,h),P('#fff6df',min(flash,1)*a))
    c.restore();c.drawRRect(rr(.7,.7,w-1.4,h-1.4,r),P('#ffffff',edge*a,w=1.4))
# ---------------------------------------------------- scene 1: the title and the fifteen opening cards
#      x     y     z   size yaw roll   (measured from the middle of the frame; the band in the middle belongs to the title, the gold line has its own gap)
SPOT=[(-134,-425,90,.96,5,-1.5),(131,478,70,.97,-5,1.5),(392,-440,-40,1.03,-13,2),(-388,492,-30,1.02,13,-2),(140,-768,-90,1.05,-4,1),(-398,-778,-60,1.04,14,-2),(-137,812,-60,1.03,5,-1),(136,-418,40,.98,-5,1.5),
      (-392,-428,30,.99,13,1.5),(390,826,-50,1.03,-13,-1.5),(-390,838,20,1.0,13,1.5),(400,-782,30,1.0,-14,1.5),(388,484,20,1.0,-13,-2),(-140,-776,-20,1.02,5,1),(134,822,-10,1.01,-5,1)]
IDLY=[.015*((k*7)%15)/1.6 for k in range(15)]          # they do not all leave at once
def beatstep(t,n=4,d=5.2):return sum(1-math.exp(-(t-h*BT)*d)*math.cos((t-h*BT)*9) if t>=h*BT else 0. for h in range(1,n+1))          # one soft push on every beat
def beatkick(t,n=4,d=5.5):return sum(math.exp(-(t-h*BT)*d) if t>=h*BT else 0. for h in range(1,n+1))
def intro_pose(k,t):          # thrown out of the middle on the first beat; every following beat pushes the rows on, above to one side, below to the other
    x,y,z,s,yw,ro=SPOT[k];a=max(t+.13-IDLY[k],0.);e=1-(1-clamp(a/.66))**3.6;o=1+.075*math.sin(math.pi*clamp((a-.30)/.55))*(1-clamp((a-.30)/.55));g=1+.016*a;sd=(1 if y<0 else -1)*(1 if abs(y)<600 else -1);kk=beatkick(t)
    C=np.array([lerp(0,x*o*g+sd*(20*beatstep(t)-40),e),-330+lerp(0,y*o*g,e),lerp(-900,z+26*a+64*kk*(1 if k%2 else .45),e)]);sp=(1-e)
    return C,rot(math.radians(yw*(1-.10*a)+3*math.sin(t*.8+k)+(7*kk if x<0 else -7*kk)*.5+sp*(150 if k%2 else -150)),math.radians(2*math.sin(t*.7+k*2)+sp*40),math.radians(ro+sp*(50 if k%3 else -60))),194*s*lerp(.42,1,e),345*s*lerp(.42,1,e)
def cardpose(k,t,side):          # where card k is, how it is turned and how large it is; s: how far it is on its way into the library
    s=ramp(t,cgo(k),cin(k));C,M,w,h=intro_pose(k,min(t,cin(0)))
    if s>0:
        e=ss5(s);x,y=cellpos(k,0);Z=side.at(x+CW/2,y+CH/2,1);C=C*(1-e)+Z*e+np.array([0,-60,330])*math.sin(math.pi*e)*(1-.3*e);M=slerp(M,np.stack([side.U,side.V,side.N],1),e);w,h=lerp(w,CW,e),lerp(h,CH,e)
    return C,M,w,h,s
def cards(c,cam,t):
    L=[];side,_=side_plane(t)
    for k in range(15):
        if t+.13-IDLY[k]<=0:continue
        C,M,w,h,s=cardpose(k,t,side)
        if s<1:L.append((float((C-cam.C)@cam.F),k,C,M,w,h))
    kk=beatkick(t)
    for d,k,C,M,w,h in sorted(L,key=lambda q:-q[0]):
        i=ORDER[k];pl=card(C,M,w,h);a=t+.13-IDLY[k];q=t-k*ST16;fl=.85*math.exp(-a*7)+(.50*math.exp(-q*8) if 0<=q<1 else 0)+(.10*kk if t<TO else 0)          # fifteen camera shutters in the recap's own sound: one card for each
        with on(c,cam,pl):shadow(c,4,12,w-8,h-6,34,.55*clamp(a/.1));picture(c,pic('clean',int(live(i,t+k)*30),1),w,h,1.,fl,edge=.24);c.drawRRect(rr(.8,.8,w-1.6,h-1.6,9),P(GOLD,clamp(.95*math.exp(-a*2.2)+.45*kk+(.9*math.exp(-q*5) if 0<=q<1 else 0)),w=2.6,blend=ADD))
TT=[('BEHIND',162,-24),('THE EDIT',138,128)]
def title_open(t):return 1-ss5(ramp(t,TO,TO+.32))
def title(c,cam,t,letters=False):
    if t>TO+.36:return
    op=title_open(t);w=lerp(3,560,op);kz=1-expo(t/.50);z=170*kz+26*beatkick(t);X0,_,D0_=cam.pt([(0,-330,z+20)]);pl=Plane(((W/2-float(X0[0]))*float(D0_[0])/cam.f*kz,-330,z+20),(1,0,0),(0,1,0));fl=math.exp(-t*5.5)          # whole and centred from the very first frame, which is often the cover
    if letters:
        X,Y,D=cam.pt([pl.at(-w,-330),pl.at(w,-330),pl.at(w,370),pl.at(-w,370)]);c.save();c.clipPath(poly([(float(a),float(b_)) for a,b_ in zip(X,Y)]),True);sw=(t-.10)%BT/BT
        for j,(s,z_,y) in enumerate(TT):
            with on(c,cam,pl.lift(-2)):text(c,s,0,y+8,z_,'#000000',.55,DISP,al=.5)
            solid(c,cam,pl,s,0,y,z_,DISP,depth=58,n=20)
            with on(c,cam,pl.lift(1)):
                if fl>.02:text(c,s,0,y,z_,GOLDL,min(fl*1.2,1),DISP,al=.5)
                sheen(c,s,0,y,z_,DISP,(sw-.08*j)*1.25,.85)
        e=eo(ramp(t,.30,.85))
        if e>0:
            with on(c,cam,pl):text(c,'How my 2026 recap was created',0,211+18*(1-e),62,'#000000',.5*e,SER,al=.5);text(c,'How my 2026 recap was created',0,208+18*(1-e),62,INK,e,SER,al=.5)
        c.restore();return
    if op<1:
        with on(c,cam,pl):
            for q in(-1,1):softbeam(c,q*w-60,-250,120,545,GOLD,2.4,.55,110,110);softbeam(c,q*w-20,-240,40,525,GOLD,2.0,.9,70,70);c.drawRect(R(q*w-1.7,-235,3.4,515),grad(0,-235,0,280,[(GOLDL,0),(GOLDL,1),(GOLDL,1),(GOLDL,0)],[0,.12,.88,1]))
    up=lerp(0,-215,op);dn=lerp(0,275,op);g=.65+1.6*fl+.5*beatkick(t);fd=150*op;seg(c,cam,(0,-330-1500,0),(0,-330+up,0),3.4,.95,g,0,fd);seg(c,cam,(0,-330+dn,0),(0,-330+1500,0),3.4,.95,g,fd,0)
def seam(c,cam,tl,t):          # the line drops onto the timeline and becomes the playhead
    if not TO+.32<=t<4.10:return
    k=ss5(ramp(t,TO+.42,4.));A=np.array([0,-1830,0.])*(1-k)+tl.pl.at(tl.u(1.9),0,3)*k;Z=np.array([0,1170,0.])*(1-k)+tl.pl.at(tl.u(1.9),tl.V,3)*k;fl=math.exp(-max(t-5*BT,0)*5);seg(c,cam,A,Z,3.8+4*fl,1,1+1.1*fl)
    X,Y,_=cam.pt([(0,-330,0)]);lit(c,glow('#FFE7AE',2.0),X[0]-800,Y[0]-900,1600,1800,.34*fl)
# ---------------------------------------------------- monitor picture
STG=functools.lru_cache(5)(lambda n,k:toimg(reel(n).raw(k)))
_mv={}
def master(n):          # frames of the finished recap at full size, read straight from the delivered file
    if 'n' not in _mv or n<_mv['n'] or n>_mv['n']+90:
        import subprocess
        if 'p' in _mv:_mv['p'].kill()
        _mv['p']=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',f'{n/30-.004:.4f}','-i',MASTER,'-vf','scale=in_color_matrix=bt709,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE);_mv['n']=n-1
    while _mv['n']<n:_mv['f']=np.frombuffer(_mv['p'].stdout.read(W*H*3),np.uint8).reshape(H,W,3);_mv['n']+=1;_mv['i']=toimg(_mv['f'])
    return _mv['f'],_mv['i']
MASTER=os.path.join(WK,'out','Dr_Azren_2026_A_Year_of_Impact_v13.mp4')
NSW=12;SWEEP=[next(i for i,s in enumerate(SHOTS) if s['t0']<=min((k+.5)/NSW*113.6,106.6)<s['t1']) for k in range(NSW)]
def sweep_T(t):          # one real moment per beat while the line crosses the whole film
    k=int(clamp(int((t-b32)/BT+1e-6),0,NSW-1));i=SWEEP[k];s=SHOTS[i];a=(t-b32)-k*BT;return clamp(s['t0']+.10+a if s['t1']-s['t0']<.9 else lerp(s['t0'],s['t1'],.22)+a,s['t0']+.02,s['t1']-.04)
def screen(t,nf):
    """what the preview monitor shows; nf: this film's frame number at 30 fps, so pictures change exactly with the music"""
    T=T0+nf/30;n=int(T*30+.3)
    if t<4.45:return None,0.,{}
    if t<PICK[0]:return pic('clean',int(live(ORDER[0],t)*30),1),Tp(t),dict(lum=eo((t-4.45)/.35))
    if t<D0+.30:i=0 if t<PICK[1] else 1;return pic('clean',int(live(i,t-PICK[i])*30),1),Tp(t),{}
    if t<D1+.04:return pic('clean',int(clamp(still_t(max((i for i in LAND if LAND[i]<=t and i>1),key=lambda i:LAND[i],default=2))*30,0,3399)),1),front(t),{}
    if t<WL-.02:return pic('hall',int(clamp(src_t(t)*15,0,539)),1),Tp(t),{}
    if t<b24-.002:q=wallT(nf/30);return STG('grade',int(clamp(q*30+.3,1282,1360))),q,dict(lum=.22+.78*ramp(t,WL,WL+.14))
    if t<b26:return STG('cut',int(clamp(n,1922,2091))),T,{}          # the new shot from its first picture, on the beat
    if t<bT:q=Tp(t);return pic('clean',int(clamp(q,0,113)*30),1),q,{}
    if t<b29:return STG('trans',int(clamp(n,2182,2401))),T,{}          # starts with the shot that begins on this beat
    if t<b29+1.9:q=wipe_q(t);return STG('trans',int(clamp(n,2080,2401))),T,dict(wipe=(STG('grade',int(clamp(n,2238,2401))),q)) if q>0 else {}
    if t<TLAND-.002:return STG('grade',int(clamp(n,2238,2446))),T,{}          # the title is not in the picture before it lies on its track
    if t<b32-.06:return STG('film',int(clamp(n,2318,2569))),T,{}
    if t<b35:q=sweep_T(max(t,b32));return STG('sweep',int(q*30)),Tp(t),{}
    return master(int(clamp(n,2801,3201)))[1],T,{}
WA,WZ=b29+.06,b29+1.50
def wipe_q(t):return keys(t,[(WA,0.),(WZ,1.,lambda x:ss(x))])          # the mouse draws the line across the picture
# ---------------------------------------------------- clips on the timeline
def flat(T,t):          # True while this part of the film still waits for its colour grade
    if t<b24-.1 or t>b30:return False
    return abs(T-Tp(t))>grade_r(t)
def grade_r(t):q=wipe_q(t);return -1. if q<=0 else 2.6*q+130*ei(ramp(t,b29+1.35,b29+2.6),2)
OFFS={51:(.17,-.10),52:(-.12,.13),53:(.15,-.14),54:(-.16,.12)}          # start of clip i, end of the clip before it: a little off, until the beat pulls both into place
RIP=[(SHOTS[i]['t0']-T0,SHOTS[i]['t0']) for i in OFFS]          # every such cut sends a wave through its neighbours
def ripple(u,tl,t):
    o=0.
    for tb,Tb in RIP:
        q=t-tb
        if 0<=q<.62:d=abs(u-tl.u(Tb));o+=46*math.exp(-((d-1500*q)/120)**2)*(1-q/.62)**1.4
    return o
def edge(i,t):          # drawn start and end of clip i
    s=SHOTS[i];a,z=s['t0'],s['t1']
    if b24-.2<t<b26+.4:
        for j,w in((i,0),(i+1,1)):
            if j in OFFS:
                tb=SHOTS[j]['t0']-T0;d=OFFS[j][w]*(1-spring(t-tb+.03,3.6,14))
                if w==0:a+=d
                else:z+=d
    if i in(0,1):          # just placed: too long, then trimmed to length
        L=LAND[i];k=ss5(ramp(t,L+.08,L+.42 if i==0 else L+.30));z=a+lerp((s['t1']-a)*1.8,s['t1']-a,k)
    return a,z
def lifted(s,T,t):          # clips rise under the passing playhead, like keys
    if not b32-.05<t<b35+.3:return 0.
    m=(s['t0']+s['t1'])/2;return 46*math.exp(-((T-m)/3.0)**2)*ramp(t,b32,b32+.3)*(1-ramp(t,b35-.1,b35+.3))
# in the last bars every clip leaves its place and joins the ring around the screen
def gone(i):return b35+.02+.62*abs(hsh(i,7))+.30*(i/len(SHOTS))
@functools.lru_cache(200)
def tone(i):          # the main colour of clip i, as light
    a=reel('clean').raw(int(still_t(i)*30),4).reshape(-1,3).astype(float);w=a.max(1)-a.min(1)+8;m=(a*w[:,None]).sum(0)/w.sum();m=m*225/max(m.max(),40);return '#%02x%02x%02x'%tuple(int(clamp(q,0,255)) for q in m[::-1])
def spillon(c,tl,t,A,Z,lift=8):          # the light of the clips on the desk under them
    v,h=tl.v['v1'];q=[]
    for i,s in enumerate(SHOTS):
        if t<LAND[i] or s['kind']!='shot' or s['t1']<A or s['t0']>Z or t>=gone(i):continue
        u,w=tl.u(s['t0']),(s['t1']-s['t0'])*tl.pps;k=ramp(t,LAND[i],LAND[i]+.25);H_=min(1.5*h,300);lit(c,glow(tone(i),1.5),u-w*.35,v+h*.55-H_*.35,w*1.7,H_*1.7,.42*k)
def clips(c,cam,tl,t,T,A,Z):
    v,h=tl.v['v1'];
    if tl.pps>30 and tl.ex<.02:
        with on(c,cam,tl.pl):spillon(c,tl,t,A,Z)
    ST.FLAT=(lambda q:flat(q,t)) if b24-.1<t<b30 else None;zr=tl.z['v1']
    for i,s in enumerate(SHOTS):
        L=LAND[i]
        if t<L or s['kind']=='black' or t>=gone(i):continue
        a,z=edge(i,t)
        if z<A or a>Z:continue
        w=(z-a)*tl.pps-min(2.,(z-a)*tl.pps*.12);q=t-L;fl=(.62 if i<2 else .30)*math.exp(-q*(9 if i<2 else 14)) if q<.5 else 0;up=9+26*math.exp(-q*9)*math.cos(q*16) if q<.6 else 9;up+=lifted(s,T,t)+zr+ripple(tl.u((a+z)/2),tl,t);on_=s['t0']<=T<s['t1'] and t>b24
        if b25-.1<t<b26+.5 and i in OFFS:fl=max(fl,.34*math.exp(-max(t-(s['t0']-T0),0)*9)*(t>=s['t0']-T0))
        if b32<t<b35:fl=max(fl,.55*math.exp(-((T-(s['t0']+s['t1'])/2)/1.6)**2)*(T>s['t0']))
        slab(c,cam,Plane(tl.pl.at(tl.u(a)+min(1,w*.06),v,up),tl.pl.U,tl.pl.V),w,h,min(9+zr*.02,up),vclip(w,h,s['name'],shotfilm(s,2 if h<200 else 1),a if i>1 or t>D0+1.2 else s['t0'],tl.pps,sel=float(on_)*(1 if tl.pps>30 else 0),flash=fl))
        if i in(0,1) and t<LAND[i]+.62 and t<D0+.5:
            k=ramp(t,L+.01,L+.08)*(1-ramp(t,L+.44,L+.60) if i==0 else 1-ramp(t,L+.30,L+.42))
            with on(c,cam,tl.pl.lift(13)):
                c.save();c.translate(tl.u(a),v);handles(c,w,h,k,.35,1.);c.restore()
                if k>.02:aq,zq=edge(i,math.floor(t*30+1e-6)/30);pill(c,tl.u(z)-6,v-24,f'{zq-aq:.1f} s',26,k)
    ST.FLAT=None
def layers(c,cam,tl,t,T,A,Z):          # upper video tracks, each on its own level
    lift=keys(t,[(WL-.2,0.),(WL+.06,1.),(b24-.24,1.),(b24+.04,0.)]);h0=tl.v['ov'][1]
    if h0<8:return
    ST.FLAT=(lambda q:flat(q,t)) if b24-.1<t<b30 else None
    for j,l in enumerate(LAY):
        L=LLAND[l['id']]
        if t<L or l['t1']<A or l['t0']>Z or l['lane']>=tl.nl-.02 or t>=gone(100+j):continue
        v,h=tl.lane(tl.nl-1-l['lane']) if tl.nl>4 else tl.lane(max(0,2-l['lane']) if l['id'][0]=='s' else l['lane']%3)
        if l['id'][0]=='w' and tl.nl<=14.5 and l['lane']>2:continue
        w=(l['t1']-l['t0'])*tl.pps-1;q=t-L;fl=.9*math.exp(-q*9) if q<.6 else 0;up=6+lift*(12+l['lane']*14)+tl.z['ov'];slab(c,cam,Plane(tl.pl.at(tl.u(l['t0']),v,up),tl.pl.U,tl.pl.V),w,h,min(8,h*.3),vclip(w,h,l['name'],layfilm(l),l['t0'],tl.pps,'ov',asp=352/376 if l['id'][0]=='w' else 1080/636,flash=fl))
    ST.FLAT=None
HSND=np.load(os.path.join(AS,'hallsnd.npy'));EAT=2700.          # level of the hall's own sound; how fast a piece that goes is eaten away
def scrub(c,cam,tl,t):          # the frame under the line, shown large beside it while the editor runs through a long recording
    k=eo(ramp(t,D1+.20,D1+.55))*(1-ei(ramp(t,KB-.02,KB+.18),2))
    if k<=.02:return
    a=math.radians(-13);w=lerp(118,176,k);h=w*16/9;M=np.stack([cam.R*math.cos(a)+cam.F*math.sin(a),cam.D,-cam.F*math.cos(a)+cam.R*math.sin(a)],1);C=tl.pl.at(0,tl.v['v1'][0]-14,18)+cam.R*(w/2+30)-cam.D*(h/2+4+30*(1-k));fl=max([math.exp(-(t-x)*9) for x in CUTT if t>=x],default=0.)
    with on(c,cam,card(C,M,w,h)):
        shadow(c,5,14,w-10,h-6,36,.6*k);c.drawPath(poly([(1,h-40),(-15,h-27),(1,h-14)]),P(GOLD,.9*k));picture(c,pic('scrub',int(clamp(src_t(t)*15,120,408)),1),w,h,k,.12*fl,10,.3);c.drawRRect(rr(.8,.8,w-1.6,h-1.6,10),P(GOLD,(.75+.25*fl)*k,w=2.6))
# the long hall recording and its pieces
def raw(c,cam,tl,t,A,Z):          # the long hall recording and its pieces
    if not D1-.12<t<KB+.70:return
    v,h=tl.v['v1'];n=sum(t>=x for x in CUTT);Bn=[0.]+CUTS_+[35.9];drop=eo((t-D1+.10)/.34,3);get=lambda T:pic('hall',int(clamp(int((T-RAW0)*15/3)*3,0,537)),1)
    for j in range(n+1):
        a,z=Bn[j],Bn[j+1] if j<n else 35.9;keep=j%2==1;t0=CUTT[min(j,NC-1)];q=t-t0;dx=dv=up=eat=0.;al=1.;ro=0.;sel=0.
        if j<n or j==NC:
            if keep:sel=1.
            elif q>0:
                eat=EAT*max(q-.02,0)
                if eat>900:continue
        if keep and t>KB:          # the kept pieces close up, then leave for their places in the film
            e=eo(ramp(t,KB,KB+.20),4);tot3=Bn[4]-Bn[3];tgt={3:Bn[4]-tot3,1:Bn[4]-tot3-(Bn[2]-Bn[1])}[j];start=tgt if j==3 else tgt-2.9
            a0=lerp(start,tgt,e);dx=(a0-a);g=ei(ramp(t,KB+.22,KB+.56),2);dx-=g*26;up+=190*math.sin(math.pi*min(g*1.4,1))*g**.4;sel=1-ramp(t,KB+.20,KB+.30)*.6
        a_,z_=a+RAW0+dx,z+RAW0+dx
        if z_<A-1 or a_>Z+1:continue
        w=(z-a)*tl.pps-(3 if j<n else 0)-eat
        if w<20:continue
        pl=Plane(tl.pl.at(tl.u(a_)+1,v+dv,9+up+170*(1-drop)),tl.pl.U*math.cos(ro)+tl.pl.V*math.sin(ro),tl.pl.V*math.cos(ro)-tl.pl.U*math.sin(ro));u0=(A-a_)*tl.pps
        def face(cc,w=w,a=a,al=al,sel=sel):
            r=rr(0,0,w,h,9);cc.drawRRect(r,P(CO['v1'][1],al));cc.save();cc.clipRRect(r,True);cc.drawRect(R(0,0,w,28),P(mixc(CO['v1'][0],CO['v1'][1],.35),al));x=max(8,u0+90)
            if x<w-150:text(cc,'Royal forum',x,21,21,INK,al,UIB)
            cc.translate(2,29);strip(cc,w-4,h-32,get,a+RAW0,tl.pps,9/16,al,(u0-50,u0+(Z-A)*tl.pps+50));cc.restore();cc.drawRRect(rr(.8,.8,w-1.6,h-1.6,9),P('#ffffff',.2*al,w=1.2) if sel<=0 else P(GOLD,al*sel,w=5))
        hs=tl.v['a1'][1]-4
        def under(cc,w=w,a=a,al=al,sel=sel):          # the recording's own sound
            cc.drawRRect(rr(0,0,w,hs,8),P(CO['a3'][1],al));p,q_=max(u0-50,0),min(u0+(Z-A)*tl.pps+50,w)
            if q_-p>9:
                x=np.arange(p,q_,3.);k=np.clip(((a+x/tl.pps)*120).astype(int),1,len(HSND)-2);y=np.maximum(np.maximum(HSND[k-1],HSND[k]),HSND[k+1])**.8*hs*.40+.8;m=hs*.55;cc.drawPath(poly([(float(i),float(m-j_)) for i,j_ in zip(x,y)]+[(float(i),float(m+j_)) for i,j_ in zip(x[::-1],y[::-1])]),P(CO['a3'][0],.88*al))
            x=max(8,u0+90)
            if x<w-150:text(cc,'Hall sound',x,19,17,INK,.8*al,UIB)
            cc.drawRRect(rr(.8,.8,w-1.6,hs-1.6,8),P('#ffffff',.16*al,w=1.2) if sel<=0 else P(GOLD,al*sel,w=4))
        slab(c,cam,Plane(pl.at(0,h+7,-2),pl.U,pl.V),w,hs,9*al,under,a=al);slab(c,cam,pl,w,h,11*al,face,a=al)
        if keep and 0<=q<.5:
            with on(c,cam,pl.lift(1)):c.drawRRect(rr(0,0,w,h,9),P('#fff0c8',.09*math.exp(-q*9)))
    for k,x in enumerate(CUTT):blade(c,cam,tl.pl.lift(14),tl.u(RAW0+CUTS_[k]),v,h,t-x)
FD=lambda i:.60          # how long a clip is in the air
def frameof(pl):return np.stack([pl.U,pl.V,pl.N],1)
def flypos(i,q,tl,t):          # clip i on its way from the library to its place, q 0..1
    side,_=side_plane(t);v,h=tl.v['v1'];L=LAND[i];a,z=edge(i,L);w1=(z-a)*tl.pps-2;k=CELL.get(i)
    if k is None:k=len(ORDER)-3+i%3
    x,y=cellpos(k,scroll(L-FD(i)));y=clamp(y,-200,LH-60);A_=side.at(x+CW/2,y+CH/2,4) if L-FD(i)*(1-q)<D0+.45 and i<14 else None;Z=tl.pl.at(tl.u(a)+w1/2,v+h/2,12)
    if A_ is None:A_=Z+np.array([-760-260*hsh(i,3),-560-240*hsh(i,4),260+260*hsh(i,5)])
    e=eio(q,2.0) if i<2 else q**1.15*(.55+.45*q);P1=A_*.35+Z*.65+np.array([0,-120 if i<2 else -210,300. if i<2 else 160.]);C=(1-e)**2*A_+2*e*(1-e)*P1+e*e*Z
    M=slerp(frameof(side),frameof(tl.pl),ss(e*1.1))@rot(roll=math.radians((1-e)*e*(26 if i%2 else -22)));g=ss(ramp(q,.45,1.));return C,M,lerp(CW,w1,g),lerp(CH,h,g),g
def fly_clips(c,cam,tl,t):          # clips on their way from the library to their place
    o=[]
    for i,s in enumerate(SHOTS):
        L=LAND[i];d=FD(i)
        if i in KEEP+(WALL,) or s['kind']=='black' or not L-d<t<L:continue
        q=(t-L+d)/d;C,M,w,hh,g=flypos(i,q,tl,t);o.append((float((C-cam.C)@cam.F),i,C,M,w,hh,q,g))
    for dd,i,C,M,w,hh,q,g in sorted(o,key=lambda x:-x[0]):
        s=SHOTS[i];pl=card(C,M,w,hh)
        if not seen(cam,pl,0,0,w,hh):continue
        with on(c,cam,pl):
            shadow(c,6,16,w-12,hh-8,40,.5)
            if g<.5:picture(c,pic('clean',int(still_t(i)*30),1),w,hh,1,edge=.3,dur=dtext(i) if g<.1 else None);c.drawRRect(rr(0,0,w,hh,9),P(GOLD,.9*(1-g),w=3.4))
            else:vclip(w,hh,s['name'],shotfilm(s,2),s['t0'],tl.pps,flash=.25*(1-g))(c)
def wallpos(l,q,tl,t):          # a studio clip from its cell in the library, over the desk, onto its own level
    side,_=side_plane(t);v,h=tl.lane(tl.nl-1-l['lane']);w=(l['t1']-l['t0'])*tl.pps-1;x,y=wallcell(int(l['id'][1:]));A_=side.at(x+WCW/2,y+WCH/2,4);Z=tl.pl.at(tl.u(l['t0'])+w/2,v+h/2,18+l['lane']*14);e=eio(q,1.9);C=A_*(1-e)+Z*e+np.array([0,-90,300])*math.sin(math.pi*e);g=ss(ramp(q,.35,1.));return C,slerp(frameof(side),frameof(tl.pl),ss(e*1.15)),lerp(WCW,w,g),lerp(WCH,h,g),g
LFD=.46          # how long a studio clip is in the air
def fly_layers(c,cam,tl,t):
    d=LFD
    for l in LAY:
        L=LLAND[l['id']]
        if not L-d<t<L:continue
        q=(t-L+d)/d
        if l['id'][0]=='w':
            C,M,ww,hh,g=wallpos(l,q,tl,t)
            with on(c,cam,card(C,M,ww,hh)):shadow(c,4,12,ww-8,hh-4,30,.5);vclip(ww,hh,'',layfilm(l),l['t0'],tl.pps,'ov',asp=352/376,flash=.25*(1-g))(c);c.drawRRect(rr(0,0,ww,hh,min(9,hh*.3)),P(GOLD,.9*(1-g),w=3.2))
            continue
        e=q**1.5;v,h=tl.lane(max(0,2-l['lane'])) if tl.nl<=4 else tl.lane(tl.nl-1-l['lane']);w=(l['t1']-l['t0'])*tl.pps-1
        with on(c,cam,Plane(tl.pl.at(tl.u(l['t0']),v,6)+np.array([120,-300,200.])*(1-e),tl.pl.U,tl.pl.V)):vclip(w,h,l['name'],layfilm(l),l['t0'],tl.pps,'ov',a=clamp(q*3),asp=1080/636,flash=.2)(c)
# ---------------------------------------------------- sound
def genr(t):          # part of the film whose waveform has been drawn
    if t<b24+.12:return(1.,0.)
    a,z=T0+b24-.05,T0+t
    if t>b26-.5:q=ei(ramp(t,b26-.5,b26+.05),2)*130;a-=q;z+=q
    return a,z
def born(a):          # when each sound lands on its track
    if a['row']=='a1':return b24-.06
    if a['row']=='a2':return {11.35:b26+2*BT,15.55:b26+3*BT,19.34:b26+4*BT}[round(a['t0'],2)]          # each voice on a beat
    return b26+.42+1.45*clamp(a['t0']/24.)+(.08 if a['row']=='a5' else 0) if a['t0']<24 else b26+2.3+.8*clamp((a['t0']-24)/90)
def cityh(t):return keys(t,[(b24-.02,0.),(b24+.12,430.),(b25-.2,430.),(b25+.8,170.)])          # how high the music stands
def lowcity(t):return ss5(ramp(t,bT+.15,bT+.80))*(1-ss5(ramp(t,b31+.05,b31+.65)))          # it stays on its track, small, under the picture work
def sound(c,cam,tl,t,T,A,Z):
    if t<b24-.3:return
    g=genr(t);stand=t<b26-.30;zr=tl.z;hk=[a for a in AUD if a['bus']=='hook'];ms=[a for a in AUD if a['bus']=='score']
    for a,part in [(a,'side') for a in hk]+[(a,'') for a in ms]+[(a,'face') for a in hk]+[(a,'') for a in AUD if a['bus'] not in('hook','score')]:          # the opening music lies over the soundtrack, but its edge never covers the soundtrack's name
        if a['t1']<A or a['t0']>Z:continue
        L=born(a);v,h=tl.v[a['row']];t0,t1=a['t0'],a['t1'];fin=fout=0.;two=ramp(t,b26,b26+.60)*(1-ramp(t,bT-.24,bT+.30));fall=0
        if a['row']=='a1':
            if t<L-.24:continue
            up=8+520*(1-ei(ramp(t,L-.24,L),2)) if t<L else 8+18*math.exp(-(t-L)*9)*math.cos((t-L)*22);H=h
            if two>0:H=h*(1-.5*two)-2*two;v+=(h-H)*two if a['bus']=='score' else 0
            if a['bus']=='hook':
                raw_=19.6;fout=1.9*ss(ramp(t,*FADE))
                if t<b26-.01 or t>bT:raw_=14.97;fout=1.9
                if t<HOOKC:t1=raw_
                if t>=HOOKC and t<HOOKC+.6 and b26<t<bT and part=='face':          # the part after the cut drops away
                    q=t-HOOKC;w=(19.6-14.97)*tl.pps;pl=Plane(tl.pl.at(tl.u(14.97)+3+30*q,v+900*q*q,10-80*q),tl.pl.U*math.cos(.25*q)+tl.pl.V*math.sin(.25*q),tl.pl.V*math.cos(.25*q)-tl.pl.U*math.sin(.25*q));al=1-ramp(q,.12,.5)
                    if al>0:slab(c,cam,pl,w,H,8*al,aclip(w,H,'',HOOKX,14.97,tl.pps,'a1',REF['hook'],a=al),a=al)
            if a['bus']=='score':fin=.55*ss(ramp(t,FADE[0]+.12,FADE[1]+.12)) if t<bT else .27
            w=(t1-t0)*tl.pps;A0=max(t0,A-1);W1=min(t1,Z+1)-A0;fl=.5*math.exp(-(t-L)*7) if L<=t<L+.7 else 0;ar=ss(ramp(t,L-.24,L-.08))
            if A0>t0:fin=0.
            if t1>Z+1:fout=0.
            nm='Soundtrack' if a['bus']=='score' else 'Opening music' if tl.pps>40 else ''
            if tl.pps<30:
                if a['bus']=='hook':t1=min(t1,12.8);W1=min(t1,Z+1)-A0;fout=0.
                else:t0=12.8;A0=max(t0,A-1);W1=min(t1,Z+1)-A0;fin=0.
                if W1<=0:continue
            slab(c,cam,Plane(tl.pl.at(tl.u(A0),v,up+zr['a1']),tl.pl.U,tl.pl.V),W1*tl.pps,H,min(up,8),aclip(W1*tl.pps,H,nm if A0==t0 or tl.pps<40 else '',HOOKX if a['bus']=='hook' else TK['score'],A0,tl.pps,'a1',REF[a['bus']],gen=g,flash=fl,fin=fin,fout=fout,sel=float(b26+.45<t<FADE[1]+.12 and a['bus']=='hook'),a=ar),side='#0a2320',part=part,a=ar)
            if ar<1 or t<L+.25:ribbon(c,cam,tl.pl.lift(up+10).at(np.linspace(-tl.hw,tl.hw,40)[:,None],v),9,TEAL,.9*ar*(1-ramp(t,L,L+.25)),'#E8FFFA',edge=np.ones(40)*.9)
            if t>=b26 and part=='face' and t<bT:blade(c,cam,tl.pl.lift(14),tl.u(14.97),v,H,t-HOOKC)
            continue
        if t<L-.22:continue
        q=ramp(t,L-.22,L);up=6+150*(1-eo(q,2)) if t<L else 6+12*math.exp(-(t-L)*10);al=clamp(q*2.5);w=(t1-t0)*tl.pps
        fd={'a3':(.4,.7),'a2':(.04,.25)}.get(a['row'],(0,0));k=ramp(t,L+.05,L+.3)
        slab(c,cam,Plane(tl.pl.at(tl.u(t0),v,up+zr[a['row']]),tl.pl.U,tl.pl.V),max(w,2.),h,5,aclip(max(w,2.),h,a['name'],TK[a['bus']],t0,tl.pps,a['row'],REF[a['bus']],a=al,flash=.32*math.exp(-max(t-L,0)*10) if t<L+.5 else 0,fin=min(fd[0]*k,(t1-t0)*.4),fout=min(fd[1]*k,(t1-t0)*.45)),a=al)
    if stand and t>b24-.02:
        fl=ss5(ramp(t,b26-.85,b26-.32));hm=cityh(t)*(1-fl)+.01;K_=dict(step=9.,u0=max(-1250,-tl.hw),u1=min(460,tl.hw));al=1-ss(ramp(t,b26-.6,b26-.32));city(c,cam,tl,T,hmax=-.42*hm,alpha=.17*al,**K_);city(c,cam,tl,T,hmax=hm,alpha=al,**K_)
    hl=lowcity(t)
    if hl>.02:K_=dict(step=6.,u0=-tl.hw,u1=tl.hw);city(c,cam,tl,T,hmax=-1.5*92*hl,alpha=.24*hl,**K_);city(c,cam,tl,T,hmax=92*hl,alpha=min(hl*1.5,1),**K_)
    if b26+2*BT-.2<t<bT+.2 or b31+1.<t<b35+1.3:          # level automation: the music steps back under each voice
        k=ramp(t,b26+2*BT-.2,b26+2*BT+.15)*(1-ramp(t,bT-.28,bT-.06)) if t<bT+.2 else .8*ramp(t,b31+1.,b31+2.)*(1-ramp(t,b35+.9,b35+1.3));v,h=tl.v['a1'];top_=v+h*.5 if t<bT+.2 else v;hh=h*.5 if t<bT+.2 else h;pts=[]
        for q,(x,db_) in enumerate(PJ['auto']):
            if x<max(A,10.67) or x>min(Z,113.5):continue
            du=PJ['duck'][q][1];vis=1.
            if t<bT+.2:
                vis=max([ss(ramp(x,a['t0']-1.1,a['t0']-.5))*(1-ss(ramp(x,a['t1']+.5,a['t1']+1.2)))*ss(ramp(t,born(a),born(a)+.3)) for a in AUD if a['row']=='a2']+[0.])
            pts.append((tl.u(x),top_+hh*(.40-(db_-3)*.035-du*vis*.075)))
        if len(pts)>1:
            with on(c,cam,tl.pl.lift(16+zr['a1'])):
                c.drawPath(poly(pts),P('#1a1408',.5*k,w=6,cap=True));c.drawPath(poly(pts),P(GOLD,k,w=3.2,cap=True))
                if t<bT+.2:
                    for x in(11.0,12.6,15.2,16.4,18.9,20.2):
                        if A<x<Z:q=min(range(len(pts)),key=lambda j:abs(pts[j][0]-tl.u(x)));dia(c,*pts[q],8,GOLDL,k)
# the opening music comes from a longer recording; what was cut away is shown with that recording's own level
def _hookx():
    f=os.path.join(AS,'hookx.npy')
    if os.path.exists(f):return np.load(f)
    return TK['hook']
HOOKX=_hookx()
# ---------------------------------------------------- titles, effects, transitions
HERO='IT WAS NEVER JUST'
TLAND=b30+2*BT          # the title is pressed into its track, and that moment it stands in the picture
def tborn(x):
    if x['row'] in('t1','t2'):
        if x['text'].startswith(HERO):return TLAND
        return TLAND+.16+.020*abs(x['t0']-(T0+b30))
    d=abs(x['t0']-(T0+b29));return b29+1.75+.014*d
def tops(c,cam,tl,t,T,A,Z):
    if t<b29:return
    if t>=b29+.1:          # the grade as one long layer over the whole film
        r=grade_r(t);a,z=max(0.,T-r),min(106.7,T+r)
        if t>b30:a,z=0.,106.7
        v,h=tl.v['lk'];a_,z_=max(a,A-1),min(z,Z+1)
        if z_>a_ and h>6:w=(z_-a_)*tl.pps;x=max(8.,84-tl.hw-tl.u(a_)+14);slab(c,cam,Plane(tl.pl.at(tl.u(a_),v,6+tl.z['lk']),tl.pl.U,tl.pl.V),w,h,5,lambda cc:(bar(w,h,'','lk')(cc),text(cc,'Colour grade',x,h/2+h*.2,h*.62,INK,1,UIB) if h>17 else None))
    for j,x in enumerate(FXL+TXT):
        if x['t1']<A or x['t0']>Z or t>=gone(200+j):continue
        L=tborn(x)
        if t<L:continue
        v,h=tl.v[x['row']];w=max((x['t1']-x['t0'])*tl.pps-1.5,1.5);q=t-L;fl=.9*math.exp(-q*8) if q<.7 else 0;up=6+20*math.exp(-q*10) if q<.6 else 6
        up+=lifted(x,T,t)*.7+tl.z[x['row']];slab(c,cam,Plane(tl.pl.at(tl.u(x['t0']),v,up),tl.pl.U,tl.pl.V),w,h,min(up,6),bar(w,h,x.get('text') or x['name'],x['row'],flash=fl,dark=x['row']!='fx',sz=h*.46,sel=float(x['t0']<=T<x['t1'])*(tl.pps>60)))
NEAR=[(74.7067,bT+2*BT),(76.04,bT+3*BT),(76.7067,bT+4*BT)];CFD=.56          # the mouse picks three transitions; each drops onto its cut on a beat, and plays when the line reaches it. CFD: how long one is in the air
def chipborn(x):
    for T,L in NEAR:
        if abs(T-x['T'])<.02:return L
    return bT-.20 if 72<x['T']<74 else bT+4*BT+.12+.012*abs(x['T']-(T0+bT+4*BT))          # two are there when the scene opens; all the others follow by themselves
def chips(c,cam,tl,t,T,A,Z):
    if t<bT-.20:return
    for x in CUTS:
        if x['kind']=='cut' or x['T']<A or x['T']>Z or x['T']>106.8 or t>=gone(x['i']):continue
        L=chipborn(x);q=t-L
        if q<0:continue
        s=back(clamp(q/.22),2.) if q<.25 else 1.;hit=math.exp(-abs(t-(x['T']-T0))*7) if bT<t<b31 else 0;tchip(c,cam,tl,x['T'],x['kind'],s*(1+.35*hit),1,h=15+lifted(dict(t0=x['T'],t1=x['T']),T,t)+tl.z['v1'],big=clamp(tl.pps*.16,5,34),flash=max(.9*math.exp(-q*7),hit*.8))
JOIN=[(73.3733,73.3733-T0)]+NEAR
def joins(c,cam,tl,t):
    if not bT<t<bS+.6:return
    v,h=tl.v['v1'];FL=frameof(tl.pl);u,n=tl.pl.U,tl.pl.N
    for Tx,L in JOIN:
        q=t-L
        if not -.42<q<.56:continue
        s=ss5(ramp(q,-.42,-.10))*(1-ss5(ramp(q,.20,.56)));m=eio(ramp(q,-.14,.10),2.4)
        for g in(-1,1):
            al=1-ramp(q,.02,.12) if g<0 else 1.
            if al<=0:continue
            w,hh=lerp(h*9/16,150,s),lerp(h,267,s);a=math.radians(g*lerp(40,0,m));U_=u*math.cos(a)+tl.pl.V*math.sin(a);M1=np.stack([U_,-n,np.cross(U_,-n)],1);C=tl.pl.at(tl.u(Tx)+g*h*9/32,v+h/2,15)*(1-s)+(tl.pl.at(tl.u(Tx)+g*lerp(92,4,m),v+h*.22,20+hh/2+10*math.sin(math.pi*clamp(q+.5))))*s
            with on(c,cam,card(C,slerp(FL,M1,s),w,hh)):shadow(c,3,9,w-6,hh-4,20,.5*s*al);picture(c,pic('clean',int((Tx+g*.13)*30),1),w,hh,al*min(s*6,1),.42*math.exp(-abs(q)*20),8,.22);c.drawRRect(rr(.8,.8,w-1.6,hh-1.6,8),P(GOLD,.85*s*al,w=2.2,blend=ADD))
def chippos(T,q,tl,side):          # the chosen transition leaves the panel and drops onto its cut
    v,h=tl.v['v1'];e=eio(q,2.2);i=TKIND.index(TRN[next(x['kind'] for x in CUTS if abs(x['T']-T)<.02)]);w=(LW-76)/2;hh=279;A_=side.at(30+(i%2)*(w+16)+w/2,92+(i//2)*(hh+52)+hh/2,8);Z=tl.pl.at(tl.u(T),v+h/2+8,16);return A_*(1-e)+Z*e+np.array([0,-60,190])*math.sin(math.pi*e),lerp(86,34,e)
def chips_air(c,cam,tl,t):
    side,_=side_plane(t)
    for T,L in NEAR:
        if not L-CFD<t<L:continue
        C,z=chippos(T,(t-L+CFD)/CFD,tl,side)
        with on(c,cam,Plane(C,(1,0,0),(0,1,0))):lit(c,glow(GOLD),-z*2,-z*2,4*z,4*z,.5);shadow(c,-z/2,-z/2+8,z,z,18,.6);c.drawRRect(rr(-z/2,-z/2,z,z,z*.24),P('#f3e6c4'));icon(c,'trans',0,0,z*.62,'#2a2110')
def tags(c,cam,tl,t,T,A,Z):          # speed and zoom, written on the clips while they are set
    k=ramp(t,bS-.05,bS+.3)*(1-ramp(t,b29-.15,b29+.05))
    if k<=0:return
    v,h=tl.v['v1']
    with on(c,cam,tl.pl.lift(13)):
        for i,s in enumerate(SHOTS):
            if s['t1']<A or s['t0']>Z or s['kind']!='shot':continue
            u0,u1=tl.u(s['t0'])+7,tl.u(s['t1'])-7;q=eo(ramp(t,bS+.10+.06*max(0,s['t0']-T0-bS+1.5),bS+.60+.06*max(0,s['t0']-T0-bS+1.5)))*k
            if q<=0:continue
            Y=lambda z:v+h-16-(z-1)*h*3.2;y0,y1=Y(s['z'][0]),Y(s['z'][1]);x=lerp(u0,u1,q);c.drawPath(poly([(u0,y0),(x,lerp(y0,y1,q))]),P('#0b0c0e',.6*q,w=6,cap=True));c.drawPath(poly([(u0,y0),(x,lerp(y0,y1,q))]),P(GOLD,q,w=3,cap=True));dia(c,u0,y0,8,GOLDL,q)
            if q>.95:dia(c,u1,y1,8,GOLDL,q)
            if abs(s['sp']-1)>.02 and not s['still']:pill(c,(u0+u1)/2,v+58,f"{s['sp']:.1f}×",24,q)
FLAGS=[('Royal forum',0.),('The book',18.7067),('Students',32.04),('Television',42.7067),('Talks',58.7067),('People',80.04)]
def flagt(T):return b32+T/113.6*(b35-b32)          # a chapter's name lights up when the line reaches it
def flags(c,cam,tl,t):
    if t<b32-.1:return
    for i,(n,T) in sorted(enumerate(FLAGS),key=lambda q:-(q[0]%2)):flag(c,cam,tl,T+.02,n,lev=i%2,size=30,a=eo(ramp(t,flagt(T)-.04,flagt(T)+.22))*(1-ramp(t,b35+.10+i*.03,b35+.4+i*.03)))
# ---------------------------------------------------- side panel
WCW,WCH=152,162;WCL=sorted([l for l in LAY if l['id'][0]=='w'],key=lambda l:int(l['id'][1:]))
def wallcell(j):return 18+(j%3)*(WCW+14),124+(j//3)*(WCH+16)
def side(c,cam,t,T,nf):
    pl,q=side_plane(t)
    if q<=.01 or t>b31+1.0 or t<TO+.66:return
    if not seen(cam,pl,0,0,LW,LH):return
    act=tabpos(t)
    with on(c,cam,pl):
        panel(c,LW,LH,24);tabs(c,LW,act);k=int(round(act));fr=1-ss(abs(act-k)*2.6)
        c.save();c.clipRect(R(4,66,LW-8,LH-74));tl0=[3.4,b26-1.0,bT-.05,bS,b29,b30-.90][k]
        if k==0 and t<KB:
            sc=scroll(t);sel={'a2_talk':(4.45,5.50),'h_gift':(PICK[0],FIRST[0][1]),'h_wife':(PICK[1],FIRST[1][1])}
            for j,i in enumerate(ORDER):
                x,y=cellpos(j,sc)
                if y>LH or y<-CP:continue
                if j<15:
                    if t<cin(j):c.drawRRect(rr(x,y,CW,CH,9),P('#ffffff',.045));continue
                    a=1.;fl=.6*math.exp(-(t-cin(j))*8)
                else:a=1.;fl=0
                s=SHOTS[i];L=LAND[i];used=ramp(t,L-FD(i)-.02,L-FD(i)+.18) if i not in KEEP else 0.;z=sel.get(s['id']);se=(ramp(t,z[0],z[0]+.12)*(1-ramp(t,z[1]-.1,z[1]+.1))) if z else 0
                cell(c,x,y,pic('clean',int((live(i,t) if se>0 else still_t(i))*30),1 if t<D0 else 2),s['name'],dtext(i),a*(1-.55*used),se,fl)
                if used>0:c.drawCircle(x+CW-20,y+20,13,P(GOLD,used));c.drawPath(poly([(x+CW-26,y+20),(x+CW-22,y+25),(x+CW-14,y+15)]),P('#1a1408',used,w=3,cap=True))
        elif k==0 and t<b24+.3:          # the fifteen studio clips of the wall
            q0=eo(ramp(t,KB+.05,KB+.35));gs=ramp(t,GRP-.02,GRP+.05)*(1-ramp(t,WL+.9,WL+1.4));text(c,'TV Al-Hijrah',18,106,25,INK,q0,UIB);text(c,'15 clips',LW-18,106,24,INK3,q0,al=1)
            for j,l in enumerate(WCL):
                x,y=wallcell(j);kk=eo(ramp(t,KB+.08+.014*j,KB+.40+.014*j));L=LLAND[l['id']];us=ramp(t,L-LFD+.04,L-LFD+.12);se=ramp(t,GRP+.012*j,GRP+.08+.012*j)*(1-ramp(t,L-LFD+.05,L-LFD+.12))
                c.save();c.translate(x+WCW/2,y+WCH/2);z=lerp(.86,1,kk);c.scale(z,z);c.translate(-WCW/2,-WCH/2);picture(c,pic('layers',f"{l['id']}|{int(12+j*4%60)//6*6}",1),WCW,WCH,kk*(1-.62*us),0,edge=.2)
                if se>0:c.drawRRect(rr(-2,-2,WCW+4,WCH+4,11),P(GOLD,se,w=4.5))
                if us>0:c.drawCircle(WCW-20,20,13,P(GOLD,us));c.drawPath(poly([(WCW-26,20),(WCW-22,25),(WCW-14,15)]),P('#1a1408',us,w=3,cap=True))
                c.restore()
        elif k==1:
            y=tool_audio(c,T,t-tl0,fr)+18;head(c,'Soundtrack',y+12,fr);w=LW-60;h=300;c.save();c.translate(30,y+30);c.drawRRect(rr(0,0,w,h,12),P(CO['a1'][1],.9*fr));c.save();c.clipRRect(rr(0,0,w,h,12),True);wave(c,w,h,TK['score'],T-2.2,w/4.4,CO['a1'][0],fr,.85,(-1e9,T),REF['score'],3.);c.restore();c.drawRect(R(w/2-1.6,0,3.2,h),P(GOLDL,fr));c.restore()
        elif k==2:
            cur={}
            for x in CUTS:
                if x['kind'] in TRN and abs(x['T']-T)<.5:n_=TRN[x['kind']];cur[n_]=max(cur.get(n_,0),1-abs(x['T']-T)/.5)
            for T_,L in NEAR:n_=TRN[next(x['kind'] for x in CUTS if abs(x['T']-T_)<.02)];cur[n_]=max(cur.get(n_,0),ramp(t,L-CFD-.02,L-CFD+.03)*(1-ramp(t,L-.10,L+.15)))
            tool_trans(c,t-tl0,TPAIRS(),cur,fr)
        elif k==3:tool_speed(c,T,t-tl0,fr)
        elif k==4:tool_colour(c,wipe_q(t),fr,t-tl0)
        elif k==5:tool_text(c,t-tl0,CARDS,2 if t>HT0-.14 else -1,fr)
        c.restore()
CARDS=[('THE YEAR|OF IMPACT.',DISP,40),('FROM A DREAM|TO A BOOK.',DISP,36),('IT WAS NEVER JUST|ABOUT THE STAGE.',DISP,33),('IT WAS ALWAYS|ABOUT THE PEOPLE.',DISP,33),('Behind every talk…',SER,54),('IT IS|A MISSION.',DISP,42)]
def TPAIRS():g=lambda T:pic('clean',int(T*30),1);return [(g(59),g(61)),(g(63),g(64.6)),(g(66.4),g(67)),(g(28),g(46.4)),(g(22),g(23.4)),(g(86),g(89))]
# ---------------------------------------------------- speed: the clip's own pictures stand up on the desk and turn as the line reaches them
def flipbook(c,cam,tl,t,T):
    if not bS-.02<t<b29+.02:return
    v,h=tl.v['v1'];pl=tl.pl;L=[];hh=250.;ww=hh*9/16
    for i,s in enumerate(SHOTS):
        if s['t1']<T-1.5 or s['t0']>T+1.9 or s['kind']!='shot':continue
        st=.105/s['sp'];n=int((s['t1']-s['t0'])/st+1e-6)
        for j in range(max(n,1)):
            Tk=s['t0']+(j+.5)*(s['t1']-s['t0'])/max(n,1);d=Tk-T
            if -1.35<d<1.75:L.append((abs(d),d,Tk,i))
    for ad,d,Tk,i in sorted(L,key=lambda q:-q[0]):
        up=back(clamp((t-bS-.20-.24*ad)/.46),1.)*(1-ei(ramp(t,b29-.50+.12*(1.6-ad),b29-.20+.12*(1.6-ad)),2));fc=math.exp(-(d/.085)**2);fd=clamp((1.75-d)/.3)*clamp((d+1.35)/.3)*clamp(up*4)
        if fd<=.01:continue
        yaw=math.radians(-64*math.tanh(d*9))*clamp(up);z=1+.42*fc*clamp(up);w_,h_=ww*z,hh*z;al=math.radians(lerp(0,180-tilt(t)*1.0-6,clamp(up,0,1.1)));Vv=pl.V*math.cos(al)-pl.N*math.sin(al);U=np.array([math.cos(yaw),0,-math.sin(yaw)]);base_=pl.at(tl.u(Tk),v+h-6,12+30*fc);O=base_-U*w_/2-Vv*h_ if up>0 else base_
        pq=Plane(O,U,Vv)
        with on(c,cam,pq):shadow(c,4,8,w_-8,h_-6,22,.5*fd);picture(c,pic('clean',int(clamp(Tk*30,0,3399)),1),w_,h_,fd,0,8,.30);c.drawRRect(rr(0,0,w_,h_,8),P('#06080a',.50*(1-fc)*fd*clamp(ad*2.2,.25,1)));c.drawRRect(rr(1,1,w_-2,h_-2,8),P(GOLD,fd*(.22+.78*fc),w=2.2+2.4*fc))
# ---------------------------------------------------- the chosen title leaves the panel, stands over the desk as solid letters and is pressed into its track
HL=['IT WAS NEVER JUST','ABOUT THE STAGE.']
HY=286.          # the title stands before the dark title tracks, clear of the pictures
def heropose(cam,tl,t):
    sp,_=side_plane(t);v,h=tl.v['t1'];x=next(x for x in TXT if x['text'].startswith(HERO));w1=(x['t1']-x['t0'])*tl.pps;A_=sp.at(LW/2,92+2*166+75,8);Z=tl.pl.at(tl.u(x['t0'])+w1/2,v+h/2,8);S_=cam.C+cam.F*1450+cam.D*HY-cam.R*8
    e1=eio(ramp(t,HT0,b30),2.4);e2=ei(ramp(t,TLAND-.36,TLAND),2.4);C=A_*(1-e1)+S_*e1+np.array([0,-60,120])*math.sin(math.pi*e1);C=C*(1-e2)+Z*e2
    Mf=np.stack([cam.R,cam.D,cam.F],1);Mf=Mf@rot(math.radians(-16+9*ramp(t,b30-.1,b30+.3)),math.radians(-9));M=slerp(np.stack([sp.U,sp.V,sp.N],1),Mf,ss(e1));M=slerp(M,np.stack([tl.pl.U,tl.pl.V,tl.pl.N],1),ss(e2));w=lerp(lerp(LW-44,735,e1),w1,e2);return C,M,w,e1,e2,w1,h
def hero(c,cam,tl,t):
    if not HT0<t<TLAND:return
    C,M,w,e1,e2,w1,h=heropose(cam,tl,t);sz=w*.86/DISP.width(HL[0],1.);hh=lerp(lerp(150,sz*2.6,e1),h,e2);pl=card(C,M,w,hh);k=clamp(1-e1*1.25);bk=clamp((e2-.55)/.3)
    if k>.01:
        with on(c,cam,pl):shadow(c,6,14,w-12,hh-8,36,.6*k);c.drawRRect(rr(0,0,w,hh,12),grad(0,0,0,hh,[('#1b1a17',k),('#100f0e',k)]));c.drawRRect(rr(0,0,w,hh,12),P(GOLD,k,w=4))
    if bk<1:
        dim=ss(e1*1.3-.3)*(1-ss(e2*1.6))          # the desk steps back while the title stands
        if dim>.01:
            with on(c,cam,pl.lift(-70)):
                q=P('#04050A',.88*dim);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,58));c.drawRect(R(-w,-10,w*3,hh+40),q)
                lit(c,glow(GOLD,1.5),-w*.15,-hh*1.1,w*1.3,hh*3.2,(.16+.70*math.exp(-max(t-b30,0)*5)*(t>=b30))*dim)
        lh=sz*1.10;y0=hh/2-lh/2+sz*.35;pop=1+.10*math.exp(-max(t-b30,0)*9)*(t>=b30);c.save()
        for j,m in enumerate(HL):solid(c,cam,pl,m,w/2,y0+j*lh,sz*pop,DISP,depth=lerp(3,34,clamp(e1*1.4-.4))*(1-e2),n=11,a=1-bk,front=lambda a,j=j:grad(0,y0+j*lh-sz*.8,0,y0+j*lh+sz*.1,[('#FFFFFF',a),('#F1DDB2',a)]),rim=.9)
        with on(c,cam,pl.lift(2)):
            for j,m in enumerate(HL):sheen(c,m,w/2,y0+j*lh,sz*pop,DISP,(t-b30+.30-j*.05)/.62,.9*(1-bk))
        c.restore()
    if bk>0:
        with on(c,cam,pl):bar(w,hh,'IT WAS NEVER JUST ABOUT THE STAGE.','t1',a=bk,dark=True,sz=hh*.46,flash=.5*(1-bk))(c)
# ---------------------------------------------------- the ring: every clip of the year circles the screen, then goes into it behind its frame
RITEM=[('v1',i) for i,s in enumerate(SHOTS) if s['kind']=='shot']+[('ov',j) for j,l in enumerate(LAY)];NR=len(RITEM);RT=math.radians(55)
def rphase(t):x=max(t-b35,0);return 1.05*x+.46*x*x
def rgeo(k,t):          # place on the ring
    th=2*math.pi*(k*.381966%1.)+rphase(t);q=k%3;rx,ry=448+44*q,610+135*q;g=1+.05*math.sin(t*1.7+k);return th,np.array([rx*math.cos(th)*g,ry*math.sin(th)*math.sin(RT)*g,ry*math.sin(th)*math.cos(RT)*g])
def rcentre(t):mp,_=monitor_plane(t);return mp.at(MW/2,MH*.54)
def _absorb(k):          # the moment it passes behind the screen on its last round
    ts=np.arange(b35+1.95+.10*(k%4),b36+2.2,1/240);th=2*math.pi*(k*.381966%1.)+1.05*(ts-b35)+.46*(ts-b35)**2;c=np.floor((th-1.5*math.pi)/(2*math.pi));i=np.nonzero(np.diff(c)>0)[0];return float(ts[i[0]]) if len(i) else b36+1.0
RABS=[min(_absorb(k),b36+1.05) for k in range(NR)]
def ritem(k,t,tl):          # -> place, turn, size, strength; None when it is not in the air
    row,i=RITEM[k];g=gone(i if row=='v1' else 100+i);ta=RABS[k]
    if t<g or t>ta+.34:return None
    if row=='v1':
        s=SHOTS[i];v,h=tl.v['v1'];w0=(s['t1']-s['t0'])*tl.pps;A_=tl.pl.at(tl.u((s['t0']+s['t1'])/2),v+h/2,14+tl.z['v1'])
        w1,h1=122.,217.
    else:l=LAY[i];v,h=tl.v['ov'];w0=(l['t1']-l['t0'])*tl.pps;A_=tl.pl.at(tl.u((l['t0']+l['t1'])/2),v+h/2,14+tl.z['ov']);w1,h1=(128.,137.) if l['id'][0]=='w' else (190.,112.)
    th,P_=rgeo(k,t);C=rcentre(t)+P_;e=ss5(ramp(t,g,g+.95));M1=rot(math.radians(-24*math.cos(th)),math.radians(-6*math.sin(th)),math.radians(5*math.sin(th+k)));M=slerp(np.stack([tl.pl.U,tl.pl.V,tl.pl.N],1),M1,ss(e*1.3));z=ss(e*1.5);Rg=C-rcentre(t);sx=1 if Rg[0]>=0 else -1;K_=rcentre(t)+np.array([sx*(650+70*hsh(k,5)),430-120*hsh(k,6),240.]);C=(1-e)**2*A_+2*e*(1-e)*K_+e*e*C;w,h=lerp(max(w0,5),w1,z),lerp(h,h1,z)
    q=ei(ramp(t,ta,ta+.34),1.5);C=C*(1-q)+(rcentre(t)+np.array([0,40,-70.]))*q;f=1-.72*q;return C,M,w*f,h*f,1.,row,i
def ring_trails(c,cam,tl,t):          # each clip draws a thin line of light; it lies behind the clips and never on the picture
    X_,Y_,_=cam.pt([monitor_plane(t)[0].at(x,y,0) for x in(0,MW) for y in(0,MH)]);x0,x1,y0,y1=X_.min(),X_.max(),Y_.min(),Y_.max()
    for k in range(NR):
        g=gone(RITEM[k][1] if RITEM[k][0]=='v1' else 100+RITEM[k][1]);ta=RABS[k]
        if not g<t<ta+.3:continue
        P_=[r[0]+np.array([0,0,-10.]) for s in np.linspace(.20,0,9) if (r:=ritem(k,t-s,tl)) is not None]
        if len(P_)>3 and (P_[-1][2]>-2 or t<g+.7):X,Y,_=cam.pt(np.array(P_));out=np.maximum(np.maximum(x0-X,X-x1),np.maximum(y0-Y,Y-y1));ribbon(c,cam,P_,20,GOLD if k%4 else (TEAL if k%8 else VIO),.15*(1-ramp(t,ta,ta+.2)),edge=np.linspace(0,1,len(P_))**1.4*np.clip((out-8)/46,0,1))
def ring_cards(c,cam,tl,t,front):
    if not b35<t<b36+1.5:return
    if front:ring_trails(c,cam,tl,t)
    o=[]
    for k in range(NR):
        r=ritem(k,t,tl)
        if r is not None and (r[0][2]>8)==front:o.append((float((r[0]-cam.C)@cam.F),k,r))
    for d,k,(C,M,w,h,a,row,i) in sorted(o,key=lambda q:-q[0]):
        if d<80:continue
        dim_=clamp((d-2350)/900)*.5
        with on(c,cam,card(C,M,w,h)):
            if front:shadow(c,3,10,w-6,h-4,24,.45)
            im=pic('clean',int(still_t(i)*30),1) if row=='v1' else pic('layers',f"{LAY[i]['id']}|{int(12+i*5%60)//6*6}",1);picture(c,im,w,h,1.,0,8,.30)
            if dim_>0:c.drawRRect(rr(0,0,w,h,8),P('#07080b',dim_))
            c.drawRRect(rr(.7,.7,w-1.4,h-1.4,8),P(GOLD,.55,w=2.0,blend=ADD))
# ---------------------------------------------------- the workspace closes into the gold line
FO=b35+1.35
def fold(t):return ss5(ramp(t,FO,FO+1.10))
# ---------------------------------------------------- focus: what lies behind the working area goes soft in the close-ups
_q=Sheet(W//4,H//4)
def soft(t):return ramp(t,b26+.15,b26+.6)*(1-ramp(t,bT-.24,bT+.20))
def panels(c,cam,t,nf,T,ui):
    mp,w=monitor_plane(t);im,Tm,kw=screen(t,nf)
    with on(c,cam,mp):monitor(c,im,Tm,(5.45<t<b26 or bT<t) and not b31+.9<t<PLAY,1.,glowa=0.,ui=ui,lum=kw.get('lum',1.),wipe=kw.get('wipe'),rim=rimlight(t)*ui,btn=ramp(t,PLAY-.55,PLAY-.25)*(1-ramp(t,b32-.05,b32+.25)))
    side(c,cam,t,T,nf)
def rimlight(t):          # the frame of the monitor glows with the music, and brighter with every clip that goes in
    return clamp(.16+.55*kick(t)**1.5+(.10*sum(math.exp(-(t-a-.2)*7) for a in RABS if t>a+.2) if b35<t<b37 else 0.),0,1.3)*ramp(t,4.,4.8)
def background(c,cam,t,nf,T,ui):
    k=soft(t)
    if k<=.02:return panels(c,cam,t,nf,T,ui)
    q=_q.c;q.clear(rgb('#090a0c'));q.save();q.scale(.25,.25)
    if BACK[0] is not None:q.drawImage(BACK[0],0,0)
    panels(q,cam,t,nf,T,ui);q.restore();s=.4+4.6*k;b_=cv2.GaussianBlur(_q.a,(0,0),s);im=skia.Image.fromarray(b_,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType);m=skia.Paint(Alphaf=1-.30*k)
    if k<1:panels(c,cam,t,nf,T,ui);m.setAlphaf(ss(k*2.2)*(1-.30*k*k))
    c.drawImageRect(im,R(0,0,W,H),skia.SamplingOptions(skia.FilterMode.kLinear),m)
# ================================================================== the mouse
def tabx(i,act):          # where tab i begins while tab act is open (the open tab shows its name)
    x=26
    for j in range(i):q=clamp(1-abs(act-j));x+=41+(UIB.width(ST.TABN[j],25)+12)*ss(q)+13
    return x
def at_tab(i):
    def f(t,tl):return side_plane(t)[0].at(tabx(i,min(tabpos(t),i-1) if t<TABC[i-2]+.02 else tabpos(t))+20,44,6)
    return f
def at_cell(i):
    def f(t,tl):x,y=cellpos(CELL[i],scroll(t));return side_plane(t)[0].at(x+CW*.44,y+CH-34,6)
    return f
def at_tile(kind):
    i=TKIND.index(kind);w=(LW-76)/2;return lambda t,tl:side_plane(t)[0].at(30+(i%2)*(w+16)+w*.56,92+(i//2)*331+279-26,6)
MPOS={          # where the mouse goes: a place that moves with its panel
 'lib':lambda t,tl:side_plane(t)[0].at(LW*.60,LH*.60,6),'clip0':at_cell(0),'clip1':at_cell(1),
 'out':lambda t,tl:side_plane(t)[0].at(LW*.78,LH+170,6),
 'cut':lambda t,tl:tl.pl.at(tl.u(Tp(t)),RUL-14,14),'cut_':lambda t,tl:tl.pl.at(tl.u(Tp(t))+70,RUL-150,14),
 'group':lambda t,tl:side_plane(t)[0].at(LW-50,97,6),
 'split':lambda t,tl:tl.pl.at(tl.u(Tp(t) if t<HOOKC else 14.97),tl.v['a1'][0]+7,16),'split_':lambda t,tl:tl.pl.at(tl.u(14.97)+230,tl.v['a1'][0]+190,16),
 'fade':lambda t,tl:tl.pl.at(tl.u(14.97-1.9*ss(ramp(t,*FADE))),tl.v['a1'][0]+7,16),
 'tabS':at_tab(3),'tabS_':lambda t,tl:side_plane(t)[0].at(LW*.86,190,6),
 'punch':at_tile('Punch zoom'),'whip':at_tile('Whip pan'),
 'wipe':lambda t,tl:monitor_plane(t)[0].at(MX+540*wipe_q(t),MY+974,6),
 'card':lambda t,tl:side_plane(t)[0].at(LW*.60,92+2*166+128,8),'card_':lambda t,tl:side_plane(t)[0].at(LW*.72,LH*.80,6),
 'play':lambda t,tl:monitor_plane(t)[0].at(MW/2+4,MY+960+46,6),'play_':lambda t,tl:monitor_plane(t)[0].at(MW/2+190,MH+190,6)}
#   arrives at a place at this moment and stays there until the next move begins: (leaves, arrives, place)
MOVES=[[(4.92,5.44,'lib'),(6.20,PICK[0]-.10,'clip0'),(PICK[0]+.20,PICK[1]-.14,'clip1'),(PICK[1]+.16,D0+.50,'out')],
       [(D1+.18,CUTT[0]-.12,'cut'),(KB+.02,KB+.40,'cut_')],
       [(b23-.20,GRP-.07,'group'),(GRP+.22,WL+.55,'out')],
       [(b26+.24,HOOKC-.08,'split'),(HOOKC+.12,FADE[0],'fade'),(FADE[1]+.10,FADE[1]+.55,'split_')],
       [(bT+.18,NEAR[0][1]-CFD-.08,'punch'),(NEAR[1][1]-CFD+.10,NEAR[2][1]-CFD-.08,'whip'),(NEAR[2][1]-CFD+.10,TABC[1]-.05,'tabS'),(TABC[1]+.20,TABC[1]+.95,'tabS_')],
       [(WA-.62,WA-.04,'wipe'),(WZ+.03,HT0-.07,'card'),(HT0+.14,HT0+.75,'card_')],
       [(PLAY-1.05,PLAY-.10,'play'),(PLAY+.16,b32+.25,'play_')]]
CLICKS=[(x,.10) for x in PICK]+[(x,.08) for x in CUTT]+[(GRP,.10),(HOOKC,.08),(FADE[0],FADE[1]-FADE[0])]+[(L-CFD,.10) for _,L in NEAR]+[(TABC[1],.09),(WA,WZ-WA),(HT0,.10),(PLAY,.11)]          # (button down, for how long)
def mouse(t,cam,tl):          # -> place on screen, strength; None while it is out of the picture
    for M in MOVES:
        if not M[0][0]<=t<M[-1][1]:continue
        k=max(i for i,m in enumerate(M) if m[0]<=t);a,z,n=M[k];e=ss5((t-a)/(z-a));Z=np.array([float(q[0]) for q in cam.pt([MPOS[n](t,tl)])[:2]])
        if k==0:A=Z+np.array([210.,330.])
        else:A=np.array([float(q[0]) for q in cam.pt([MPOS[M[k-1][2]](t,tl)])[:2]])
        d=Z-A;P_=A+d*e+np.array([d[1],-d[0]])*.10*math.sin(math.pi*e);return P_,ss(ramp(t,M[0][0],M[0][0]+.28))*(1-ss(ramp(t,M[-1][1]-.30,M[-1][1]-.02)))
    return None
ARROW=[(0,0),(0,47),(11.2,37.4),(18.6,54.4),(27.0,50.8),(19.6,34.2),(34.2,33.2)]
def pointer(c,cam,tl,t):
    m=mouse(t,cam,tl)
    if m is None or m[1]<=.01:return
    (x,y),a=m;s=1.62;dn=0.
    for q,d in CLICKS:
        dn=max(dn,ramp(t,q-.035,q)*(1-ramp(t,q+d,q+d+.09)))
        if 0<=t-q<.62:          # a wave of light runs out from the point that was clicked
            k=(t-q)/.62;r=lerp(8,74,eo(k,2.6));f=(1-k)**1.6*a
            for w,b_ in((13,.20),(4.2,.95)):c.drawCircle(x,y,r,P(GOLDL if w<9 else GOLD,f*b_,w=max(w*(1-.5*k),1.4),blend=ADD))
            lit(c,glow('#FFE7AE',2.2),x-46,y-46,92,92,.85*f)
    s*=1-.13*dn;p=skia.Path();p.moveTo(x,y);[p.lineTo(x+u*s,y+v*s) for u,v in ARROW[1:]];p.close()
    c.save();c.translate(7-4*dn,13-8*dn);q=P('#000000',.55*a);q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,7-3*dn));c.drawPath(p,q);c.restore()
    q=P('#15120c',a,w=6.2,cap=True);c.drawPath(p,q);c.drawPath(p,grad(x,y,x+30*s,y+52*s,[('#FFFDF6',a),('#F3E6C4',a)]))
# ================================================================== one frame of the world
def world(c,t,nf):
    cam=camera(t)
    if BACK[0] is not None:c.drawImage(BACK[0],0,0)
    else:c.clear(rgb('#090a0c'))
    tl=tline(t);T=Tp(t);op=ss5(ramp(t,TO+.42,4.20)) if t<4.3 else 1.
    if t>TO+.36:
        ui=1-ramp(t,b36+.5,b36+1.6);ring_cards(c,cam,tl,t,False);background(c,cam,t,nf,T,ui)
        f=fold(t)
        if f<1:
            if op<1:tl.hw=max(tl.hw*op,4)
            if f>0:tl=closing(tl,f)
            A,Z=tl.span(cam);A-=60/tl.pps;Z+=60/tl.pps;al=1-ramp(f,.80,1.)
            c.saveLayerAlpha(None,int(255*al)) if al<1 else c.save()
            oq={r:eo(ramp(t,3.95+.07*k,4.50+.07*k)) for k,r in enumerate(ROW)} if t<5.4 else None
            base(c,cam,tl,openq=oq,beat=kick(t));limit=RAW0+40 if D1-.3<t<KB+.62 else None;ruler_(c,cam,tl,t,limit);hq=headq(t);c.save();window(c,cam,tl,hq)
            for r in('tops','ov','v1','snd'):
                if tl.ex>.02:
                    for r_ in dict(tops=('t1','t2','fx','lk'),ov=('ov',),v1=('v1',),snd=('a1','a2','a3','a4','a5'))[r]:glass(c,cam,tl,r_)
                if r=='tops':tops(c,cam,tl,t,T,A,Z)
                elif r=='ov':layers(c,cam,tl,t,T,A,Z)
                elif r=='v1':clips(c,cam,tl,t,T,A,Z);raw(c,cam,tl,t,A,Z)
                elif r=='snd':
                    sound(c,cam,tl,t,T,A,Z)
                    if b32<t<b35+1.:city(c,cam,tl,T,hmax=150*ss5(ramp(t,b32,b32+.3))*(1-ss5(ramp(t,b35+.1,b35+.9)))+.01,step=4.6,alpha=.92*(1-ramp(t,b35+.6,b35+1.)))
            tags(c,cam,tl,t,T,A,Z);joins(c,cam,tl,t);chips(c,cam,tl,t,T,A,Z);beats(c,cam,tl,t,T);c.restore();flags(c,cam,tl,t)
            if t>3.8:playhead(c,cam,tl,T,ramp(t,3.90,4.08)*(1-ramp(f,.55,.9))*(1-.75*clamp(tl.ex)),curtain=1.,pulse=pulse(t))
            scrub(c,cam,tl,t)
            heads(c,cam,tl,hq,oq);flipbook(c,cam,tl,t,T)
            c.restore()
            if f>0:closeline(c,cam,tl,f,t)
        fly_clips(c,cam,tl,t);fly_layers(c,cam,tl,t);chips_air(c,cam,tl,t);hero(c,cam,tl,t);ring_cards(c,cam,tl,t,True)
    if t<cin(14)+.05:cards(c,cam,t)
    title(c,cam,t);seam(c,cam,tl,t);pointer(c,cam,tl,t)
    return cam,tl
def headq(t):return 1-ramp(t,D0-.10,D0+.25) if t<D0+.6 else max(ramp(t,b23,b23+.35)*(1-ramp(t,b24-.26,b24-.14)),ramp(t,b26+.10,b26+.50))
def window(c,cam,tl,hq):
    if tl.hw>1400 or tl.ex>.02 and tl.pps<10:return
    x0=-tl.hw+3+86*hq;Q=[tl.pl.at(u,v,8) for u,v in((x0,-500),(tl.hw-3,-500),(tl.hw-3,tl.V+260),(x0,tl.V+260))]
    if tl.ex>.02:Q+=[q+tl.pl.N*max(tl.z.values()) for q in Q]
    X,Y,D=cam.pt(Q)
    if (D<60).any():return
    H_=cv2.convexHull(np.stack([X,Y],1).astype(np.float32))[:,0];c.clipPath(poly([(float(a),float(b_)) for a,b_ in H_]),True)
def ruler_(c,cam,tl,t,limit):
    r=(lambda T:0.) if t<b25-.1 else (lambda T:ramp(t,T-T0-.02,T-T0+.06) if t<b26-.4 else (1. if t>b26+.1 or abs(T-Tp(b26-.4))<ei(ramp(t,b26-.4,b26+.05),2)*130 else ramp(t,T-T0-.02,T-T0+.06) if T-T0>b25-.1 else 0.))
    ruler(c,cam,tl,1.,r,limit)
def beats(c,cam,tl,t,T):          # pins on every beat while the cuts are pulled onto them
    if not b24-.3<t<b26+.1:return
    for i,x in enumerate(PJ['beats']):
        q=t-(x-T0)
        if x-T0<b25-.05 or not -.2<q<2.2 or x-T0>b26-.05:continue
        beatmark(c,cam,tl,x,q,i%4==0)
def pulse(t):          # the line glows a little on every beat
    q=(t+1e-6)%BT;return math.exp(-q*7)*(.12 if D1<t<WL else .16 if b25-.1<t<b26 else .5)
def closing(tl,f):
    o=TL.__new__(TL);o.__dict__.update(tl.__dict__);o.v={r:(v*(1-f)+RUL*.3*f,h*(1-f)+.4) for r,(v,h) in tl.v.items()};o.V=tl.V*(1-f)+3;return o
def closeline(c,cam,tl,f,t):
    k=ramp(f,.5,.85)*(1-ramp(t,FO+1.10,FO+1.80));w=lerp(tl.hw,40,ss5(ramp(t,FO+.95,FO+1.75)))
    if k>0:seg(c,cam,tl.pl.at(-w,2,3),tl.pl.at(w,2,3),4,k,1.4)
# ================================================================== words over the picture (drawn without motion blur)
CAP=[(D0+.66,D1+.10,'Every clip finds its place'),(b24+.35,b25-.34,'Every note takes shape'),(b25+.20,b26-.42,'Every cut lands on the beat'),(b29+.50,b30-.50,'Every frame finds its colour'),(b31+1.02,b32-.26,'One year,|one timeline')]
CAPY=262
def words(c,t):
    if t<TO+.36:title(c,camera(t),t,True)
    for a,z,s in CAP:
        if not a<t<z+.35:continue
        if '|' in s:          # one half on each side of the picture
            mp,_=monitor_plane(t);X,Y,_=camera(t).pt([mp.at(0,MH*.5),mp.at(MW,MH*.5)]);L_,R_=s.split('|');sz=66;y=(float(Y[0])+float(Y[1]))/2+sz*.3;P_=[(L_,float(X[0])-40-SER.width(L_,sz),0),(R_,float(X[1])+40,2)]
        else:sz=74;y=CAPY;W_=s.split(' ');sp=SER.width(' ',sz);x=W/2-(sum(SER.width(w,sz) for w in W_)+sp*(len(W_)-1))/2;P_=[]
        if '|' not in s:
            for i,w in enumerate(W_):P_.append((w,x,i));x+=SER.width(w,sz)+sp
        for w,x,i in P_:
            k=eo(ramp(t,a+i*.06,a+.36+i*.06));o=ei(ramp(t,z+i*.02,z+.22+i*.02),2);al=k*(1-o);c.save();c.translate(0,34*(1-k)-22*o);text(c,w,x,y+3,sz,'#000000',.6*al,SER);text(c,w,x,y,sz,INK,al,SER);c.restore()
