"""The choreography: one continuous flight through the edit, locked to the recap's own soundtrack.
t is this film's time, T is the recap's time. While the timeline plays, T = T0 + t, so what is seen is what is heard."""
from parts import *
import stage as ST
b16,b17,b18,b19,b20,b21,b22,b23,b24,b25,b26,b27,b28,b29,b30,b31,b32,b33,b34,b35,b36,b37,b38,b39,b40,b41,b42=[B(k) for k in range(16,43)]
BT=2/3;ST16=1/6
# ================================================================== where everything is, as a function of time
FIRST=[(0,B(18,2)),(1,B(18,3)),(2,b19)]                 # the first three clips are placed one by one
RAW0=116.;CUTT=[b20,B(20,1),B(20,1.5),B(20,2),B(20,2.5),B(20,3)];CUTS_=[11.6,12.667,19.95,21.3,25.68,26.64]          # the hall recording lies after the film's end; it is cut on six beats
KEEP=[(0,6),(2,4),(4,7)]                                # piece k of the recording becomes shot i
def front(t):x=clamp((t-b19)/2.30);return lerp(3.7067,113.6,.62*x+.38*ss5(x)) if t>b19 else 3.7067
_ft=np.linspace(b19,b19+2.30,400);_fv=np.array([front(x) for x in _ft])
LAND={i:L for i,L in FIRST}
for i,s in enumerate(SHOTS):
    if i in LAND or s['kind']=='wall':continue
    if i in(4,6,7):LAND[i]=13.42;continue
    LAND[i]=float(np.interp(s['t0'],_fv,_ft))+.03
WALL=next(i for i,s in enumerate(SHOTS) if s['kind']=='wall');LAND[WALL]=15.86
LLAND={l['id']:(b21+int(l['id'][1:])*ST16 if l['id'][0]=='w' else float(np.interp(l['t0'],_fv,_ft))+.10+.05*l['lane']) for l in LAY}
def src_t(t):          # moment of the hall recording under the fixed line
    if t<b20:return lerp(8.2,CUTS_[0],eo((t-10.3)/(b20-10.3),2.2))
    for (a,z),(p,q),k in zip(zip(CUTT,CUTT[1:]),zip(CUTS_,CUTS_[1:]),range(9)):
        if t<z:x=(t-a)/(z-a);return lerp(p,q,x*.5+.5*ss(x) if k%2==0 else ss5(x))
    return CUTS_[-1]
def Tp(t):
    if t<5.2:return lerp(1.9,0.,eio(ramp(t,4.35,5.15)))
    if t<b19:return keys(t,[(5.2,0.),(FIRST[0][1],0.),(FIRST[0][1]+.22,1.3733,eo),(FIRST[1][1],1.3733),(FIRST[1][1]+.22,2.7067,eo),(b19-.02,2.7067),(b19,3.0)])
    if t<10.3:return front(t)
    if t<13.05:return RAW0+src_t(t) if t>10.42 else lerp(front(10.3),RAW0+src_t(10.42),ss((t-10.3)/.12))
    if t<b21:return lerp(RAW0+CUTS_[-1],T0,ss5((t-13.05)/(b21-13.05)))
    if t<15.84:return T0+t-b21
    if t<16.:return lerp(T0+15.84-b21,T0+16.,ss5((t-15.84)/.16))
    if t<b25:return T0+t
    if t<b26-.12:
        return keys(t,[(b25,T0+b25),(b25+.30,15.6,ss5),(b25+.62,14.97,ss),(b25+1.05,14.97),(b25+1.32,11.35,ss5),(b25+1.66,12.2,lambda x:x),(b25+1.9,15.55,ss5),(b25+2.05,16.0,lambda x:x),(b25+2.25,19.34,ss5),(b26-.12,20.0,lambda x:x)])
    if t<b26+.14:return lerp(20.0,T0+b26+.14,ss5((t-b26+.12)/.26))
    if t<b32-.42:return T0+t
    if t<b32:return lerp(T0+b32-.42,0.,ss5((t-b32+.42)/.42))
    if t<b36:return (t-b32)/(b36-b32)*113.6
    return 113.6
WHIP=[(10.3,10.62),(15.80,16.12),(b25,b25+.42),(b26-.12,b26+.34)]
def Tc(t):             # moment under the middle of the panel; when the view jumps, the line stays put and the film runs past it
    for a,z in WHIP:
        if a<t<z:return Tp(t)-lerp((Tp(a)-tc_(a))*pps(a),(Tp(z)-tc_(z))*pps(z),ss5((t-a)/(z-a)))/pps(t)
    return tc_(t)
def tc_(t):
    if t<b19-.5:return 1.9
    if t<10.3:return lerp(1.9,front(t)-keys(t,[(b19-.5,.5),(8.9,6.5),(9.8,6.5),(10.3,3.0)]),ss5((t-b19+.5)/1.0))
    if t<b21:return Tp(t) if t>10.62 else lerp(front(10.3)-3.0,Tp(t),ss((t-10.3)/.32))
    if t<15.80:return lerp(T0,T0+1.30,ss((t-b21)/.5))
    if t<16.12:return lerp(T0+1.30,T0+16.12,ss5((t-15.80)/.32))
    if t<b25:return Tp(t)
    if t<b26-.12:return lerp(T0+b25,11.2,ss5((t-b25)/.42))+4.6*ss((t-b25-1.25)/1.15)
    if t<b26+.30:return lerp(15.8,T0+b26+.30,ss5((t-b26+.12)/.42))
    if t<b30:return T0+t
    if t>=b32-.25:return 56.8
    return T0+t-(T0+b32-.25-56.8)*9.2*ss5((t-b30)/(b32-b30-.25))/pps(t)          # the line itself glides from the middle to its place in the whole film
def pps(t):return math.exp(keys(t,[(0,math.log(230)),(7.7,math.log(230)),(8.75,math.log(43),ss),(9.9,math.log(43)),(10.62,math.log(172),ss),(13.04,math.log(172)),(b21+.1,math.log(222),ss),(15.8,math.log(222)),(16.3,math.log(168),ss),(18.4,math.log(168)),(19.2,math.log(250),ss),(21.0,math.log(250)),(21.7,math.log(228),ss),(b25,math.log(228)),(b25+.42,math.log(48),ss5),(b26-.12,math.log(48)),(b26+.34,math.log(236),ss5),(b30,math.log(236)),(b32-.25,math.log(9.2),ss5)]))
LY=dict(base=dict(t1=44,t2=40,fx=34,lk=30,ov=66,v1=128,a1=96,a2=60,a3=54,a4=48,a5=48),
        deal=dict(t1=34,t2=30,fx=24,lk=20,ov=84,v1=190,a1=86,a2=52,a3=46,a4=42,a5=42),
        blade=dict(t1=30,t2=26,fx=20,lk=18,ov=60,v1=300,a1=110,a2=60,a3=50,a4=44,a5=44),
        wall=dict(t1=20,t2=18,fx=14,lk=12,ov=420,v1=96,a1=64,a2=38,a3=34,a4=30,a5=30),
        city=dict(t1=22,t2=20,fx=16,lk=14,ov=34,v1=120,a1=250,a2=44,a3=40,a4=36,a5=36),
        beat=dict(t1=26,t2=24,fx=18,lk=16,ov=40,v1=180,a1=190,a2=46,a3=42,a4=38,a5=38),
        audio=dict(t1=20,t2=18,fx=14,lk=12,ov=26,v1=96,a1=250,a2=116,a3=78,a4=70,a5=70),
        home=dict(t1=54,t2=50,fx=36,lk=32,ov=46,v1=148,a1=92,a2=52,a3=52,a4=46,a5=46),
        full=dict(t1=42,t2=42,fx=32,lk=26,ov=96,v1=128,a1=112,a2=52,a3=48,a4=48,a5=48))
def ht(t):
    K=[(0,'base'),(7.9,'base'),(8.6,'deal'),(10.2,'deal'),(10.62,'blade'),(13.0,'blade'),(13.42,'wall'),(15.82,'wall'),(16.4,'city'),(18.3,'city'),(19.0,'beat'),(21.0,'beat'),(21.7,'home'),(b25,'home'),(b25+.42,'audio'),(b26-.12,'audio'),(b26+.34,'home'),(b30+.4,'home'),(b32-.3,'full')]
    for (a,p),(z,q) in zip(K,K[1:]):
        if t<=z:k=ss5((t-a)/(z-a));return {r:lerp(LY[p][r],LY[q][r],k) for r in ROW}
    return LY[K[-1][1]]
def nl(t):return keys(t,[(13.0,3.),(13.42,15.),(b26-.12,15.),(b26+.34,3.),(b30+.4,3.),(b32-.3,15.)])
def tilt(t):return keys(t,[(15.7,50.),(16.7,84.),(18.4,84.),(19.5,58.),(21.0,58.),(21.8,50.),(b32-1.2,50.),(b32+.9,66.),(b35,66.),(b36-.6,54.)])
def hw(t):return keys(t,[(7.8,560.),(8.5,2100.),(10.2,2100.),(13.0,2100.),(13.5,640.),(15.7,640.),(16.5,1500.),(18.4,1500.),(19.4,900.),(21.0,900.),(21.8,566.),(b32,566.)])
def tline(t):return TL(pps(t),Tc(t),ht(t),nl(t),hw(t),tilt(t))
# ------------------------------------------------------------------ camera: drifting poses that melt into each other, never at rest
#   start  melt  x  y  z  dist  yaw pitch roll  f  sx  sy    -> the same at the end of the drift
CAMS=[(0.0,0.,2.7,(0,-330,0,2070,-5,1.5,0,2000,540,960),(0,-330,0,1920,4,-1.0,0,2000,540,960)),
      (2.55,1.25,5.6,(0,-300,60,2560,9,10,0,2000,540,975),(-10,-320,80,2300,-6,12,0,2000,540,965)),
      (5.12,.80,6.4,(288,-655,40,1085,-8,3,0,2000,540,960),(292,-640,50,1050,-11,4.5,0,2000,540,960)),
      (5.90,.72,7.15,(-30,-300,90,2360,-7,12.5,0,2000,540,975),(-50,-275,95,2250,-9,13,0,2000,540,975)),
      (6.98,.66,8.05,(-165,115,185,1290,-17,25,-1,2000,540,960),(-190,150,200,1180,-19,27,-1.5,2000,540,955)),
      (7.80,.95,10.4,(60,120,230,1500,-36,25,-3,1700,560,1060),(120,130,230,1330,-29,28,-3,1700,560,1050)),
      (10.15,.62,13.1,(10,196,250,960,-9,33,0,1900,540,925),(-10,200,250,860,7,36,0,1900,540,915)),
      (12.98,.55,15.9,(-28,-225,90,2440,-16,13,0,2000,540,975),(-30,-205,90,2330,-6,14.5,0,2000,540,975)),
      (15.72,1.0,18.7,(-150,-70,330,1240,58,13,3,1500,590,1230),(-110,-90,330,1060,36,10,2,1500,560,1230)),
      (18.25,1.05,21.3,(0,-95,230,1480,-19,19,0,1900,540,985),(10,-90,230,1400,-5,21,0,1900,540,985)),
      (20.62,.95,24.1,(-18,-352,80,2520,6,11,0,2000,540,985),(-18,-352,80,2440,-4,11,0,2000,540,985)),
      (23.85,.62,26.7,(0,330,380,1130,8,33,0,1900,540,1000),(0,345,390,1050,-7,35,0,1900,540,1000)),
      (26.42,.70,29.4,(6,-222,90,2330,15,13,0,2000,540,975),(4,-240,90,2240,6,13,0,2000,540,975)),
      (29.05,.95,32.1,(-36,-250,90,2330,-14,12,0,2000,540,975),(-40,-262,90,2240,-6,12,0,2000,540,975)),
      (31.75,.95,34.8,(-18,-352,80,2470,9,10.5,0,2000,540,985),(-18,-352,80,2390,-2,10.5,0,2000,540,985)),
      (34.35,.90,37.5,(-34,-222,100,2340,-9,14,0,2000,540,985),(-14,-245,90,2270,4,13,0,2000,540,985)),
      (37.1,1.7,42.8,(0,-345,80,2260,0,12,0,2000,540,985),(0,-350,90,2560,0,12.5,0,2000,540,985)),
      (42.2,1.5,47.6,(-250,-95,170,1900,-50,24,-6,1900,560,1010),(-40,-80,180,1750,-42,25,-5,1900,545,1010)),
      (46.6,2.1,51.0,(120,-90,180,1800,-22,27,-3,1900,540,1010),(190,-90,170,1900,14,25,2,1900,540,1010)),
      (50.2,2.3,56.0,(0,-300,80,2520,5,14,0,2000,540,965),(0,-330,60,2300,0,8,0,2000,540,960)),
      (53.40,2.52,56.0,(0,-604,0,1000,0,0,0,2000,540,960),(0,-604,0,1000,0,0,0,2000,540,960))]
def pose(t):
    o=None
    for s,m,e,A,Z in CAMS:
        if t<s and o is not None:break
        k=clamp((t-s)/(e-s),-.1,1.25);p=[lerp(a,z,k) for a,z in zip(A,Z)];p[3]=math.log(p[3])
        o=p if o is None or m==0 else [lerp(a,z,ss5((t-s)/m)) for a,z in zip(o,p)]
    o=list(o);o[3]=math.exp(o[3]);return o
def shake(t):          # the big hits move the camera a little
    a=0.
    for h,g in((0.,7.),(b17,6.),(b22,9.),(b24,5.),(b37,5.),(b32,4.)):
        if 0<=t-h<.6:a+=g*math.exp(-(t-h)*8)*math.sin((t-h)*62)
    return a
def camera(t):p=pose(t);k=shake(t);return Cam(p[0],p[1],p[2],p[3],math.radians(p[4]),math.radians(p[5]),math.radians(p[6]+k*.045),p[7],p[8]+k*.5,p[9]+k)
# ------------------------------------------------------------------ panels in space
def away(t):          # the camera flies off along the timeline and comes back: the panels stay where they were
    return keys(t,[(8.02,0.),(8.95,-3400.,lambda x:ei(x,2.2)),(12.98,-3400.),(b21+.12,0.,lambda x:eo(x,2.6))])
def monx(t):return away(t)+keys(t,[(3.35,0.),(4.25,-290.),(15.86,-290.),(16.5,-250.,ss5),(18.2,-210.),(19.0,-20.,ss),(20.6,-10.),(21.4,-290.,ss5),(b30,-290.),(b30+1.7,0.)])
def msc(t):return keys(t,[(15.86,1.),(16.5,.60,ss5),(20.6,.62),(21.4,1.,ss5),(38.5,1.),(40.0,.85,ss5),(42.3,.85),(43.7,.64,ss5),(50.0,.66),(52.0,.90,ss5),(53.3,.90),(54.7,1.,ss5)])
def mrot(t):return math.radians(keys(t,[(15.9,0.),(16.8,34.),(18.3,22.),(19.2,0.),(42.4,0.),(43.8,-30.),(46.8,-27.),(49.2,4.),(51.2,0.)]))          # the small monitor turns towards the camera
def mlift(t):return keys(t,[(39.0,0.),(40.1,86.),(42.4,86.),(43.7,70.),(49.6,70.),(51.6,86.),(53.35,86.),(54.7,0.)])
def monitor_plane(t):
    x=monx(t);s=msc(t);w=keys(t,[(2.72,0.02),(3.3,1.,lambda q:eo(q,4))])*s;a=mrot(t);U=np.array([math.cos(a),0,-math.sin(a)]);return Plane(np.array([x,-40-mlift(t)-MH*s,0.])-U*MW/2*w,U*w,(0,s,0)),w
def side_plane(t):          # hinged on the monitor's right edge, like a door
    q=keys(t,[(3.05,0.),(3.95,1.,lambda x:back(x,.9)),(15.84,1.),(16.25,0.,lambda x:ei(x,2)),(20.85,0.),(21.6,1.,lambda x:back(x,.8)),(b30-.1,1.),(b30+1.0,0.,lambda x:ei(x,2))]);a=math.radians(96*(1-q));x=monx(t)+MW/2+20;return Plane((x,-40-LH,2),(math.cos(a),0,math.sin(a)),(0,1,0)),q
def tabpos(t):return keys(t,[(20.5,0.),(21.0,1.),(b26-.2,1.),(b26+.12,2.),(b27-.1,2.),(b27+.22,3.),(b28-.1,3.),(b28+.22,4.),(b29-.1,4.),(b29+.2,5.)])
# ------------------------------------------------------------------ the library: fifteen opening cards first, then every other clip
HOOK15=['a2_talk','a5_gmi','a4_m2','a6_step','a5_tkc','a5_kpt','a5_jakim','p_meet','a5_era','a2_sign','a5_usim','a6_talk','a5_ml','a5_smnyih','a5_uis']
ORDER=[next(i for i,s in enumerate(SHOTS) if s['id']==k) for k in HOOK15]
ORDER+=[i for i,s in enumerate(SHOTS) if i not in ORDER and s['kind']=='shot'];CELL={i:k for k,i in enumerate(ORDER)}
def srcdur(i):return SRCD.get(str(SHOTS[i]['src']),0)
SRCD=json.load(open(os.path.join(AS,'srcdur.json'))) if os.path.exists(os.path.join(AS,'srcdur.json')) else {}
def dtext(i):d=srcdur(i);return 'Photo' if SHOTS[i]['still'] else f'{int(d)//60}:{int(d)%60:02d}' if d else ''
def scroll(t):return keys(t,[(5.30,0.),(5.86,1576.,ss5),(6.45,1580.),(6.95,1590.),(8.0,1640.),(8.9,3300.,ss),(9.4,3400.)])
def still_t(i,k=.45):s=SHOTS[i];return lerp(s['t0'],s['t1'],k)
def live(i,t):s=SHOTS[i];d=s['t1']-s['t0']-.10;return s['t0']+.05+(t%(2*d) if t%(2*d)<d else 2*d-t%(2*d))          # a clip playing back and forth inside its own length
# ================================================================== drawing
DUST=[(hsh(i,1)*3600-1800,hsh(i,2)*2300-1650,hsh(i,3)*2200-1100,hsh(i,4),hsh(i,5)) for i in range(150)]
def backdrop(c,cam,t,a=1.):
    X,Y,Z=cam.pt([(-500,-900,-1500),(700,-200,-1300)])
    lit(c,glow('#24384f',1.3),X[0]-1500,Y[0]-1300,3000,2600,.42*a);lit(c,glow('#4a3414',1.3),X[1]-1300,Y[1]-1200,2600,2400,.40*a)
_b=Sheet(W//4,H//4);_bn=[None,None]
def backcloth(c,cam,t,a):          # the two soft lights behind everything: painted small, once per frame
    n=int(t*60+1e-6)
    if _bn[0]!=n:
        q=_b.c;q.clear(rgb('#090a0c'));q.save();q.scale(.25,.25);backdrop(q,cam,t,a);q.restore()
        _bn[:]=[n,skia.Image.fromarray(cv2.resize(_b.a,(W,H),interpolation=cv2.INTER_LINEAR),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)]
    c.drawImage(_bn[1],0,0)
def dust(c,cam,t,a=1.,near=False,col=GOLD):
    P_=np.array([(x+40*math.sin(t*.35+k*9),y-7*t*(.4+k)+30*math.sin(t*.27+q*7),z) for x,y,z,k,q in DUST]);X,Y,Z=cam.pt(P_)
    for (x,y,z,k,q),sx,sy,w in zip(DUST,X,Y,Z):
        if w<140 or not(-60<sx<W+60 and -60<sy<H+60) or (z>250)!=near:continue
        r=clamp(cam.f/w*(3.+5*k),2.2,26);b=clamp(1.5-r/18,.22,1);lit(c,glow(col,2.0),sx-r,sy-r,2*r,2*r,a*(.10+.42*q*b)*(.6+.4*math.sin(t*1.3+k*20)))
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
def intro_pose(k,t):
    x,y,z,s,yw,ro=SPOT[k];a=t-k*ST16;q=back(clamp(a/.30),2.2);d=.35*a
    return np.array([x,-330+y,z+40*d+260*(1-eo(a/.34))]),rot(math.radians(yw*(1-.10*a)+3*math.sin(t*.8+k)),math.radians(2*math.sin(t*.7+k*2)),math.radians(ro)),194*s*lerp(.80,1,q),345*s*lerp(.80,1,q)
def cards(c,cam,t):          # pop up on the camera clicks, then fly into the library
    L=[];side,_=side_plane(t);Ms=np.stack([side.U,side.V,side.N],1)
    for k in range(15):
        a=t-k*ST16
        if a<-1e-6:continue
        C,M,w,h=intro_pose(k,min(t,3.6));t0,t1=2.98+k*.042,3.60+k*.050;s=ramp(t,t0,t1)
        if s>=1:continue
        if s>0:
            e=ss5(s);x,y=cellpos(k,0);Z=side.at(x+CW/2,y+CH/2,1);C=C*(1-e)+Z*e+np.array([0,-60,330])*math.sin(math.pi*e)*(1-.3*e);M=slerp(M,Ms,e);w,h=lerp(w,CW,e),lerp(h,CH,e)
        L.append((float((C-cam.C)@cam.F),k,C,M,w,h,a,s))
    for d,k,C,M,w,h,a,s in sorted(L,key=lambda q:-q[0]):
        i=ORDER[k];pl=card(C,M,w,h);fl=math.exp(-a*11)*.95
        with on(c,cam,pl):shadow(c,4,12,w-8,h-6,34,.55*clamp(a/.1));picture(c,pic('clean',int(live(i,t+k)*30),1),w,h,clamp(a/.05+.35),fl,edge=.22)
TT=[('BEHIND',162,-24),('THE EDIT',138,128)]
def title(c,cam,t,letters=False):
    if t>2.70:return
    op=1-ss5(ramp(t,2.34,2.655));w=lerp(3,520,op);z=170*(1-expo(t/.42));pl=Plane((0,-330,z+20),(1,0,0),(0,1,0));fl=math.exp(-t*5.5)
    with on(c,cam,pl):
        if not letters:lit(c,glow(GOLD,1.8),-760,-420,1520,840,.62*fl+.05)
        c.save();c.clipRect(R(-w,-330,2*w,700))
        for s,z_,y in TT if letters else ():
            ww=DISP.width(s,z_);c.save();c.translate(0,5);text(c,s,0,y,z_,'#000000',.45,DISP,al=.5);c.restore();text(c,s,0,y,z_,INK,1,DISP,al=.5)
            if fl>.02:text(c,s,0,y,z_,GOLDL,min(fl*1.2,1),DISP,al=.5)
        e=eo(ramp(t,.30,.85));
        if e>0 and letters:text(c,'How my 2026 recap was created',0,208+18*(1-e),62,INK,e,SER,al=.5)
        c.restore()
        if op<1 and not letters:
            for q in(-1,1):softbeam(c,q*w-60,-250,120,545,GOLD,2.4,.55,110,110);softbeam(c,q*w-20,-240,40,525,GOLD,2.0,.9,70,70);c.drawRect(R(q*w-1.7,-235,3.4,515),grad(0,-235,0,280,[(GOLDL,0),(GOLDL,1),(GOLDL,1),(GOLDL,0)],[0,.12,.88,1]))
    up=lerp(0,-215,op);dn=lerp(0,275,op)
    if not letters:
        g=.65+1.6*fl;fd=150*op;seg(c,cam,(0,-330-1500,0),(0,-330+up,0),3.4,.95,g,0,fd);seg(c,cam,(0,-330+dn,0),(0,-330+1500,0),3.4,.95,g,fd,0)
def seam(c,cam,tl,t):          # the line drops onto the timeline and becomes the playhead
    if not 2.655<=t<3.34:return
    k=ss5(ramp(t,2.74,3.26));A=np.array([0,-1830,0.])*(1-k)+tl.pl.at(tl.u(1.9),0,3)*k;Z=np.array([0,1170,0.])*(1-k)+tl.pl.at(tl.u(1.9),tl.V,3)*k;fl=math.exp(-max(t-b17,0)*5);seg(c,cam,A,Z,3.8+4*fl,1,1+1.1*fl)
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
SWEEP=[next(i for i,s in enumerate(SHOTS) if s['t0']<=min((k+.5)/16*113.6,106.6)<s['t1']) for k in range(16)]
def sweep_T(t):          # one real moment per beat while the line crosses the whole film
    k=int(clamp(int((t-b32)/BT+1e-6),0,15));i=SWEEP[k];s=SHOTS[i];a=(t-b32)-k*BT;return clamp(s['t0']+.10+a if s['t1']-s['t0']<.9 else lerp(s['t0'],s['t1'],.22)+a,s['t0']+.02,s['t1']-.04)
def screen(t,nf):
    """what the preview monitor shows; nf: this film's frame number at 30 fps, so pictures change exactly with the music"""
    T=T0+nf/30;n=int(T*30+.3)
    if t<4.0:return None,0.,{}
    if t<b18:return pic('clean',int(live(ORDER[0],t)*30),1),0.,dict(lum=eo((t-4.0)/.25))
    if t<b19:
        i=ORDER[0] if t<5.72 else 0 if t<6.72 else 1 if t<7.62 else 2;return pic('clean',int(live(i,t if t<5.72 else t-(5.6,6.72,7.62)[i])*30),1),Tp(t),{}
    if t<b20-.05:return pic('clean',int(clamp(still_t(max((i for i in LAND if LAND[i]<=t and i>2),key=lambda i:LAND[i],default=3))*30,0,3399)),1),front(t),{}
    if t<13.2:return pic('hall',int(clamp(src_t(t)*15,0,539)),1),Tp(t),{}
    if t<b22-.08:return STG('grade',int(clamp((T0+max(t,b21)-b21)*30+.3,1281,1360))),T0+max(t,b21)-b21,dict(lum=.22+.78*ramp(t,b21,b21+.22))
    if t<b25:return STG('cut',int(clamp(n,1762,2009))),T,{}
    if t<b26:q=Tp(t);return pic('clean',int(clamp(q,0,113)*30),1),q,{}
    if t<b28:return STG('trans',int(clamp(n,2080,2324))),T,{}
    if t<b29:q=wipe_q(t);return STG('trans',int(clamp(n,2080,2324))),T,dict(wipe=(STG('grade',int(clamp(n,2238,2401))),q)) if q>0 else {}
    if t<35.03:return STG('grade',int(clamp(n,2238,2401))),T,{}
    if t<b32-.06:return STG('film',int(clamp(n,2318,2569))),T,{}
    if t<b36:q=sweep_T(max(t,b32));return STG('sweep',int(q*30)),Tp(t),{}
    return master(int(clamp(n,2881,3201)))[1],T,{}
def wipe_q(t):return keys(t,[(b28+.02,0.),(b28+1.36,1.,lambda x:ss(x))])
# ---------------------------------------------------- clips on the timeline
def flat(T,t):          # True while this part of the film still waits for its colour grade
    if t<b22-.1 or t>b29:return False
    return abs(T-Tp(t))>grade_r(t)
def grade_r(t):q=wipe_q(t);return -1. if q<=0 else 2.6*q+130*ei(ramp(t,b28+1.0,b28+2.2),2)
OFFS={45:(.17,-.10),46:(-.12,.13),47:(.15,-.14),48:(-.16,.12)}          # start of clip i, end of the clip before it: a little off, until the beat pulls both into place
def edge(i,t):          # drawn start and end of clip i
    s=SHOTS[i];a,z=s['t0'],s['t1']
    if b22-.2<t<b24+.4:
        for j,w in((i,0),(i+1,1)):
            if j in OFFS:
                tb=SHOTS[j]['t0']-T0;d=OFFS[j][w]*(1-spring(t-tb+.03,3.6,14))
                if w==0:a+=d
                else:z+=d
    if i in(0,1,2):          # just placed: too long, then trimmed to length
        L=LAND[i];k=ss5(ramp(t,L+.10,L+.46));z=a+lerp((s['t1']-a)*(1.9 if i<2 else 2.3),s['t1']-a,k)
    return a,z
def lifted(s,T,t):          # clips rise under the passing playhead, like keys
    if not b32-.05<t<b36+.3:return 0.
    m=(s['t0']+s['t1'])/2;return 34*math.exp(-((T-m)/3.0)**2)*ramp(t,b32,b32+.3)*(1-ramp(t,b36-.1,b36+.3))
def clips(c,cam,tl,t,T,A,Z):
    v,h=tl.v['v1'];ST.FLAT=(lambda q:flat(q,t)) if b22-.1<t<b29 else None
    for i,s in enumerate(SHOTS):
        L=LAND[i]
        if t<L or s['kind']=='black':continue
        a,z=edge(i,t)
        if z<A or a>Z:continue
        w=(z-a)*tl.pps-min(2.,(z-a)*tl.pps*.12);q=t-L;fl=(.62 if i<3 else .30)*math.exp(-q*(11 if i<3 else 16)) if q<.5 else 0;up=9+26*math.exp(-q*9)*math.cos(q*16) if q<.6 else 9;up+=lifted(s,T,t);on_=s['t0']<=T<s['t1'] and t>b22
        if b23-.1<t<b24+.5 and i in OFFS:fl=max(fl,.34*math.exp(-max(t-(s['t0']-T0),0)*9)*(t>=s['t0']-T0))
        tag=None
        slab(c,cam,Plane(tl.pl.at(tl.u(a)+min(1,w*.06),v,up),tl.pl.U,tl.pl.V),w,h,min(9,up),vclip(w,h,s['name'],shotfilm(s,2 if h<200 else 1),a if i>2 or t>8.2 else s['t0'],tl.pps,sel=float(on_)*(1 if tl.pps>30 else 0),flash=fl))
        if i in(0,1,2) and t<LAND[i]+.72 and t<b19+.6:
            k=ramp(t,L+.02,L+.10)*(1-ramp(t,L+.50,L+.68))
            with on(c,cam,tl.pl.lift(13)):
                c.save();c.translate(tl.u(a),v);handles(c,w,h,k,.35,1.);c.restore()
                if k>.02:aq,zq=edge(i,math.floor(t*30+1e-6)/30);pill(c,tl.u(z)-6,v-24,f'{zq-aq:.1f} s',26,k)
    ST.FLAT=None
def layers(c,cam,tl,t,T,A,Z):          # upper video tracks, each on its own level
    lift=keys(t,[(b21-.2,0.),(b21+.1,1.),(15.72,1.),(16.05,0.)]);h0=tl.v['ov'][1]
    if h0<8:return
    ST.FLAT=(lambda q:flat(q,t)) if b22-.1<t<b29 else None
    for l in LAY:
        L=LLAND[l['id']]
        if t<L or l['t1']<A or l['t0']>Z or l['lane']>=tl.nl-.02:continue
        v,h=tl.lane(tl.nl-1-l['lane']) if tl.nl>4 else tl.lane(max(0,2-l['lane']) if l['id'][0]=='s' else l['lane']%3)
        if l['id'][0]=='w' and tl.nl<=14.5 and l['lane']>2:continue
        w=(l['t1']-l['t0'])*tl.pps-1;q=t-L;fl=.9*math.exp(-q*9) if q<.6 else 0;up=6+lift*(12+l['lane']*11);slab(c,cam,Plane(tl.pl.at(tl.u(l['t0']),v,up),tl.pl.U,tl.pl.V),w,h,min(8,h*.3),vclip(w,h,l['name'],layfilm(l),l['t0'],tl.pps,'ov',asp=352/376 if l['id'][0]=='w' else 1080/636,flash=fl))
    ST.FLAT=None
def raw(c,cam,tl,t,A,Z):          # the long hall recording and its pieces
    if not 10.05<t<13.6:return
    v,h=tl.v['v1'];n=sum(t>=x for x in CUTT);Bn=[0.]+CUTS_+[35.9];drop=eo((t-10.12)/.26,3);get=lambda T:pic('hall',int(clamp(int((T-RAW0)*15/3)*3,0,537)),1)
    for j in range(n+1):
        a,z=Bn[j],Bn[j+1] if j<n else 35.9;keep=j in(1,3,5);t0=CUTT[j] if j<6 else CUTT[5];q=t-t0;dx=dv=up=0.;al=1.;ro=0.;sel=0.
        if j<n or j==6:
            if keep:sel=1.
            elif q>0:
                q=max(q-.03,0);dv=1500*q*q+60*q;up=-240*q*q;ro=(.10 if j%4 else -.12)*q*1.6;al=1-ramp(q,.12,.50)
                if al<=0:continue
        if keep and t>12.72:          # the kept pieces close up, then leave for their places in the film
            e=eo(ramp(t,12.72,12.94),4);W_=[(1,-1.),(3,-1.),(5,0.)];tot5=(Bn[6]-Bn[5]);tot3=(Bn[4]-Bn[3]);tgt={5:Bn[6]-tot5,3:Bn[6]-tot5-tot3,1:Bn[6]-tot5-tot3-(Bn[2]-Bn[1])}[j];start={1:tgt-4.2,3:tgt-2.9,5:tgt}[j] if j<5 else tgt
            a0=lerp(start,tgt,e);dx=(a0-a);g=ei(ramp(t,13.02,13.40),2);dx-=g*26;up+=190*math.sin(math.pi*min(g*1.4,1))*g**.4;sel=1-ramp(t,12.95,13.05)*.6
        a_,z_=a+RAW0+dx,z+RAW0+dx
        if z_<A-1 or a_>Z+1:continue
        w=(z-a)*tl.pps-(3 if j<n else 0);pl=Plane(tl.pl.at(tl.u(a_)+1,v+dv,9+up+170*(1-drop)),tl.pl.U*math.cos(ro)+tl.pl.V*math.sin(ro),tl.pl.V*math.cos(ro)-tl.pl.U*math.sin(ro));u0=(A-a_)*tl.pps
        def face(cc,w=w,a=a,al=al,sel=sel):
            r=rr(0,0,w,h,9);cc.drawRRect(r,P(CO['v1'][1],al));cc.save();cc.clipRRect(r,True);cc.drawRect(R(0,0,w,28),P(mixc(CO['v1'][0],CO['v1'][1],.35),al));x=max(8,u0+90)
            if x<w-150:text(cc,'Royal forum',x,21,21,INK,al,UIB)
            cc.translate(2,29);strip(cc,w-4,h-32,get,a+RAW0,tl.pps,9/16,al,(u0-50,u0+(Z-A)*tl.pps+50));cc.restore();cc.drawRRect(rr(.8,.8,w-1.6,h-1.6,9),P('#ffffff',.2*al,w=1.2) if sel<=0 else P(GOLD,al*sel,w=5))
        slab(c,cam,pl,w,h,11*al,face,a=al)
        if keep and 0<=q<.5:
            with on(c,cam,pl.lift(1)):c.drawRRect(rr(0,0,w,h,9),P('#fff0c8',.24*math.exp(-q*9)))
    for k,x in enumerate(CUTT):blade(c,cam,tl.pl.lift(14),tl.u(RAW0+CUTS_[k]),v,h,t-x)
def fly_clips(c,cam,tl,t):          # clips on their way from the library to their place
    side,_=side_plane(t);Ms=np.stack([side.U,side.V,side.N],1);Mt=np.stack([tl.pl.U,tl.pl.V,tl.pl.N],1);v,h=tl.v['v1'];o=[]
    for i,s in enumerate(SHOTS):
        L=LAND[i];d=.68 if i<3 else .60
        if i in(4,6,7,WALL) or s['kind']=='black' or not L-d<t<L:continue
        q=(t-L+d)/d;a,z=edge(i,L);w1=(z-a)*tl.pps-2;k=CELL.get(i)
        if k is None:k=len(ORDER)-3+i%3
        x,y=cellpos(k,scroll(L-d));y=clamp(y,-200,LH-60);A_=side.at(x+CW/2,y+CH/2,4) if t<8.35 and i<14 else None;Z=tl.pl.at(tl.u(a)+w1/2,v+h/2,12)
        if A_ is None:A_=Z+np.array([-760-260*hsh(i,3),-560-240*hsh(i,4),260+260*hsh(i,5)])
        e=eio(q,2.2) if i<3 else q**1.15*(.55+.45*q);P1=A_*.35+Z*.65+np.array([0,-330 if i<3 else -210,250. if i<3 else 160.]);C=(1-e)**2*A_+2*e*(1-e)*P1+e*e*Z
        M=slerp(Ms,Mt,ss(e*1.1));M=M@rot(roll=math.radians((1-e)*e*(26 if i%2 else -22)));g=ss(ramp(q,.45,1.));w=lerp(CW,w1,g);hh=lerp(CH,h,g);o.append((float((C-cam.C)@cam.F),i,C,M,w,hh,q,g))
    for dd,i,C,M,w,hh,q,g in sorted(o,key=lambda x:-x[0]):
        s=SHOTS[i];pl=card(C,M,w,hh)
        if not seen(cam,pl,0,0,w,hh):continue
        with on(c,cam,pl):
            shadow(c,6,16,w-12,hh-8,40,.5)
            if g<.5:picture(c,pic('clean',int(still_t(i)*30),1),w,hh,1,edge=.3,dur=dtext(i) if g<.1 else None);c.drawRRect(rr(0,0,w,hh,9),P(GOLD,.9*(1-g),w=3.4))
            else:vclip(w,hh,s['name'],shotfilm(s,2),s['t0'],tl.pps,flash=.25*(1-g))(c)
def fly_layers(c,cam,tl,t):
    d=.40
    for l in LAY:
        L=LLAND[l['id']]
        if not L-d<t<L:continue
        q=(t-L+d)/d;e=q**1.5;wall=l['id'][0]=='w'
        v,h=tl.lane(tl.nl-1-l['lane']) if tl.nl>4 else tl.lane(max(0,2-l['lane']));w=(l['t1']-l['t0'])*tl.pps-1;up=6+(12+l['lane']*11 if wall else 0);Z=tl.pl.at(tl.u(l['t0']),v,up);O_=Z+np.array([120,-300,200.])*(1-e);pl=Plane(O_,tl.pl.U,tl.pl.V)
        if wall:          # from its cell in the library, over the desk, onto its own level
            side_,_=side_plane(t);x,y=wallcell(int(l['id'][1:]));A_=side_.at(x+WCW/2,y+WCH/2,4);Zc=tl.pl.at(tl.u(l['t0'])+w/2,v+h/2,up);e=eio(q,1.9);C=A_*(1-e)+Zc*e+np.array([0,-90,300])*math.sin(math.pi*e);M=slerp(np.stack([side_.U,side_.V,side_.N],1),np.stack([tl.pl.U,tl.pl.V,tl.pl.N],1),ss(e*1.15));g=ss(ramp(q,.35,1.));ww,hh=lerp(WCW,w,g),lerp(WCH,h,g);pl=card(C,M,ww,hh)
            with on(c,cam,pl):shadow(c,4,12,ww-8,hh-4,30,.5);vclip(ww,hh,'',layfilm(l),l['t0'],tl.pps,'ov',asp=352/376,flash=.25*(1-g))(c);c.drawRRect(rr(0,0,ww,hh,min(9,hh*.3)),P(GOLD,.9*(1-g),w=3.2))
            continue
        with on(c,cam,pl):vclip(w,h,l['name'],layfilm(l),l['t0'],tl.pps,'ov',a=clamp(q*3),asp=1080/636,flash=.2)(c)
# ---------------------------------------------------- sound
def genr(t):          # part of the film whose waveform has been drawn
    if t<b22+.12:return(1.,0.)
    a,z=T0+b22-.05,T0+t
    if t>b24:q=ei(ramp(t,b24,b24+1.1),2)*130;a-=q;z+=q
    return a,z
def born(a):          # when each sound lands on its track
    if a['row']=='a1':return b22-.06
    if a['row']=='a2':return {11.35:b25+1.32,15.55:b25+1.92,19.34:b25+2.28}[round(a['t0'],2)]
    return b25+1.45+1.05*clamp(a['t0']/24.) if a['t0']<24 else b25+2.5+.35*clamp((a['t0']-24)/90)
HOOKC=b25+.667                      # the opening music is cut here, on the beat
def sound(c,cam,tl,t,T,A,Z):
    if t<b22-.3:return
    g=genr(t);city_=clamp(1-ramp(t,b24-2.2,b24-.35));stand=t<b24-.35
    for a in AUD:
        if a['t1']<A or a['t0']>Z:continue
        L=born(a);v,h=tl.v[a['row']];t0,t1=a['t0'],a['t1'];fin=fout=0.;two=ramp(t,b25,b25+.42)*(1-ramp(t,b26-.12,b26+.30));fall=0
        if a['row']=='a1':
            if t<L-.24:continue
            up=8+520*(1-ei(ramp(t,L-.24,L),2)) if t<L else 8+18*math.exp(-(t-L)*9)*math.cos((t-L)*22);H=h
            if two>0:H=h*(1-.5*two)-2*two;v+=(h-H)*two if a['bus']=='score' else 0
            if a['bus']=='hook':
                raw_=19.6;fout=1.9*ramp(t,b25+.80,b25+1.18)
                if t<b25-.01 or t>b26:raw_=14.97;fout=1.9
                if t<HOOKC:t1=raw_
                if t>=HOOKC and t<HOOKC+.6 and b25<t<b26:          # the part after the cut drops away
                    q=t-HOOKC;w=(19.6-14.97)*tl.pps;pl=Plane(tl.pl.at(tl.u(14.97)+3+30*q,v+900*q*q,10-80*q),tl.pl.U*math.cos(.25*q)+tl.pl.V*math.sin(.25*q),tl.pl.V*math.cos(.25*q)-tl.pl.U*math.sin(.25*q));al=1-ramp(q,.12,.5)
                    if al>0:slab(c,cam,pl,w,H,8*al,aclip(w,H,'',HOOKX,14.97,tl.pps,'a1',REF['hook'],a=al),a=al)
            if a['bus']=='score':fin=.55*ramp(t,b25+1.05,b25+1.35) if t<b26 else .27
            w=(t1-t0)*tl.pps;A0=max(t0,A-1);W1=min(t1,Z+1)-A0;fl=.5*math.exp(-max(t-L,0)*7) if t<L+.7 else 0
            if A0>t0:fin=0.
            if t1>Z+1:fout=0.
            nm='Soundtrack' if a['bus']=='score' else 'Opening music' if tl.pps>40 else ''
            if tl.pps<30:
                if a['bus']=='hook':t1=min(t1,12.8);W1=min(t1,Z+1)-A0;fout=0.
                else:t0=12.8;A0=max(t0,A-1);W1=min(t1,Z+1)-A0;fin=0.
                if W1<=0:continue
            slab(c,cam,Plane(tl.pl.at(tl.u(A0),v,up),tl.pl.U,tl.pl.V),W1*tl.pps,H,min(up,8),aclip(W1*tl.pps,H,nm if A0==t0 or tl.pps<40 else '',HOOKX if a['bus']=='hook' else TK['score'],A0,tl.pps,'a1',REF[a['bus']],gen=g,flash=fl,fin=fin,fout=fout,sel=float(b25+.3<t<b25+1.3 and a['bus']=='hook') ),side='#0a2320')
            if t>=b25 and a['bus']=='hook' and t<b26:blade(c,cam,tl.pl.lift(14),tl.u(14.97),v,H,t-HOOKC)
            continue
        if t<L-.22:continue
        q=ramp(t,L-.22,L);up=6+150*(1-eo(q,2)) if t<L else 6+12*math.exp(-(t-L)*10);al=clamp(q*2.5);w=(t1-t0)*tl.pps
        fd={'a3':(.4,.7),'a2':(.04,.25)}.get(a['row'],(0,0));k=ramp(t,L+.05,L+.3)
        slab(c,cam,Plane(tl.pl.at(tl.u(t0),v,up),tl.pl.U,tl.pl.V),max(w,2.),h,5,aclip(max(w,2.),h,a['name'],TK[a['bus']],t0,tl.pps,a['row'],REF[a['bus']],a=al,flash=.32*math.exp(-max(t-L,0)*10) if t<L+.5 else 0,fin=min(fd[0]*k,(t1-t0)*.4),fout=min(fd[1]*k,(t1-t0)*.45)),a=al)
    if stand and t>b22-.02:
        fl=ss5(ramp(t,b24-1.5,b24-.4));u=tl.u(T);city(c,cam,tl,T,hmax=keys(t,[(b22,0.),(b22+.12,430.),(b23-.2,430.),(b23+.9,150.)])*(1-fl)+.01,step=9.,u0=max(-1250,-tl.hw),u1=min(460,tl.hw),alpha=1-ss(ramp(t,b24-.9,b24-.4)))
    if b25+1.2<t<b26+.2 or b30+1.<t<b36:          # level automation: the music steps back under each voice
        k=ramp(t,b25+1.2,b25+1.45)*(1-ramp(t,b26-.1,b26+.1)) if t<b26+.2 else .8*ramp(t,b30+1.,b30+2.)*(1-ramp(t,b36-.4,b36));v,h=tl.v['a1'];top_=v+h*.5 if t<b26+.2 else v;hh=h*.5 if t<b26+.2 else h;pts=[]
        for q,(x,db_) in enumerate(PJ['auto']):
            if x<max(A,10.67) or x>min(Z,113.5):continue
            du=PJ['duck'][q][1];vis=1.
            if t<b26+.2:
                vis=max([ss(ramp(x,a['t0']-1.1,a['t0']-.5))*(1-ss(ramp(x,a['t1']+.5,a['t1']+1.2)))*ss(ramp(t,born(a),born(a)+.3)) for a in AUD if a['row']=='a2']+[0.])
            pts.append((tl.u(x),top_+hh*(.40-(db_-3)*.035-du*vis*.075)))
        if len(pts)>1:
            with on(c,cam,tl.pl.lift(16)):
                c.drawPath(poly(pts),P('#1a1408',.5*k,w=6,cap=True));c.drawPath(poly(pts),P(GOLD,k,w=3.2,cap=True))
                if t<b26+.2:
                    for x in(11.0,12.6,15.2,16.4,18.9,20.2):
                        if A<x<Z:q=min(range(len(pts)),key=lambda j:abs(pts[j][0]-tl.u(x)));dia(c,*pts[q],8,GOLDL,k)
# the opening music comes from a longer recording; what was cut away is shown with that recording's own level
def _hookx():
    f=os.path.join(AS,'hookx.npy')
    if os.path.exists(f):return np.load(f)
    return TK['hook']
HOOKX=_hookx()
# ---------------------------------------------------- titles, effects, transitions
TB0=b29+.14
def tborn(x):
    if x['row'] in('t1','t2'):
        if x['text'].startswith('COUNTLESS'):return b29+.30
        d=x['t0']-(T0+b29);return b29+.42+.022*abs(d) if abs(d)>.1 else b29+.38
    d=abs(x['t0']-(T0+b28));return b28+1.4+.016*d
def tops(c,cam,tl,t,T,A,Z):
    if t<b28:return
    if t>=b28+.1:          # the grade as one long layer over the whole film
        r=grade_r(t);a,z=max(0.,T-r),min(106.7,T+r)
        if t>b29:a,z=0.,106.7
        v,h=tl.v['lk'];a_,z_=max(a,A-1),min(z,Z+1)
        if z_>a_ and h>6:w=(z_-a_)*tl.pps;x=max(8.,84-tl.hw-tl.u(a_)+14);slab(c,cam,Plane(tl.pl.at(tl.u(a_),v,6),tl.pl.U,tl.pl.V),w,h,5,lambda cc:(bar(w,h,'','lk')(cc),text(cc,'Colour grade',x,h/2+h*.2,h*.62,INK,1,UIB) if h>17 else None))
    for x in FXL+TXT:
        if x['t1']<A or x['t0']>Z:continue
        L=tborn(x)
        if t<L:continue
        v,h=tl.v[x['row']];w=max((x['t1']-x['t0'])*tl.pps-1.5,1.5);q=t-L;fl=.9*math.exp(-q*8) if q<.7 else 0;up=6+20*math.exp(-q*10) if q<.6 else 6
        up+=lifted(x,T,t)*.7;slab(c,cam,Plane(tl.pl.at(tl.u(x['t0']),v,up),tl.pl.U,tl.pl.V),w,h,min(up,6),bar(w,h,x.get('text') or x['name'],x['row'],flash=fl,dark=x['row']!='fx',sz=h*.46,sel=float(x['t0']<=T<x['t1'])*(tl.pps>60)))
NEAR=[(70.7067,b26+.36),(72.04,b26+BT+.02),(72.7067,b26+2*BT),(73.3733,b26+2*BT+1/3),(74.7067,b26+3*BT),(76.04,b26+3*BT+1/3)]
def chipborn(x):
    for T,L in NEAR:
        if abs(T-x['T'])<.02:return L
    d=x['T']-(T0+b26+3*BT);return b26+3*BT+.12+.013*abs(d)
def chips(c,cam,tl,t,T,A,Z):
    if t<b26:return
    for x in CUTS:
        if x['kind']=='cut' or x['T']<A or x['T']>Z or x['T']>106.8:continue
        L=chipborn(x);q=t-L
        if q<0:continue
        s=back(clamp(q/.22),2.) if q<.25 else 1.;hit=math.exp(-abs(t-(x['T']-T0))*7) if b26<t<b32-.5 else 0;tchip(c,cam,tl,x['T'],x['kind'],s*(1+.35*hit),1,h=15+lifted(dict(t0=x['T'],t1=x['T']),T,t),big=clamp(tl.pps*.16,5,34),flash=max(.9*math.exp(-q*7),hit*.8))
def chips_air(c,cam,tl,t):          # the chosen transition leaves the panel and drops onto its cut
    side,_=side_plane(t);v,h=tl.v['v1']
    for T,L in NEAR[:5]:
        if not L-.42<t<L:continue
        q=(t-L+.42)/.42;e=eio(q,2.2);k=TRN[next(x['kind'] for x in CUTS if abs(x['T']-T)<.02)];i=TKIND.index(k);w=(LW-76)/2;hh=279;A_=side.at(30+(i%2)*(w+16)+w/2,92+(i//2)*(hh+52)+hh/2,8);Z=tl.pl.at(tl.u(T),v+h/2+8,16);C=A_*(1-e)+Z*e+np.array([0,-60,190])*math.sin(math.pi*e);pl=Plane(C,(1,0,0),(0,1,0));z=lerp(86,34,e)
        with on(c,cam,pl):lit(c,glow(GOLD),-z*2,-z*2,4*z,4*z,.5);shadow(c,-z/2,-z/2+8,z,z,18,.6);c.drawRRect(rr(-z/2,-z/2,z,z,z*.24),P('#f3e6c4'));icon(c,'trans',0,0,z*.62,'#2a2110')
def tags(c,cam,tl,t,T,A,Z):          # speed and zoom, written on the clips while they are set
    k=ramp(t,b27-.05,b27+.2)*(1-ramp(t,b28-.15,b28+.05))
    if k<=0:return
    v,h=tl.v['v1']
    with on(c,cam,tl.pl.lift(13)):
        for i,s in enumerate(SHOTS):
            if s['t1']<A or s['t0']>Z or s['kind']!='shot':continue
            u0,u1=tl.u(s['t0'])+7,tl.u(s['t1'])-7;q=eo(ramp(t,b27+.05+.05*max(0,s['t0']-T0-b27+1.5),b27+.40+.05*max(0,s['t0']-T0-b27+1.5)))*k
            if q<=0:continue
            Y=lambda z:v+h-16-(z-1)*h*3.2;y0,y1=Y(s['z'][0]),Y(s['z'][1]);x=lerp(u0,u1,q);c.drawPath(poly([(u0,y0),(x,lerp(y0,y1,q))]),P('#0b0c0e',.6*q,w=6,cap=True));c.drawPath(poly([(u0,y0),(x,lerp(y0,y1,q))]),P(GOLD,q,w=3,cap=True));dia(c,u0,y0,8,GOLDL,q)
            if q>.95:dia(c,u1,y1,8,GOLDL,q)
            if abs(s['sp']-1)>.02 and not s['still']:pill(c,(u0+u1)/2,v+58,f"{s['sp']:.1f}×",24,q)
FLAGS=[('Royal forum',0.),('The book',18.7067),('Students',32.04),('Television',42.7067),('Talks',58.7067),('People',80.04)]
def flags(c,cam,tl,t):
    for i,(n,T) in sorted(enumerate(FLAGS),key=lambda q:-(q[0]%2)):flag(c,cam,tl,T+.02,n,lev=i%2,size=30,a=eo(ramp(t,b31+.35+i*.16,b31+.70+i*.16))*(1-ramp(t,b36+.05+i*.03,b36+.3+i*.03)))
# ---------------------------------------------------- side panel
WCW,WCH=152,162;WCL=sorted([l for l in LAY if l['id'][0]=='w'],key=lambda l:int(l['id'][1:]))
def wallcell(j):return 18+(j%3)*(WCW+14),124+(j//3)*(WCH+16)
def side(c,cam,t,T,nf):
    pl,q=side_plane(t)
    if q<=.01 or t>b30+1.0 or t<3.05:return
    if not seen(cam,pl,0,0,LW,LH):return
    act=tabpos(t)
    with on(c,cam,pl):
        panel(c,LW,LH,24);tabs(c,LW,act);k=int(round(act));fr=1-ss(abs(act-k)*2.6)
        c.save();c.clipRect(R(4,66,LW-8,LH-74));tl0=[3.4,b24-1.0,b26-.1,b27,b28,b29][k]
        if k==0 and t<b20+.2:
            sc=scroll(t);sel={'a2_talk':(4.0,5.45),'h_gift':(5.62,b19-1.33),'h_wife':(6.55,b19-.67),'h_close':(7.2,b19)}
            for j,i in enumerate(ORDER):
                x,y=cellpos(j,sc)
                if y>LH or y<-CP:continue
                if j<15:
                    if t<3.60+j*.050:c.drawRRect(rr(x,y,CW,CH,9),P('#ffffff',.045));continue
                    a=1.;fl=.6*math.exp(-(t-3.60-j*.05)*9)
                else:a=ramp(t,4.25+.03*(j-15),4.6+.03*(j-15)) if t<6 else 1.;fl=0
                s=SHOTS[i];L=LAND[i];used=ramp(t,L-.62,L-.4) if i not in(4,6,7) else ramp(t,13.,13.2);z=sel.get(s['id']);se=(ramp(t,z[0],z[0]+.12)*(1-ramp(t,z[1]-.1,z[1]+.1))) if z else 0
                cell(c,x,y,pic('clean',int((live(i,t) if se>0 else still_t(i))*30),1 if t<b19 else 2),s['name'],dtext(i),a*(1-.55*used),se,fl)
                if used>0:c.drawCircle(x+CW-20,y+20,13,P(GOLD,used));c.drawPath(poly([(x+CW-26,y+20),(x+CW-22,y+25),(x+CW-14,y+15)]),P('#1a1408',used,w=3,cap=True))
        elif k==0 and t<b22+.3:          # the fifteen studio clips of the wall
            q0=eo(ramp(t,12.95,13.25));text(c,'TV Al-Hijrah',18,106,25,INK,q0,UIB);text(c,'15 clips',LW-18,106,24,INK3,q0,al=1)
            for j,l in enumerate(WCL):
                x,y=wallcell(j);kk=eo(ramp(t,12.95+.018*j,13.22+.018*j));L=LLAND[l['id']];us=ramp(t,L-.38,L-.30);se=ramp(t,L-.52,L-.44)*(1-ramp(t,L-.36,L-.30))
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
            for T_,L in NEAR:n_=TRN[next(x['kind'] for x in CUTS if abs(x['T']-T_)<.02)];cur[n_]=max(cur.get(n_,0),1-abs(t-L+.42)/.3 if abs(t-L+.42)<.3 else 0)
            tool_trans(c,t-tl0,TPAIRS(),cur,fr)
        elif k==3:tool_speed(c,T,t-tl0,fr)
        elif k==4:tool_colour(c,ss(ramp(t,b28+.15,b28+1.45)),fr,t-tl0)
        elif k==5:tool_text(c,t-tl0,CARDS,2 if t>b29+.05 else -1,fr)
        c.restore()
CARDS=[('THE YEAR|OF IMPACT.',DISP,40),('FROM A DREAM|TO A BOOK.',DISP,36),('COUNTLESS|CONNECTIONS.',DISP,41),('IT WAS ALWAYS|ABOUT THE PEOPLE.',DISP,33),('Behind every talk…',SER,54),('IT IS|A MISSION.',DISP,42)]
def TPAIRS():g=lambda T:pic('clean',int(T*30),1);return [(g(59),g(61)),(g(63),g(64.6)),(g(66.4),g(67)),(g(28),g(46.4)),(g(22),g(23.4)),(g(86),g(89))]
def card_air(c,cam,tl,t):          # the chosen title leaves the panel for its track
    L=b29+.30
    if not L-.36<t<L:return
    q=(t-L+.36)/.36;e=eio(q,2.2);sp,_=side_plane(t);x=next(x for x in TXT if x['text'].startswith('COUNTLESS'));v,h=tl.v['t1'];w1=(x['t1']-x['t0'])*tl.pps;A_=sp.at(LW/2,92+2*166+75,8);Z=tl.pl.at(tl.u(x['t0'])+w1/2,v+h/2,8);C=A_*(1-e)+Z*e+np.array([0,-40,170])*math.sin(math.pi*e);M=slerp(np.stack([sp.U,sp.V,sp.N],1),np.stack([tl.pl.U,tl.pl.V,tl.pl.N],1),e);w,hh=lerp(LW-44,w1,e),lerp(150,h,e);pl=card(C,M,w,hh)
    with on(c,cam,pl):
        shadow(c,6,14,w-12,hh-8,36,.6);bar(w,hh,'COUNTLESS CONNECTIONS.','t1',dark=True,sz=lerp(34,h*.46,e))(c)
# ---------------------------------------------------- the workspace closes into the gold line
def fold(t):return ss5(ramp(t,b36+.05,b36+1.15))
# ---------------------------------------------------- focus: what lies behind the working area goes soft in the close-ups
_q=Sheet(W//4,H//4)
def soft(t):return max(ramp(t,7.26,7.48)*(1-ramp(t,8.9,9.0)),ramp(t,b25+.05,b25+.4)*(1-ramp(t,b26-.05,b26+.35)))
def panels(c,cam,t,nf,T,ui):
    mp,w=monitor_plane(t);im,Tm,kw=screen(t,nf)
    with on(c,cam,mp):monitor(c,im,Tm,b21-.01<t<b25 or b26<t,1.,glowa=(0 if im is None else .9*kw.get('lum',1.)),ui=ui,lum=kw.get('lum',1.),wipe=kw.get('wipe'))
    side(c,cam,t,T,nf)
def background(c,cam,t,nf,T,ui):
    k=soft(t)
    if k<=.02:return panels(c,cam,t,nf,T,ui)
    q=_q.c;q.clear(rgb('#090a0c'));q.save();q.scale(.25,.25);backdrop(q,cam,t,1.);dust(q,cam,t,.8);panels(q,cam,t,nf,T,ui);q.restore();s=.4+4.6*k;b_=cv2.GaussianBlur(_q.a,(0,0),s);im=skia.Image.fromarray(b_,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType);m=skia.Paint(Alphaf=1-.42*k)
    if k<1:panels(c,cam,t,nf,T,ui);m.setAlphaf(ss(k*2.2)*(1-.42*k*k))
    c.drawImageRect(im,R(0,0,W,H),skia.SamplingOptions(skia.FilterMode.kLinear),m)
# ================================================================== one frame of the world
def world(c,t,nf):
    cam=camera(t);c.clear(rgb('#090a0c'));end=t>=b36+1.3;bright=1-.45*ramp(t,b30,b30+1.2)+.25*ramp(t,b32-.4,b32)
    if t<b36+2.:backcloth(c,cam,t,bright*(1-fold(t)));dust(c,cam,t,.8)
    tl=tline(t);T=Tp(t);op=ss5(ramp(t,2.76,3.42)) if t<3.5 else 1.
    if t>2.70:
        ui=1-ramp(t,b36+.5,b36+1.6);background(c,cam,t,nf,T,ui)
        f=fold(t)
        if f<1:
            if op<1:tl.hw=max(tl.hw*op,4)
            if f>0:tl=closing(tl,f)
            A,Z=tl.span(cam);A-=60/tl.pps;Z+=60/tl.pps;al=1-ramp(f,.80,1.)
            c.saveLayerAlpha(None,int(255*al)) if al<1 else c.save()
            base(c,cam,tl);limit=RAW0+40 if 9.5<t<13.6 else None;ruler_(c,cam,tl,t,limit);hq=headq(t);c.save();window(c,cam,tl,hq)
            tops(c,cam,tl,t,T,A,Z);layers(c,cam,tl,t,T,A,Z);clips(c,cam,tl,t,T,A,Z);raw(c,cam,tl,t,A,Z);sound(c,cam,tl,t,T,A,Z);tags(c,cam,tl,t,T,A,Z);chips(c,cam,tl,t,T,A,Z);beats(c,cam,tl,t,T);c.restore();flags(c,cam,tl,t)
            if t>3.1:playhead(c,cam,tl,T,ramp(t,3.15,3.34)*(1-ramp(f,.55,.9)),curtain=1.,pulse=pulse(t))
            heads(c,cam,tl,hq,{r:eo(ramp(t,3.2+.05*k,3.6+.05*k)) for k,r in enumerate(ROW)} if t<4.4 else None)
            c.restore()
            if f>0:closeline(c,cam,tl,f,t)
        fly_clips(c,cam,tl,t);fly_layers(c,cam,tl,t);chips_air(c,cam,tl,t);card_air(c,cam,tl,t)
    if t<4.4:cards(c,cam,t)
    title(c,cam,t);seam(c,cam,tl,t)
    if t<b36+1.2:dust(c,cam,t,.8,near=True)
    return cam,tl
def headq(t):return 1. if t<7.3 else 1-ramp(t,7.3,7.5) if t<8 else max(ramp(t,13.25,13.5)*(1-ramp(t,15.72,15.85)),ramp(t,b24-.6,b24-.3))
def window(c,cam,tl,hq):
    if tl.hw>1400:return
    x0=-tl.hw+3+86*hq;X,Y,D=cam.pt([tl.pl.at(x0,-500,8),tl.pl.at(tl.hw-3,-500,8),tl.pl.at(tl.hw-3,tl.V+260,8),tl.pl.at(x0,tl.V+260,8)])
    if (D<60).any():return
    c.clipPath(poly([(float(a),float(b_)) for a,b_ in zip(X,Y)]),True)
def ruler_(c,cam,tl,t,limit):
    r=(lambda T:0.) if t<b23-.1 else (lambda T:ramp(t,T-T0-.02,T-T0+.06) if t<b24 else (1. if abs(T-Tp(b24))<ei(ramp(t,b24,b24+.9),2)*130 or t>b25 else ramp(t,T-T0-.02,T-T0+.06) if T-T0>b23-.1 else 0.))
    ruler(c,cam,tl,1.,r,limit)
def beats(c,cam,tl,t,T):          # pins on every beat while the cuts are pulled onto them
    if not b22-.3<t<b25+.1:return
    for i,x in enumerate(PJ['beats']):
        q=t-(x-T0)
        if x-T0<b23-.05 or not -.2<q<2.2 or x-T0>b25-.05:continue
        beatmark(c,cam,tl,x,q,i%4==0)
def pulse(t):          # the line glows a little on every beat
    q=(t+1e-6)%BT;return math.exp(-q*7)*(.12 if b20-.3<t<b21 else .5)
def closing(tl,f):
    o=TL.__new__(TL);o.__dict__.update(tl.__dict__);o.v={r:(v*(1-f)+RUL*.3*f,h*(1-f)+.4) for r,(v,h) in tl.v.items()};o.V=tl.V*(1-f)+3;return o
def closeline(c,cam,tl,f,t):
    k=ramp(f,.5,.85)*(1-ramp(t,b36+1.15,b36+1.75));w=lerp(tl.hw,40,ss5(ramp(t,b36+.95,b36+1.7)))
    if k>0:seg(c,cam,tl.pl.at(-w,2,3),tl.pl.at(w,2,3),4,k,1.4)
# ================================================================== words over the picture (drawn without motion blur)
CAP=[(8.15,10.35,'Every clip finds its place'),(16.45,18.25,'Every note takes shape'),(21.52,23.70,'Every cut lands on the beat'),(b28+.42,b29-.42,'Every frame finds its colour'),(b31-.15,b32-.35,'One year, one timeline')]
CAPY=[262]*5
def words(c,t):
    if t<2.7:title(c,camera(t),t,True)
    for (a,z,s),y in zip(CAP,CAPY):
        if not a<t<z+.35:continue
        W_=s.split(' ');sz=74;sp=SER.width(' ',sz);tot=sum(SER.width(w,sz) for w in W_)+sp*(len(W_)-1);x=W/2-tot/2
        for i,w in enumerate(W_):
            k=eo(ramp(t,a+i*.075,a+.42+i*.075));o=ei(ramp(t,z+i*.02,z+.25+i*.02),2);al=k*(1-o);c.save();c.translate(0,34*(1-k)-22*o);text(c,w,x+0,y+3,sz,'#000000',.5*al,SER);text(c,w,x,y,sz,INK,al,SER);c.restore();x+=SER.width(w,sz)+sp
# ================================================================== last screen
Z2=280
def finale(c,t,under):
    """after the recap its last picture goes dark on the hit; the gold line comes back once more and opens into the closing words"""
    c.clear(rgb('#050506'));q=t-b40
    if under is not None and q<.5:z=1+.05*q;c.drawImageRect(under,R(W/2-W*z/2,H/2-H*z/2,W*z,H*z),SAMP,skia.Paint(Alphaf=1-ss(q/.44)))
    k=ss((q-.1)/1.1);out=1-ss(ramp(t,END-.72,END-.08));y0=842;lit(c,glow('#6b4a18',1.5),-300,y0-900,1680,1700,.34*k*out)
    for i,(x,y,z,p,r) in enumerate(DUST):
        d=.45+.9*r;sx=W/2+x*.42*d+18*math.sin(q*.5+i);sy=(H*.5+y*.55*d-34*q*d+4000)%(H+80)-40;rr_=2+7*p*d;lit(c,glow(GOLD),sx-rr_,sy-rr_,2*rr_,2*rr_,(.12+.5*r*p)*k*out*(.6+.4*math.sin(q*1.7+i*3)))
    op=ss5(ramp(q,.16,.62));w=lerp(2,520,op);fl=math.exp(-q*5);s=1+.006*q;f=DISP;tw=f.width('2026',Z2,-.012)
    # the line: whole height on the hit, then it gathers to the height of the title and opens
    g=ss5(ramp(q,.02,.24));ya,yb=lerp(-40,y0-272,g),lerp(H+40,y0+64,g);la=(1-ramp(op,.72,1.))*out
    if la>0:
        for sg in((-1,1) if op>0 else (0,)):
            x=W/2+sg*w;fd=130*g;softbeam(c,x-130,ya-40*g,260,yb-ya+80*g,GOLD,2.6,la*(.25+.5*fl),fd,fd);softbeam(c,x-26,ya-20*g,52,yb-ya+40*g,GOLD,2.0,la*.8,fd*.6,fd*.6);c.drawRect(R(x-2.1,ya,4.2,yb-ya),grad(0,ya,0,yb,[(GOLDL,la*(1-g)),(GOLDL,la),(GOLDL,la),(GOLDL,la*(1-g))],[0,.12,.88,1]))
        lit(c,glow('#FFE7AE',2.0),W/2-800,H/2-900,1600,1800,.30*fl*la)
    if op>0:
        c.save();c.clipRect(R(W/2-w,0,2*w,H));c.translate(W/2,y0);c.scale(s,s);lit(c,glow(GOLD,1.8),-700,-420,1400,700,(.45*math.exp(-max(q-.3,0)*3)+.10)*out)
        text(c,'2026',0,6,Z2,'#000000',.5*out,f,-.012,al=.5);text(c,'2026',0,0,Z2,INK,out,f,-.012,al=.5,paint=goldp(0,-206,0,8,out));x=(q-.62)/1.5
        if 0<x<1:
            c.saveLayer();text(c,'2026',0,0,Z2,INK,1,f,-.012,al=.5);p=grad(-tw/2-160+(tw+320)*x-130,0,-tw/2-160+(tw+320)*x+130,60,[('#ffffff',0),('#fffdf2',.85*out),('#ffffff',0)]);p.setBlendMode(skia.BlendMode.kSrcIn);c.drawRect(R(-tw,-300,2*tw,360),p);c.restore()
        c.restore()
    g=eo(ramp(q,.40,.95));c.drawRect(R(W/2-400*g,y0+64,800*g,3),grad(W/2-400,0,W/2+400,0,[(GOLD,0),(GOLD,out),(GOLD,0)]))
    swap=b41-.16-b40
    for i,(s_,d) in enumerate((('A YEAR OF STORIES,',.50),('IMPACT & INSPIRATION',.66))):
        k=eo(ramp(q,d,d+.55));o=ei(ramp(q,swap+i*.03,swap+.22+i*.03),2);line(c,s_,y0+158+i*78,56,k,o,out,INK)
    for i,(s_,beat) in enumerate((('365 DAYS.',0),('COUNTLESS STORIES.',1),('ONE PURPOSE.',2))):
        k=eo(ramp(t,b41+beat*BT-.05,b41+beat*BT+.40));line(c,s_,y0+158+i*82,58,k,0,out,GOLDL if i==2 else INK,gold=i==2)
def line(c,s,y,size,k,o,out,col,gold=False):
    a=k*(1-o)*out
    if a<=.004:return
    c.save();c.clipRect(R(0,y-size*.95,W,size*1.3));dy=size*1.1*(1-k)-size*.7*o;text(c,s,W/2,y+dy,size,col,a,DISPM if not gold else DISP,.012,al=.5,paint=goldp(0,y+dy-size*.75,0,y+dy+4,a) if gold else None);c.restore()
