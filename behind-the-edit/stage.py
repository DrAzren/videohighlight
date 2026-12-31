"""The workspace: preview monitor, media library, inspector and timeline, all drawn from the recap's own project data."""
from engine import *
import sys
RC=os.path.join(HERE,'..','recap');sys.path.insert(0,RC)
from edl import b
PJ=json.load(open(os.path.join(AS,'project.json')));TK=dict(np.load(os.path.join(AS,'tracks.npz')));HZ=120
T0=b(18);END=60.                                        # while the timeline plays, second t of this film is second T0+t of the recap
B=lambda bar,beat=0:b(bar,beat)-T0                      # bar and beat of the recap -> seconds here
def heard(t):          # the second of the recap's soundtrack that is heard at t: bars 16-17 under the title, bars 20-37 without a break under the edit, bar 39 to the end under the closing titles
    return b(16)+t if t<B(20) else T0+t if t<B(38) else b(39)-B(38)+t
SHOTS=[s for s in PJ['shots']];SID={s['id']:s for s in SHOTS};LAY=PJ['layers']
CO=dict(v1=('#56708c','#2a3441'),ov=('#6a78b8','#2b3152'),t1=('#e3b75f','#c9973f'),t2=('#b8955a','#8f6f38'),fx=('#8d7bbb','#5d4f86'),lk=('#7a6aa8','#463b69'),a1=('#8fe6d6','#17443f'),a2=('#9fb6ff','#26365f'),a3=('#cfe8c2','#34492f'),a4=('#ffbca5','#6a3529'),a5=('#ffb6c8','#5e3140'))
NAMES=dict(t1='T1',t2='T2',fx='FX',lk='LK',ov='V2',v1='V1',a1='A1',a2='A2',a3='A3',a4='A4',a5='A5')
def kind(e):return {'score':'a1','hook':'a1','voice':'a2','amb':'a3'}.get(e['bus']) or ('a4' if e['d']>2 else 'a5')
def sname(e):
    if e['bus'] in('score','hook'):return 'Soundtrack' if e['bus']=='score' else 'Soundtrack, opening'
    if e['bus']=='voice':return 'Voice'
    if e['bus']=='amb':return 'Audience' if e['d']<3.5 and e['t']>30 else 'Hall'
    d=e['d'];return 'Riser' if abs(d-3.6)<.01 else 'Heartbeat' if abs(d-2.82)<.01 else 'Impact' if d>2 else 'Whoosh' if d>1 else 'Page turn' if d>.5 else 'Shutter'
VLEN={11.35:4.1,15.55:2.2,19.34:1.5}
AUD=[]
for e in PJ['sound']:
    d=e['d'];d=14.97 if e['bus']=='hook' else 113.6-10.67 if e['bus']=='score' else VLEN.get(e['t'],d) if e['bus']=='voice' else {6.0:2.6,2.2:1.6,2.82:.28}.get(d,d);t=10.67 if e['bus']=='score' else e['t']
    AUD.append(dict(row=kind(e),t0=t,t1=min(t+d,113.6),name=sname(e),bus=e['bus'],id=f"{e['bus']}{e['t']}"))
def tidy(L):          # sounds that overlap on one row are shown end to end, as an editor would trim them
    o=[]
    for r in('a2','a3','a4','a5'):
        q=sorted((dict(a) for a in L if a['row']==r),key=lambda a:a['t0'])
        for a,z in zip(q,q[1:]):a['t1']=min(a['t1'],z['t0']-.03)
        o+=[a for a in q if a['t1']-a['t0']>.05]
    return [a for a in L if a['row']=='a1']+o
AUD=tidy(AUD)
TXT=[t for t in PJ['titles'] if t['kind']!='gfx'];GFX=[t for t in PJ['titles'] if t['kind']=='gfx']
def pack(L,key):          # never two titles on top of each other on one row
    r=[[],[]]
    for t in sorted(L,key=lambda t:t['t0']):
        q=0 if t['kind']=='title' else 1
        if r[q] and r[q][-1]['t1']>t['t0']+.02 and not(r[1-q] and r[1-q][-1]['t1']>t['t0']+.02):q=1-q
        t=dict(t,row=('t1','t2')[q])
        if r[q] and r[q][-1]['t1']>t['t0']-.02:
            if t['t0']-r[q][-1]['t0']>.35:r[q][-1]['t1']=t['t0']-.02
            else:continue
        r[q].append(t)
    return r[0]+r[1]
TXT=pack(TXT,0)
TRN={'xf':'Dissolve','whip':'Whip pan','flash':'Flash','punch':'Punch zoom','page':'Page turn','leak':'Light leak','dip':'Dip to black'}
CUTS=[dict(T=s['t0'],kind=s['tr'][0],d=s['tr'][1],i=i) for i,s in enumerate(SHOTS) if i]
FXL=[dict(row='fx',t0=s['t0'],t1=s['t0']+s['tr'][1],name='Light leak') for s in SHOTS if s['tr'][0]=='leak']+[dict(row='fx',t0=g['t0'],t1=g['t1'],name=g['text']) for g in GFX]
FXL=sorted(FXL,key=lambda g:g['t0'])
for a,z in zip(FXL,FXL[1:]):a['t1']=min(a['t1'],z['t0']-.02)
FXL=[g for g in FXL if g['t1']-g['t0']>.05]
def tc(T,f=True):T=max(T,0);n=int(T*30+1e-4);return f'{n//1800:02d}:{n//30%60:02d}'+(f':{n%30:02d}' if f else '')
# ------------------------------------------------------------------ icons (drawn, all with a meaning)
def icon(c,k,x,y,s,col=INK2,a=1.):
    p=P(col,a,w=max(s*.075,1.6),cap=True);f=P(col,a);h=s/2
    if k=='film':
        c.drawRRect(rr(x-h,y-h*.76,s,s*.76,s*.1),p)
        for i in(-.27,.27):c.drawLine(x+i*s,y-h*.76,x+i*s,y+h*.76,p)
        for i in(-1,1):c.drawLine(x-h,y+i*s*.0,x-.27*s,y+i*s*.0,p);c.drawLine(x+.27*s,y,x+h,y,p)
    elif k=='note':c.drawCircle(x-s*.22,y+s*.3,s*.14,f);c.drawCircle(x+s*.26,y+s*.2,s*.14,f);c.drawLine(x-s*.09,y+s*.3,x-s*.09,y-s*.36,p);c.drawLine(x+s*.39,y+s*.2,x+s*.39,y-s*.46,p);c.drawLine(x-s*.09,y-s*.36,x+s*.39,y-s*.46,p)
    elif k=='text':c.drawLine(x-s*.32,y-s*.36,x+s*.32,y-s*.36,p);c.drawLine(x,y-s*.36,x,y+s*.38,p)
    elif k=='trans':
        for q in(-1,1):t=skia.Path();t.moveTo(x+q*h*.92,y-h*.66);t.lineTo(x+q*h*.92,y+h*.66);t.lineTo(x,y);t.close();c.drawPath(t,f if q<0 else p)
    elif k=='speed':c.drawArc(R(x-h,y-h*.8,s,s),160,220,False,p);c.drawLine(x,y+h*.2,x+h*.45,y-h*.4,p);c.drawCircle(x,y+h*.2,s*.06,f)
    elif k=='wheel':c.drawCircle(x,y,h*.9,p);c.drawCircle(x+h*.25,y-h*.2,s*.11,f)
    elif k=='mic':c.drawRRect(rr(x-s*.15,y-h,s*.3,s*.58,s*.15),p);c.drawArc(R(x-s*.3,y-s*.36,s*.6,s*.6),0,180,False,p);c.drawLine(x,y+s*.25,x,y+s*.45,p)
    elif k=='people':c.drawCircle(x-s*.16,y-s*.16,s*.15,p);c.drawArc(R(x-s*.46,y+s*.06,s*.6,s*.6),180,180,False,p);c.drawCircle(x+s*.24,y-s*.1,s*.11,p);c.drawArc(R(x+.02*s,y+s*.1,s*.44,s*.44),200,150,False,p)
    elif k=='hit':
        for q,l in((-.36,.18),(-.18,.42),(0,.8),(.18,.42),(.36,.18)):c.drawLine(x+q*s,y-l*h,x+q*s,y+l*h,p)
    elif k=='leak':c.drawCircle(x,y,s*.17,f);[c.drawLine(x+math.cos(q*math.pi/4)*s*.29,y+math.sin(q*math.pi/4)*s*.29,x+math.cos(q*math.pi/4)*s*.44,y+math.sin(q*math.pi/4)*s*.44,p) for q in range(8)]
    elif k=='play':t=skia.Path();t.moveTo(x-s*.28,y-s*.38);t.lineTo(x+s*.38,y);t.lineTo(x-s*.28,y+s*.38);t.close();c.drawPath(t,f)
    elif k=='pause':c.drawRRect(rr(x-s*.28,y-s*.36,s*.19,s*.72,s*.05),f);c.drawRRect(rr(x+s*.09,y-s*.36,s*.19,s*.72,s*.05),f)
    elif k=='layers':
        for q in(-.24,.02,.28):t=skia.Path();t.moveTo(x-h*.9,y+q*s);t.lineTo(x,y+(q-.24)*s);t.lineTo(x+h*.9,y+q*s);t.lineTo(x,y+(q+.24)*s);t.close();c.drawPath(t,p)
RICO=dict(t1='text',t2='text',fx='leak',lk='wheel',ov='layers',v1='film',a1='note',a2='mic',a3='people',a4='hit',a5='hit')
# ------------------------------------------------------------------ panels
def panel(c,w,h,r=22,a=1.,top='#1d2026',bot='#131519',edge=.10,sh=1.):
    if sh:shadow(c,-6,10,w+12,h+18,70,.62*a*sh)
    c.drawRRect(rr(0,0,w,h,r),grad(0,0,0,h,[(top,a),(bot,a)]))
    c.drawRRect(rr(.8,.8,w-1.6,h-1.6,r-.8),_edge(w,h,edge*a))
def _edge(w,h,e):p=grad(0,0,w*.2,h,[('#fff0cf',e*2.4),('#ffffff',e*.7),('#ffffff',e*.45)],[0,.25,1]);p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(1.6);return p
MW,MH,MX,MY=580,1106,20,62          # monitor panel, and where the 540 x 960 picture sits in it
def monitor(c,img,T,play=True,a=1.,prev=None,wipe=None,lum=1.,glowa=0.,tot=113.6,ui=1.,title='Preview',rim=0.,btn=0.):
    """img: the picture. wipe: (second picture, 0..1): everything left of the gold line shows the second one"""
    if ui>0:
        panel(c,MW,MH,24,a*ui)
        if rim>0:          # its frame glows with the music
            for w_,b_ in((26,.05),(12,.12),(4.2,.40)):c.drawRRect(rr(.8,.8,MW-1.6,MH-1.6,23),P(GOLD,clamp(b_*rim),w=w_,blend=ADD))
        text(c,title,MX+4,42,27,INK2,a*ui,UIB);text(c,'1080 × 1920',MW-MX-4,42,24,INK3,a*ui,al=1)
        y=MY+960+50;text(c,tc(T),MX+4,y,30,GOLD,a*ui,UIB,tn=True);text(c,tc(tot),MW-MX-4,y,27,INK3,a*ui,tn=True,al=1);(c.drawCircle(MW/2,y-10,24+19*btn,P(GOLD,.20*btn*a*ui)),c.drawCircle(MW/2,y-10,24+19*btn,P(GOLDL,.95*btn*a*ui,w=2.6))) if btn>.01 else None;icon(c,'pause' if play else 'play',MW/2,y-10,34+12*btn,mixc(INK,GOLDL,btn),a*ui);c.drawRect(R(MX,MY+965,540,3),P('#ffffff',.14*a*ui));c.drawRect(R(MX,MY+965,540*clamp(T/tot),3),P(GOLD,.95*a*ui))
    if glowa>0:lit(c,glow('#8a7a5a',1.4),MX-300,MY-240,1140,1440,glowa*.35)
    c.save();c.clipRRect(rr(MX,MY,540,960,10*ui),True)
    c.drawRect(R(MX,MY,540,960),P('#050506'))
    if img is not None:c.drawImageRect(img,R(MX,MY,540,960),SAMP,skia.Paint(Alphaf=lum))
    if wipe:
        w2,q=wipe;x=540*q;c.save();c.clipRect(R(MX,MY,x,960));c.drawImageRect(w2,R(MX,MY,540,960),SAMP,skia.Paint(Alphaf=1));c.restore()
        if 0<q<1:lit(c,beam(GOLD),MX+x-46,MY,92,960,.55);c.drawRect(R(MX+x-1.6,MY,3.2,960),P(GOLDL))
    c.restore()
    if ui>0:p=P('#ffffff',.10*a*ui,w=1.2);c.drawRRect(rr(MX,MY,540,960,10),p)
LW,LH=520,1106;CW,CH,CP=152,270,318;TABS=['film','note','text','trans','wheel'];TABN=['Media','Audio','Text','Transitions','Colour']
def cellpos(i,scroll):return 18+(i%3)*(CW+14),78+(i//3)*CP-scroll
def tabs(c,w,act,a=1.):
    x=30
    for i,k in enumerate(TABS):
        q=clamp(1-abs(act-i));col=mixc(INK3,GOLD,q);icon(c,k,x+14,34,28,col,a);x+=44
        if q>.01:x+=text(c,TABN[i],x,43,26,GOLD,q*a,UIB)*ss(q)+18*q
        x+=16
    c.drawRect(R(18,62,w-36,1.4),P('#ffffff',.08*a))
def cell(c,x,y,img,name,dur,a=1.,sel=0.,flash=0.,hole=0.):
    r=rr(x,y,CW,CH,9);c.drawRRect(r,P('#22262d',a))
    if img is not None and hole<1:
        c.save();c.clipRRect(r,True);c.drawImageRect(img,R(x,y,CW,CH),SAMP,skia.Paint(Alphaf=a*(1-hole)))
        c.drawRect(R(x,y+CH-52,CW,52),grad(0,y+CH-52,0,y+CH,[('#000000',0),('#000000',.72*a)]));text(c,dur,x+CW-9,y+CH-11,21,INK,a,UIB,tn=True,al=1)
        if flash>0:c.drawRect(R(x,y,CW,CH),P('#fff6df',flash))
        c.restore()
    if hole>0:p=P(GOLD,.5*hole*a,w=2);p.setPathEffect(skia.DashPathEffect.Make([9,7],0));c.drawRRect(rr(x+2,y+2,CW-4,CH-4,8),p)
    if sel>0:c.drawRRect(rr(x-2,y-2,CW+4,CH+4,11),P(GOLD,sel*a,w=4.5))
    named(c,name,x+1,y+CH+27,21.5,CW+4,INK2,a,UI)
# ------------------------------------------------------------------ timeline
ROW=['t1','t2','fx','lk','ov','v1','a1','a2','a3','a4','a5'];RUL=46;GAP=7
class TL:
    """geometry of the timeline at one moment: film time T sits at u=(T-Tc)*pps, rows are stacked along v"""
    def __init__(s,pps,Tc,ht,nl=3,hw=560,tilt=50,O=(0,0,40)):
        s.pps,s.Tc,s.nl,s.hw=pps,Tc,nl,hw;s.z=dict.fromkeys(ROW,0.);s.ex=0.;a=math.radians(tilt)          # z: how far each row hangs above the desk, ex: how far they have come apart
        s.pl=Plane(np.array(O,float),(1,0,0),(0,math.cos(a),math.sin(a)));s.v={};v=RUL+8
        for r in ROW:
            h=ht[r];s.v[r]=(v,h);v+=h+(GAP if h>3 else GAP*h/3)
        s.V=v+6
    def u(s,T):return (T-s.Tc)*s.pps
    def T(s,u):return s.Tc+u/s.pps
    def mid(s,r):v,h=s.v[r];return v+h/2
    def lane(s,k):v,h=s.v['ov'];q=h/s.nl;return v+k*q,q-min(3,q*.18)
    def span(s,cam,m=1.):          # film time on screen (coarse, for skipping what is out of view)
        return s.T(-s.hw),s.T(s.hw)
def base(c,cam,tl,a=1.,heads=1.,grid=1.,openq=None,beat=0.):
    """the empty timeline: panel, rows, ruler. openq: row -> 0..1 while the workspace unfolds; beat: how hard the music hits right now"""
    q=lambda r:1. if openq is None else openq.get(r,1.);hw=tl.hw
    with on(c,cam,tl.pl):
        x,y=-hw,-10;w,h=2*hw,tl.V+22;H_=rr(x,y,w,h,24)
        shadow(c,x-10,y+16,w+20,h+30,110,.8*a);c.drawRRect(H_,grad(0,y,0,y+h,[('#1b1f26',.96*a),('#0e1014',.97*a)]))
        c.save();c.clipRRect(H_,True);lit(c,glow('#3d5f86',1.4),x-w*.1,y-h*.75,w*.8,h*1.5,.30*a);lit(c,glow('#8a6526',1.4),x+w*.42,y+h*.15,w*.75,h*1.5,(.16+.22*beat)*a);c.restore()
        c.translate(x,y);c.drawRRect(rr(.8,.8,w-1.6,h-1.6,23),_edge(w,h,.14*a));c.translate(-x,-y);p=grad(-hw,0,hw,0,[(GOLD,0),(GOLDL,(.30+.70*beat)*a),(GOLD,0)],blend=ADD);c.drawRect(R(x+26,y+h-2.6,w-52,2.6),p);c.drawRect(R(x+26,y,w-52,1.8),p)
        if tl.ex>.3:return
        for r in ROW:
            v,hh=tl.v[r];k=q(r)
            if hh<2 or k<=0:continue
            aud=r[0]=='a';f=1-clamp(tl.ex/.3);c.drawRect(R(-hw+3,v,(2*hw-6)*k,hh),grad(0,v,0,v+hh,[('#ffffff',(.046 if not aud else .036)*a*f),('#ffffff',(.031 if not aud else .024)*a*f)]))
            if 0<k<1:lit(c,glow(CO[r][0],2.),-hw+3+(2*hw-6)*k-90,v+hh/2-60,180,120,.9*a*(1-k*.4));c.drawRect(R(-hw+3,v+hh-2,(2*hw-6)*k,2),grad(-hw+3,0,-hw+3+(2*hw-6)*k,0,[(CO[r][0],0),(CO[r][0],.9*a)]))
            if r=='ov' and hh>8:
                for i in range(1,int(math.ceil(tl.nl))):c.drawRect(R(-hw+3,v+hh/tl.nl*i-1.4,(2*hw-6)*k,1.2),P('#000000',.35*a*f))
def glass(c,cam,tl,r,a=1.):
    """one row of the timeline as its own sheet of glass, hanging above the desk"""
    v,h=tl.v[r];k=ss(tl.ex/.35)*a
    if k<=.01 or h<3:return
    hw=tl.hw;col=CO[r][0]
    with on(c,cam,tl.pl.lift(tl.z[r]-1)):
        shadow(c,-hw+20,v+8,2*hw-40,h+4,26,.42*k);q=rr(-hw+3,v-3,2*hw-6,h+6,10);c.drawRRect(q,grad(0,v,0,v+h,[('#20262f',.86*k),('#12151b',.86*k)]));lit(c,beam(col,1.6),-hw*.9,v-3,hw*1.8,h+6,.16*k);c.drawRRect(q,P(col,.62*k,w=1.8));c.drawRect(R(-hw+12,v+h+1.4,2*hw-24,2.4),grad(-hw,0,hw,0,[(col,0),('#ffffff',.85*k),(col,0)],blend=ADD))
def ruler(c,cam,tl,a=1.,mk=None,limit=None):
    """time scale; mk(T) -> 0..1 strength of the beat marker at film time T"""
    A,Z=tl.span(cam);A=max(A,0);Z=min(Z,limit or 113.6)
    st=next((q for q in(1,2,5,10,20,30) if q*tl.pps>92),60)
    with on(c,cam,tl.pl):
        c.save();c.clipRect(R(-tl.hw+4,-8,2*tl.hw-8,tl.V+14))
        sub=st/5 if st>=5 else st/4 if st==2 else .25
        k=math.ceil(A/sub-1e-6)
        while k*sub<=Z:
            T=k*sub;u=tl.u(T);M=abs(T/st-round(T/st))<1e-3;c.drawRect(R(u-.8,RUL-(18 if M else 9),1.6,18 if M else 9),P(INK3,(.75 if M else .4)*a))
            if M:text(c,f'{int(round(T))//60:02d}:{int(round(T))%60:02d}',u+7,RUL-16,22,INK2,.8*a,tn=True)
            k+=1
        if mk:
            for i,T in enumerate(PJ['beats']):
                if A-.1<=T<=Z+.1 and (m:=mk(T))>0:
                    u=tl.u(T);bar=i%4==0;s=(7.5 if bar else 5.2);t=skia.Path();y=RUL-1;t.moveTo(u,y-s);t.lineTo(u+s,y);t.lineTo(u,y+s);t.lineTo(u-s,y);t.close();c.drawPath(t,P(GOLD if not bar else GOLDL,m*a))
        c.restore()
def heads(c,cam,tl,a=1.,openq=None):
    if a<=0:return
    for r in ROW:
        with on(c,cam,tl.pl.lift(tl.z[r])):
            v,h=tl.v[r];k=1. if openq is None else openq.get(r,1.)
            if h<17 or k<=.02:continue
            x=-tl.hw+10;c.drawRRect(rr(x,v,74,h,8),P('#23272e',a*k));s=min(26,h*.62)
            if h>58:icon(c,RICO[r],x+37,v+h/2-13,s,mixc(CO[r][0],INK,.15),a*k);text(c,NAMES[r],x+37,v+h/2+26,20,INK2,a*k,UIB,al=.5)
            else:icon(c,RICO[r],x+22,v+h/2,min(s,20),mixc(CO[r][0],INK,.15),a*k);text(c,NAMES[r],x+38,v+h/2+7,19,INK2,a*k,UIB)
FLAT=None;FLATF=skia.ColorFilters.Matrix([.70,.14,.04,0,.075, .07,.77,.04,0,.080, .07,.14,.67,0,.090, 0,0,0,1,0])          # how a clip looks before the grade
def strip(c,w,h,get,t0,pps,asp=9/16,a=1.,clipx=(-1e9,1e9)):
    """film strip: pictures side by side, each showing the moment it stands on"""
    tw=h*asp
    if w<tw:n=1
    else:n=int(math.ceil(w/tw))
    p=skia.Paint(Alphaf=a);pf=skia.Paint(Alphaf=a);pf.setColorFilter(FLATF)
    for i in range(n):
        T=t0+(i*tw+min(tw,w)*.5)/pps
        if (i+1)*tw<clipx[0] or i*tw>clipx[1]:continue
        im=get(T)
        if im is None:continue
        q_=pf if FLAT and FLAT(T) else p
        if n==1 and w<tw:iw,ih=im.width(),im.height();cw=iw*w/tw;c.drawImageRect(im,R((iw-cw)/2,0,cw,ih),R(0,0,w,h),SAMP,q_)
        else:c.drawImageRect(im,R(i*tw,0,tw,h),SAMP,q_)
def film(red=2,step=4,name='clean',a=0,z=3399):return lambda T:pic(name,int(clamp(int(T*30/step)*step,a,z)),red)
def shotfilm(s,red=2,step=4,name='clean'):a,z=int(math.ceil(s['t0']*30-1e-3)),int(s['t1']*30-1e-3)-1;return lambda T:pic(name,int(clamp(int(T*30/step)*step,a,z)),red)
def layfilm(l,step=6):return lambda T:pic('layers',f"{l['id']}|{int(clamp(int((T-l['t0'])*30/step)*step,0,78))}",1)
def slab(c,cam,pl,w,h,th,face,side='#0c0f13',a=1.,part=''):
    """a clip with thickness: pl is its top face; part draws only its 'side' or only its 'face'"""
    if th>.6 and part!='face':
        with on(c,cam,Plane(pl.at(0,h),pl.U,-pl.N)):c.drawRect(R(0,0,w,th),P(side,a))
    if part!='side':
        with on(c,cam,pl):face(c)
def named(c,name,x,y,sz,room,col=INK,a=1.,face=UIB):
    """a clip's name: shown once its first word fits, and softly faded at the end where the clip is too short for all of it"""
    w=face.width(name,sz);one=face.width(name.split(' ')[0],sz);a*=clamp((room-max(one,min(w,3.8*sz))+8)/8)
    if a<=.01:return
    if w<=room:text(c,name,x,y,sz,col,a,face);return
    f=min(42,(room-one)*.8+10);text(c,name,x,y,sz,col,a,face,paint=grad(x,0,x+room,0,[(col,a),(col,a),(col,0)],[0,1-f/room,1]))
def vclip(w,h,name,get,t0,pps,col='v1',sel=0.,a=1.,asp=9/16,flash=0.,lab=True,tag=None,x=0.,dim=0.):
    """face of a picture clip"""
    hd,bd=CO[col]
    def face(c):
        r=rr(0,0,w,h,min(8,w*.3,h*.3));c.drawRRect(r,P(bd,a));H0=24 if h>74 else 0
        if H0 and w>5:c.save();c.clipRRect(r,True);c.drawRect(R(0,0,w,H0),P(mixc(hd,bd,.35),a));c.restore()
        if get and h-H0>6 and w>2.5:c.save();c.clipRRect(rr(1.5,H0+1,w-3,h-H0-2.5,min(6,w*.25)),True);c.translate(1.5,H0+1);strip(c,w-3,h-H0-2.5,get,t0,pps,asp,a);c.restore()
        if H0 and lab and w>34:named(c,name,8,18,18,w-14,INK,a)
        if tag and w>60:q=UIB.width(tag,21)+18;c.drawRRect(rr(6,h-38,q,30,7),P('#0b0c0e',.78*a));text(c,tag,15,h-16,21,GOLD,a,UIB)
        if dim>0:c.drawRRect(r,P('#0b0c0e',dim*a))
        if flash>0:c.drawRRect(r,P('#fff3d0',min(flash,1)*a))
        c.drawRRect(rr(.6,.6,w-1.2,h-1.2,min(7.5,w*.3)),P('#ffffff',.16*a,w=1.1) if sel<=0 else P(GOLD,a*sel,w=3.6))
    return face
def bar(w,h,name,col,a=1.,flash=0.,sz=None,dark=False,sel=0.):
    """face of a title or effect clip"""
    hd,bd=CO[col]
    def face(c):
        r=rr(0,0,w,h,min(7,w*.3,h*.3));c.drawRRect(r,grad(0,0,0,h,[(hd,a),(bd,a)]));s=sz or min(h*.5,30)
        if w>30 and h>17:named(c,name,9,h/2+s*.36,s,w-15,'#1a1408' if dark else INK,a)
        if flash>0:c.drawRRect(r,P('#fff3d0',min(flash,1)*a))
        c.drawRRect(rr(.6,.6,w-1.2,h-1.2,min(7,w*.3)),P('#ffffff',.22*a,w=1.1) if sel<=0 else P(GOLDL,a*sel,w=3.4))
    return face
def wave(c,w,h,arr,t0,pps,col,a=1.,pw=.8,gen=(-1e9,1e9),ref=1.,step=2.2):
    """real level of a sound, mirrored round the middle of its clip; gen: film time range that has been drawn"""
    n=int(max(w/step,2));T=t0+np.arange(n)*step/pps;i=(T*HZ).astype(int);k=max(int(step/pps*HZ),1);A=np.zeros(n,np.float32)
    for j in range(k):A=np.maximum(A,arr[np.clip(i+j,0,len(arr)-1)])
    A=(np.clip(A/ref,0,1)**pw)*(h/2-3);ok=(T>=gen[0])&(T<=gen[1]);A=np.where(ok,np.maximum(A,.7),.35);m=h/2;X=np.arange(n)*step;up=np.stack([X,m-A],1);dn=np.stack([X,m+A],1)[::-1]
    p=skia.Path();p.addPoly([skia.Point(float(x),float(y)) for x,y in np.concatenate([up,dn])],True);c.drawPath(p,P(col,a))
REF=dict(score=.80,hook=.85,voice=.92,amb=.55,fx=.55)
def aclip(w,h,name,arr,t0,pps,col,ref=1.,a=1.,flash=0.,gen=(-1e9,1e9),fin=0.,fout=0.,sel=0.,pw=.85,dim=0.,line=None,lq=1.):
    """face of a sound clip: name, waveform, fades (seconds) and level line"""
    hd,bd=CO[col]
    def face(c):
        r=rr(0,0,w,h,min(8,w*.3,h*.3));c.drawRRect(r,P(bd,a));H0=24 if h>74 else 0;c.save();c.clipRRect(r,True)
        c.save();c.translate(0,H0);wave(c,w,h-H0,arr,t0,pps,hd,a*.95,pw,gen,ref);c.restore()
        for q,L in((fin,0),(fout,1)):          # the part a fade takes away is darkened under its curve
            if q>0:
                L0=q*pps;p=skia.Path()
                if L==0:p.moveTo(0,0);p.lineTo(L0,0);p.quadTo(L0*.35,h*.18,0,h)
                else:p.moveTo(w,0);p.lineTo(w-L0,0);p.quadTo(w-L0*.35,h*.18,w,h)
                p.close();c.drawPath(p,P('#06080a',.66*a));s=skia.Path()
                if L==0:s.moveTo(0,h);s.quadTo(L0*.35,h*.18,L0,2)
                else:s.moveTo(w,h);s.quadTo(w-L0*.35,h*.18,w-L0,2)
                c.drawPath(s,P(GOLDL,a,w=2.6));c.drawCircle(L0 if L==0 else w-L0,3.5,5.5,P(GOLDL,a))
        if H0 and w>40:c.drawRect(R(0,0,w,H0),P(mixc(hd,bd,.72),.92*a));named(c,name,9,18,18,w-15,INK,a)
        elif h>19:          # a low clip: the name sits on its own small plate, so the wave never runs through it
            z=min(h*.42,20);nw=UIB.width(name,z);q=clamp((w-nw-34)/14)*a
            if q>.01:c.drawRRect(rr(5,h/2-z*.82,nw+14,z*1.64,5),P(mixc(bd,'#06080a',.35),.94*q));text(c,name,12,h/2+z*.36,z,INK,q,UIB)
        if dim>0:c.drawRRect(r,P('#0b0c0e',dim*a))
        if flash>0:c.drawRRect(r,P('#fff3d0',min(flash,1)*a))
        c.restore();c.drawRRect(rr(.6,.6,w-1.2,h-1.2,min(7.5,w*.3)),P('#ffffff',.18*a,w=1.1) if sel<=0 else P(GOLD,a*sel,w=3.4))
    return face
def tchip(c,cam,tl,T,kind_,s=1.,a=1.,h=14,big=30,flash=0.):
    """transition marker standing on a cut"""
    if s<=.01:return
    v,hh=tl.v['v1'];z=big*s;pl=tl.pl.lift(h);u=tl.u(T)
    with on(c,cam,pl):
        x,y=u-z/2,v+hh/2-z/2+(8 if hh>74 else 0);shadow(c,x,y+3,z,z,9,.7*a);c.drawRRect(rr(x,y,z,z,z*.24),P('#f3e6c4',a));icon(c,'trans',u,y+z/2,z*.62,'#2a2110',a)
        if flash>0:lit(c,glow(GOLD),u-z*2.2,y+z/2-z*2.2,z*4.4,z*4.4,flash)
def playhead(c,cam,tl,T,a=1.,curtain=1.,pulse=0.,head=1.,v1=None):
    """the gold line: the editor's hand"""
    if a<=0:return
    u=tl.u(T);V=v1 or tl.V-4;pl=tl.pl.lift(3)
    with on(c,cam,pl):
        lit(c,beam(GOLD,2.6),u-150,0,300,V,a*(.13+.22*pulse));lit(c,beam(GOLD,2.0),u-26,-4,52,V+8,a*(.42+.4*pulse))
    if curtain>0:
        d=tl.pl.at(u,V/2)-cam.C;curtain*=clamp(.30+1.6*abs(float(d@tl.pl.U))/float(np.linalg.norm(d)))
        with on(c,cam,Plane(tl.pl.at(u,0,3),tl.pl.V,tl.pl.N)):
            p=grad(0,0,0,150,[(GOLD,.34*a*curtain),(GOLD,.10*a*curtain),(GOLD,0.)],[0,.35,1],ADD);c.drawRect(R(0,0,V,150),p)
    with on(c,cam,pl):
        c.drawRect(R(u-1.9,6,3.8,V-6),P(GOLDL,a))
        if head>0:
            t=skia.Path();w=15;t.moveTo(u-w,-6);t.lineTo(u+w,-6);t.lineTo(u+w,14);t.lineTo(u,32);t.lineTo(u-w,14);t.close();c.drawPath(t,goldp(0,-8,0,34,a*head))
