"""The light between the things: the far wall, the glow of the picture on the room, trails, sparks, rings, and the closing title.
behind(t) paints what lies behind the desk, before(c,t) what hangs in the air before it. Both are drawn once per frame and add light only."""
from film import *
QS=Sheet(W//4,H//4);ES=Sheet(W//8,H//8);BK=Sheet();_h=np.zeros((H//2,W//2,3),np.float32)
def env(t,a,z,i=.4,o=.4):return ss(ramp(t,a,a+i))*(1-ss(ramp(t,z-o,z)))
def hit(t,b_,d=5.):return math.exp(-(t-b_)*d) if t>=b_ else 0.
# ------------------------------------------------------------------ the far wall: the whole recap as a slow, blurred wall of pictures
FW=[(r,k) for r in range(7) for k in range(34)];FWS=[i for i,s in enumerate(SHOTS) if s['kind']=='shot']
def farwall(cam,t):
    c=QS.c;c.clear(0);c.save();c.scale(.25,.25);Rr=2500.
    for r,k in FW:
        th=math.radians(-118+k*7.0+(1.5*t+30 if r%2 else -1.5*t-20)%7.0-3.5*(r%2));d=np.array([math.sin(th),0,-math.cos(th)]);y=-2050+r*500
        if d@cam.F<.45:continue
        P0=np.array([d[0]*Rr,y,d[2]*Rr]);X,Y,D=cam.pt([P0]);z=cam.f/max(D[0],100)
        if D[0]<300 or not(-260*z<X[0]<W+260*z and -330*z<Y[0]<H+330*z):continue
        off=int((1.5*t+30 if r%2 else -1.5*t-20)//7.0);i=FWS[(k*7+r*13-off*7)%len(FWS)];U=np.array([math.cos(th),0,math.sin(th)])
        with on(c,cam,Plane(P0-U*128-np.array([0,228,0.]),U,(0,1,0))):c.drawImageRect(pic('clean',int(still_t(i)*30),4),R(0,0,256,456),LIN)
    c.restore();return cv2.GaussianBlur(QS.a[...,:3],(0,0),1.7).astype(np.float32)
# ------------------------------------------------------------------ which light burns when
def burning(t,cam):
    """(clip, second of the clip, strength, tint, options) of every light clip at this moment"""
    k=kick(t);l=loud(t);o=[];w1=(1,1,1)
    def add(n,sec,g,tint=w1,loop=True,**kw):
        if g>.01:o.append((n,sec,g,tint,loop,kw))
    add('burst',t+.16,1.05*env(t,-1,3.4,.1,1.0),loop=False)
    add('silk',t+1.2,(.62+.25*k)*env(t,.7,D0-.2,1.,1.2),cy=.46)
    add('tunnel',.35+(t-D0+.8)*.6,(.40+.22*k)*env(t,D0-.8,D1+.5,.7,.6),sc=1.35,cy=.40,cx=.56)
    add('rays',(t-D1)*.8,(.60+.30*k)*env(t,D1,b24-.1,.5,.6),sc=1.1)
    add('silk',(t-b22)*.8,.42*env(t,b23-.3,b24+.2,.6,.5),flip=True,cy=.36,turn=14)
    add('strings',2.4+(t-b24)*.9,(.50+.62*l)*env(t,b24-.22,b25+.57,.4,.9),cy=.36,sc=1.15)
    add('strings',5.4+(t-b25+.33)*.8,(.34+.45*l)*env(t,b25-.33,b26+.5,.8,.6),cy=.40,sc=1.3,turn=-10,flip=True)
    add('rays',(t-b26)*.8+2,(.42+.3*k)*env(t,b26-.1,bT+.2,.5,.6),flip=True)
    add('leaks',.15+(t-bT)*1.0,.80*env(t,bT-.25,bS+.3,.4,.6),sc=1.15)
    add('tunnel',.2+(t-bS)*1.0,(.46+.36*k)*env(t,bS-.1,b29+.25,.5,.6),sc=1.2,cy=.36)
    add('ink',.7+(t-b29)*.95,(.90+.30*k)*env(t,b29-.3,b30+.15,.5,.7),sc=1.06)
    add('rays',t-b30+1,(.75+.35*k)*env(t,b30-.3,b31+.6,.4,.8),sc=1.1)
    add('burst',t-b30+.12,.55*env(t,b30-.04,b30+1.7,.04,1.2),loop=False,cy=.62,sc=1.2)
    add('silk',t-b31+2.4,.50*env(t,b31-.1,b32+.25,.9,.3),cy=.42)
    add('tunnel',.5+(t-b32)*.62,(.42+.55*k)*env(t,b32-.05,b35+.7,.08,.9),sc=1.25,cy=.38,cx=.5+.05*math.sin(t*.7))
    add('burst',t-b32+.10,.80*env(t,b32-.02,b32+1.8,.02,1.3),loop=False,cy=.60)
    if b35-.3<t<b37:
        X,Y,_=cam.pt([rcentre(t)]);add('vortex',(t-b35)*1.0+.3,(.66+.40*k)*env(t,b35-.2,b37-.45,.7,1.5),cx=float(X[0])/W,cy=float(Y[0])/H,sc=1.25)
        add('leaks',3.3+(t-b36)*.55,.22*env(t,b36,b37-.15,.6,.7))
    return o
def behind(t,nf):
    cam=camera(t);f=_h
    BKc=QS.c;BKc.clear(rgb('#090a0c'));BKc.save();BKc.scale(.25,.25);backdrop(BKc,cam,t,1.15);BKc.restore();g=QS.a[...,:3].astype(np.float32)
    kk=env(t,b24-.17,b26+.4,.3,.5)          # the scenes with the strings: their light lies right beside the monitor and must not burn out
    k=kick(t);wg=(.105+.06*k)*ss(ramp(t,.25,1.4))*(1-.55*env(t,b36+.4,b37,.8,.1))
    if wg>.01:q=farwall(cam,t);cv2.accumulateWeighted;g+=q*np.float32(wg)*np.array([1.08,.98,.92],np.float32)
    if t>4.45:          # the picture lights the wall behind it
        im,_,kw=screen(t,nf)
        if im is not None:
            mp,w=monitor_plane(t);c=ES.c;c.clear(0);c.save();c.scale(.125,.125)
            with on(c,cam,mp.lift(-90)):c.drawImageRect(im,R(MX-150,MY-190,840,1340),SAMP)
            c.restore();a=cv2.GaussianBlur(ES.a[...,:3],(0,0),13).astype(np.float32);g+=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_LINEAR)*np.float32((.42+.22*k)*kw.get('lum',1.)*ss(ramp(t,4.45,5.2))*(1-ss(ramp(t,b36+1.2,b37-.2)))*(1-.55*kk))
    cv2.resize(g,(W//2,H//2),dst=f,interpolation=cv2.INTER_LINEAR)
    for n,sec,gn,tint,loop,kw in burning(t,cam):L=light(n);lay(f,L.loop(sec) if loop else L.at(sec) if 0<=sec<(L.n-2)/60 else np.zeros((9,16,3),np.uint8),gn,tint,**kw)
    if kk>.01:m=np.maximum(f.max(2),1);y=np.maximum(m-100,0);f*=((m-kk*(y-105*(1-np.exp(-y/105))))/m).astype(np.float32)[...,None]          # brighter light bends towards a ceiling and keeps its colour
    for a,z,s in CAP:          # the light leaves room for the words
        k=env(t,a-.1,z+.4,.35,.35)
        if k>.01 and '|' not in s:f*=(1-.66*k*np.exp(-((np.arange(H//2)*2-CAPY+22)/105.)**2)).astype(np.float32)[:,None,None]
    k=env(t,.10,TO+.28,.30,.25)          # and for the opening title
    if k>.01:X,Y,_=cam.pt([(0,-330,20),(0,-330,20)]);yy=np.arange(H//2)[:,None]*2.;xx=np.arange(W//2)[None]*2.;f*=(1-.74*k*np.exp(-np.abs((yy-float(Y[0])-30)/215.)**3.2-np.abs((xx-W/2)/540.)**6)).astype(np.float32)[...,None]
    F_=cv2.resize(f,(W,H),interpolation=cv2.INTER_LINEAR);BK.a[...,:3]=cv2.convertScaleAbs(F_);BK.a[...,3]=255
    c=BK.c;c1=camera(t+SHUT);air(c,cam,c1,t,.95*ss(ramp(t,.1,1.))*(1-ss(ramp(t,b36+1.,b37-.2))));soundring(c,cam,t,False)
    BACK[0]=skia.Image.fromarray(BK.a,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kOpaque_AlphaType)
# ------------------------------------------------------------------ in front
def mrect(cam,t):          # where the monitor's picture lies on screen
    mp,_=monitor_plane(t);X,Y,_=cam.pt([mp.at(x,y,2) for x,y in((MX,MY),(MX+540,MY),(MX+540,MY+960),(MX,MY+960))]);return float(X.min()),float(X.max()),float(Y.min()),float(Y.max())
def before(c,t,nf):
    cam=camera(t);c1=camera(t+SHUT);tl=tline(t);T=Tp(t);x0,x1,y0,y1=mrect(cam,t) if t>TO+.5 else (0,W,560,1360);fade=1-ss(ramp(t,b36+.9,b37-.2))
    air(c,cam,c1,t,.85*ss(ramp(t,.1,.8))*fade,True,2600,clear=(x0-30,x1+30,y0-30,y1+30))
    for f,a,z in((g_title,0,TO+.7),(g_room,TO+.25,b20+.9),(g_deal,FIRST[0][1]-.7,D1+.8),(g_blade,D1-.1,WL),(g_wall,WL-.6,b24+.35),(g_city,b24-.1,b26),(g_cuts,b25-.1,b26+.7),(g_audio,b26-.1,bT+.4),(g_low,bT,b31+.7),(g_trans,bT-.1,bS+.8),(g_speed,bS-.1,b29+.4),(g_colour,b29-.2,b30+.2),(g_titles,HT0-.05,b31+.6),(g_float,b31,b32+.05),(g_sweep,b32-.05,b35+.6),(g_ring,b35-.1,b37-.1)):
        if a<=t<z:f(c,cam,tl,t,T)
vs=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))          # the soft step, for many numbers at once
def along(tl,u,v0,v1,n,seed,h=20):r=rn(seed,n)[:,1];return tl.pl.O+u*tl.pl.U+(v0+(v1-v0)*r)[:,None]*tl.pl.V+h*tl.pl.N          # n places along a cut
def trail(c,cam,f,t,d,w,col=GOLD,a=1.,n=14,core=GOLDL,tail=1.6):ribbon(c,cam,[f(t-d*(1-i/(n-1))) for i in range(n)],w,col,a,core,tail)
def at_line(tl,T,v=None,h=6):return tl.pl.at(tl.u(T),tl.V/2 if v is None else v,h)
def g_title(c,cam,tl,t,T):
    X,Y,_=cam.pt([(0,-330,0)]);x,y=float(X[0]),float(Y[0]);flare(c,x,y,820,1.05*hit(t+.02,0,4.2),streak=1.2);pl=Plane((0,-330,-30),(1,0,0),(0,1,0))
    ring(c,cam,pl,0,0,t+.03,1750,1.15,GOLD,26,.95);ring(c,cam,pl,0,0,t-.09,1500,1.0,COR,12,.45)
    sparks(c,cam,(0,-330,60),t+.05,460,1,3100,1.7,240,None,1.,GOLDL,5.2,2.5,1.,.16);speedlines(c,t+.03,.62,x,y,90,3,.9,r0=330)
    for h in(1,2,3,4):
        q=t-h*BT;ring(c,cam,pl,0,0,q,1250,.62,GOLD if h!=3 else TEAL,11,.50)
        for g in(-1,1):sparks(c,cam,(0,-330+g*245,30),q,46,10+h*2+g,760,.62,300,(g*.0+(1 if g>0 else -1)*.0,g*.4,.8),1.,GOLDL,3.2,2.6,.85)
    if t<.95:
        for k in range(15):trail(c,cam,lambda q:intro_pose(k,max(q,-.12+IDLY[k]))[0]+np.array([0,0,-14.]),t,.30,46,GOLD if k%3 else COR,.62*(1-ss(ramp(t,.35,.95))))
def g_room(c,cam,tl,t,T):
    side_,_=side_plane(t);mp,w=monitor_plane(t)
    if t>TO+.55:trace(c,cam,mp,0,0,MW,MH,(t-TO-.60)/.95,GOLD,1.,7);trace(c,cam,side_,0,0,LW,LH,(t-TO-1.15)/.95,TEAL,.9,6)
    trace(c,cam,tl.pl,-tl.hw,-10,2*tl.hw,tl.V+22,(t-3.90)/1.0,GOLD,1.,7)
    q=t-b20          # the workspace is ready: one wave of light runs over all of it on the bar
    if 0<=q<.9:ring(c,cam,tl.pl.lift(6),0,tl.V/2,q,1150,.9,GOLD,16,.75,asp=.62);trace(c,cam,mp,0,0,MW,MH,q/.8,GOLD,.9,7);trace(c,cam,side_,0,0,LW,LH,q/.8,GOLD,.9,7)
    q=t-4.;P0=at_line(tl,1.9);ring(c,cam,tl.pl.lift(6),tl.u(1.9),tl.V/2,q,980,.85,GOLD,18,.8,asp=.62);sparks(c,cam,P0,q,150,31,1150,.85,1500,tl.pl.N,1.,GOLDL,3.6)
    if 0<=q<.6:X,Y,_=cam.pt([P0]);flare(c,X[0],Y[0],420,.8*hit(t,4.,6),streak=.9)
    for k in range(15):
        t0,t1=cgo(k),cin(k)
        if t0<t<t1+.10:trail(c,cam,lambda q:cardpose(k,min(q,t1),side_)[0],t,.26,40,GOLD,.70*(1-ramp(t,t1-.02,t1+.10))*ramp(t,t0+.03,t0+.2))
        if 0<=t-t1<.45:x,y=cellpos(k,0);sparks(c,cam,side_.at(x+CW/2,y+CH/2,8),t-t1,16,40+k,520,.42,500,side_.N,1.2,GOLDL,2.8)
def flight(i,tl,t):          # the way of clip i from the library to its place, as a curve
    L=LAND[i];d=FD(i);return lambda q:flypos(i,clamp((q-L+d)/d),tl,t)[0]
def g_deal(c,cam,tl,t,T):
    v,h=tl.v['v1']
    for i,L in LAND.items():
        if i in KEEP+(WALL,) or SHOTS[i]['kind']=='black':continue
        big=i<2
        if L-FD(i)<t<L+.05:trail(c,cam,flight(i,tl,t),min(t,L),.26 if big else .20,58 if big else 20,GOLD if big or i%4 else TEAL,.8 if big else .24,12)
        q=t-L
        if 0<=q<.75:
            a,z=edge(i,t) if big else (SHOTS[i]['t0'],SHOTS[i]['t1']);u=tl.u((a+z)/2)
            if abs(u)>tl.hw+200:continue
            if big:ring(c,cam,tl.pl.lift(10),u,v+h/2,q,620,.7,GOLD,15,.85,asp=.55);sparks(c,cam,tl.pl.at(u,v+h*.5,14),q,120,60+i,1050,.7,1700,tl.pl.N,1.1,GOLDL,3.2)
            elif q<.42:sparks(c,cam,tl.pl.at(tl.u(a),v+h*hsh(i,2),14),q,11,60+i,700,.42,1200,tl.pl.N,1.2,GOLDL,2.6,a=.8)
    if D0+.3<t<D1+.1:
        a=ramp(t,D0+.3,D0+.7)*(1-ramp(t,D1-.12,D1+.1));u=tl.u(front(min(t,D1)));curtain(c,cam,tl,u,-4,tl.V,300,.52*a);X,Y,_=cam.pt([tl.pl.at(u,v+h/2,40)]);flare(c,X[0],Y[0],240,.24*a,streak=1.1)
        for j in range(12):
            tj=t-(j+(t*36)%1)/36
            if D0+.35<tj<D1:sparks(c,cam,tl.pl.at(tl.u(front(tj)),v+h*hsh(int(tj*36+.5),3),16),t-tj,8,300+int(tj*36+.5)*3,820,.5,900,tl.pl.N,1.,GOLDL if j%3 else TEAL,3.2)
def rowband(cam,tl,r,u=0.):v,h=tl.v[r];X,Y,_=cam.pt([tl.pl.at(u,v,9),tl.pl.at(u,v+h,9)]);return float(X[0]),float(Y[0]),float(Y[1])
TK['hall']=np.concatenate([np.zeros(int(RAW0*HZ),np.float32),HSND]);REF['hall']=.8
_tt=np.linspace(D1,KB+.7,600);_ss=np.array([src_t(float(q)) for q in _tt])
@functools.lru_cache(8)
def _crumb(j):          # a piece that goes, as grains: where each one lies on the strip, and the colour the picture has there
    tl=tline(CUTT[j]);a,z=([0.]+CUTS_)[j],CUTS_[j];h=tl.v['v1'][1]-32;tw=h*9/16;L=(z-a)*tl.pps;x0=max(int((L-680)//tw),0)*tw;w=L-x0;S_=Sheet(int(w/4)+2,int(h/4)+2);c=S_.c;c.clear(0);c.scale(.25,.25);strip(c,w,h,lambda T:pic('hall',int(clamp(int((T-RAW0)*15/3)*3,0,537)),1),RAW0+a+x0/tl.pps,tl.pps);r=rn(4100+j,5200);x=r[:,0]*w;y=r[:,1]*h;C=S_.a[(y/4).astype(int),(x/4).astype(int),:3][:,::-1].astype(np.float32);m=C.mean(1,keepdims=True);return x+x0-L,y+30,np.clip(m+(C-m)*1.9,0,255),r
def crumble(c,cam,tl,t):
    n=tl.pl.N
    for j in GO:
        if not 0<=t-CUTT[j]<1.25:continue
        x,y,C,r=_crumb(j);rel=CUTT[j]+.02+(-x)/EAT+.05*r[:,2];q=t-rel;ok=(q>0)&(q<.95)
        if not ok.any():continue
        x,y,C,r,rel,q=x[ok],y[ok],C[ok],r[ok],rel[ok],q[ok];P0=tl.pl.O+((CUTS_[j]-np.interp(rel,_tt,_ss))*tl.pps+x)[:,None]*tl.pl.U+(tl.v['v1'][0]+y)[:,None]*tl.pl.V+14*n
        def at(q):e=np.maximum(q,0)[:,None];d=(1-np.exp(-2.6*e))/2.6;w=np.sin(e*7+r[:,6:7]*9);return P0+d*((r[:,3:4]-.80)*900*tl.pl.U-(.10+r[:,4:5])*620*tl.pl.V+(120+r[:,5:6]**1.6*1050)*n)+26*w*e*tl.pl.U-120*e*e*n
        X1,Y1,D1_=cam.pt(at(q));X0,Y0,_=cam.pt(at(q-SHUT*1.1));zf=cam.f/np.maximum(D1_,60);f=np.clip(1-q/.95,0,1);g=np.exp(-q*9)[:,None];dots(c,X0,Y0,X1,Y1,(1.6+3.2*r[:,7]**2)*zf*(.5+.5*f),np.clip(q*30,0,1)*f**.8*(D1_>60),np.clip(C*(1.15+.6*g)+14+60*g,0,255),0,a=1.25);s_=(r[:,7]<.05)&(D1_>60);dots(c,X1[s_],Y1[s_],X1[s_],Y1[s_],8*zf[s_],f[s_],ink(GOLDL),1,a=.9)
def g_blade(c,cam,tl,t,T):
    v,h=tl.v['v1'];fa=env(t,D1+.12,KB+.06,.25,.10);crumble(c,cam,tl,t)
    if fa>.01:
        n_=sum(t>=x for x in CUTT);Bn=[0.]+CUTS_+[35.9]
        for j in range(n_+1):
            if j%2==1 or j==n_:fence(c,cam,tl,'a1','hall',RAW0+Bn[j],RAW0+(Bn[j+1] if j<n_ else 35.9),74,'#A9E08A',.8*fa,T,mid=.5,step=4.,far=.30,near=.8)
    for j in GO:          # the edge that eats the piece
        q=t-CUTT[j]-.02
        if 0<=q<.26:curtain(c,cam,tl,tl.u(RAW0+CUTS_[j])-EAT*q,v-10,v+h+tl.v['a1'][1]+12,120,.85*(1-q/.26),GOLD)
    sp_=abs(src_t(t+.008)-src_t(t-.008))/.016
    if sp_>9 and t<CUTT[-1]:_,ya,yb=rowband(cam,tl,'v1');q=(t*7)%1;speedlines(c,.10+.10*q,.34,n=44,seed=int(t*30),a=clamp((sp_-9)/26)*.75,radial=False,y0=ya-20,y1=yb+20)
    for k,x in enumerate(CUTT):
        q=t-x
        if not 0<=q<.9:continue
        u=tl.u(RAW0+CUTS_[k]);P0=tl.pl.at(u,v+h*.45,20);curtain(c,cam,tl,u,v-30,v+h+130,300,.34*hit(t,x,9));sparks(c,cam,along(tl,u,v-10,v+h+10,230,80+k),q,230,80+k,1250,.75,1900,tl.pl.N,1.25,GOLDL,2.3,glint=.05);ring(c,cam,tl.pl.lift(12),u,v+h/2,q,520,.5,GOLD,9,.7,asp=.62)
        if q<.45:X,Y,_=cam.pt([P0]);flare(c,X[0],Y[0],240,.18*hit(t,x,11),streak=1.7)
    q=t-KB-.20
    if 0<=q<.5:
        for d in(0,):ring(c,cam,tl.pl.lift(12),tl.u(RAW0+CUTS_[-1]),v+h/2,q,760,.5,TEAL,10,.55,asp=.6)
def g_wall(c,cam,tl,t,T):
    mp,_=monitor_plane(t)
    for l in WCL:
        k=int(l['id'][1:]);L=LLAND[l['id']];q=t-L;v,h=tl.lane(tl.nl-1-l['lane']) if tl.nl>4 else tl.v['ov'];w=(l['t1']-l['t0'])*tl.pps;C=tl.pl.at(tl.u(l['t0'])+min(w/2,300),v+h/2,10+(12+l['lane']*14));tx,ty=MX+(k%3)*180,MY+(k//3)*192
        if L-LFD<t<L+.04:trail(c,cam,lambda q_:wallpos(l,clamp((q_-L+LFD)/LFD),tl,t)[0],min(t,L),.20,30,GOLD if k%3 else VIO,.65,11)
        if 0<=q<.55 and t<b24-.002:          # only while the fifteen are on the monitor
            a=(1-q/.55)**1.6;B_=mp.at(tx+90,ty+96,6);s=np.linspace(0,1,18)[:,None];hd=ss(q/.16);Q=C+(B_-C)*s*hd+np.array([0,-70,150.])*np.sin(math.pi*s*hd)
            if T<46:ribbon(c,cam,Q,9,GOLD if k%3 else TEAL,.75*a,edge=np.ones(18)*.9);sparks(c,cam,C,q,16,400+k,520,.42,900,tl.pl.N,1.1,GOLDL,2.6)
            with on(c,cam,mp.lift(3)):
                for w_,b_ in((14,.16),(3.2,.95)):c.drawRect(R(tx+2,ty+2,176,188),P(GOLDL,b_*(1-ramp(q,.12,.5))*ramp(q,.03,.10),w=w_,blend=ADD))
            sparks(c,cam,B_,q-.10,14,440+k,480,.42,500,mp.N,1.2,GOLDL,2.6)
def crest(tl,T,b,hm,n=150,u0=-1250.,u1=6.):          # the top line of one row of the standing music
    v,h=tl.v['a1'];u=np.linspace(max(u0,-tl.hw),u1,n);Tq=tl.Tc+u/tl.pps;i=np.clip((Tq*HZ).astype(int),0,BND.shape[1]-1);A=BND[b][i];A=np.convolve(np.pad(A,4,'edge'),np.hanning(9)/np.hanning(9).sum(),'valid');age=np.clip(T-Tq,0,1.4);up=1-np.exp(-9*age)*np.cos(2*math.pi*3.2*age);H_=A**1.35*hm*(1.-.045*b)*up+10
    P_=tl.pl.O+u[:,None]*tl.pl.U+(v+8+(b+.35)*(h-16)/10)*tl.pl.V+H_[:,None]*tl.pl.N;return P_,vs((u-u[0])/260)*np.clip((T-Tq)/.05+1,0,1)*(.55+.45*A)
def g_city(c,cam,tl,t,T):
    hm=cityh(t)*(1-ss5(ramp(t,b26-.85,b26-.32)));al=ramp(t,b24,b24+.2)*(1-ramp(t,b26-.6,b26-.32))
    if hm<4:return
    for b,col,w in((0,GOLD,9),(4,TEAL,8),(9,VIO,8)):
        P_,E=crest(tl,T,b,hm);ribbon(c,cam,P_,w,col,.90*al,mixc(col,'#ffffff',.7),edge=E)
    v,h=tl.v['a1'];X,Y,_=cam.pt([tl.pl.at(tl.u(T),v+h/2,hm*.35)]);flare(c,X[0],Y[0],260+160*kick(t),(.08+.20*kick(t))*al,streak=1.6)
    for j in range(5):
        tb=b24+j*BT
        if tb<b25-.05 and 0<=t-tb<.95:q=t-tb;ring(c,cam,tl.pl.lift(5),tl.u(T0+tb),v+h/2,q,900 if j==0 else 620,.8,TEAL if j%2 else GOLD,16,.75,asp=.7);sparks(c,cam,along(tl,tl.u(T0+tb),v,v+h,240 if j==0 else 100,500+j,hm*.35),q,240 if j==0 else 100,500+j,1250,.95,1300,tl.pl.N,1.,GOLDL if j%2==0 else '#CFFFF4',2.9,glint=.05)
    for j in range(16):          # single notes leave the tops as grains of light
        tj=math.floor(t*30-j)/30
        if tj<b24+.05 or tj>b25+.2:continue
        b=int(hsh(int(tj*30),2)*10);A=float(BND[b][int(clamp((T0+tj)*HZ,0,BND.shape[1]-1))])
        if A>.35:sparks(c,cam,tl.pl.at(tl.u(T0+tj),v+8+(b+.35)*(h-16)/10,A**1.35*hm),t-tj,7,700+int(tj*30),560,.55,-260,tl.pl.N,.7,mixc(['#E9B44C',TEAL,VIO][b*3//10],'#ffffff',.25),3.)
def g_low(c,cam,tl,t,T):          # three lines of light on the crest of the small standing music
    k=lowcity(t)
    if k>.05:
        for b,col in((0,GOLD),(4,TEAL),(9,VIO)):P_,E=crest(tl,T,b,92*k,130,-tl.hw);ribbon(c,cam,P_,6,col,.80*k,mixc(col,'#ffffff',.7),edge=E)
def g_cuts(c,cam,tl,t,T):
    v,h=tl.v['v1']
    for j,(tb,Tb) in enumerate(RIP):
        q=t-tb;u=tl.u(Tb)
        if 0<=q<.9:
            curtain(c,cam,tl,u,RUL,tl.V,430,.36*hit(t,tb,6.5),GOLD if j%2==0 else TEAL);ring(c,cam,tl.pl.lift(12),u,v+h/2,q,760,.75,GOLD,14,.8,asp=.6);sparks(c,cam,along(tl,u,v,v+h,190,520+j,26),q,190,520+j,1150,.80,1600,tl.pl.N,1.15,GOLDL if j%2==0 else '#CFFFF4',2.7,glint=.06);X,Y,_=cam.pt([tl.pl.at(u,v+h/2,30)]);flare(c,X[0],Y[0],300,.20*hit(t,tb,8),streak=1.9)
        if -.36<q<.10:          # the beat reaches up out of the music and pulls the cut into place
            va,ha=tl.v['a1'];k=ss5(ramp(q,-.36,-.02));A_=tl.pl.at(tl.u(Tb),va+ha/2,40);B_=tl.pl.at(tl.u(Tb+OFFS[51+j][0]*(1-k)),v+h*.6,24);s=np.linspace(0,1,22)[:,None]*k;ribbon(c,cam,A_+(B_-A_)*s+np.array([0,-190,110.])*np.sin(math.pi*s),13,TEAL,.9*(1-ramp(q,0,.10)),'#E8FFFA',tail=.8)
def fence(c,cam,tl,row,key,t0,t1,hm,col,a=1.,T=0.,mid=.5,step=5.,far=.35,near=2.2):
    """the level of one sound as a sheet of light over its track: bright along its top, clear towards the desk, brightest where the line reads it"""
    v,h=tl.v[row];u0,u1=max(tl.u(t0),-tl.hw),min(tl.u(t1),tl.hw)
    if u1-u0<step*3 or a<=.01 or hm<2:return
    n=int((u1-u0)/step)+2;u=np.linspace(u0,u1,n);Tq=np.clip(tl.Tc+u/tl.pps,0,(len(TK[key])-2)/HZ);w=max(int((u1-u0)/n/tl.pps*HZ),1);i=np.clip((Tq*HZ).astype(int),0,len(TK[key])-1);A=TK[key][i]
    for q in range(1,min(w,40)):A=np.maximum(A,TK[key][np.minimum(i+q,len(TK[key])-1)])
    A=np.convolve(np.pad(np.clip(A/REF[key],0,1.1),2,'edge'),[.08,.24,.36,.24,.08],'valid');e=np.clip(np.minimum(u-u0,u1-u)/22,0,1);H_=A**.85*hm*e+1;P0=tl.pl.O+u[:,None]*tl.pl.U+(v+h*mid)*tl.pl.V+8*tl.pl.N;g=far+(1-far)*np.exp(-np.abs(Tq-T)/near)
    V_=np.stack([P0,P0+H_[:,None]*.55*tl.pl.N,P0+H_[:,None]*tl.pl.N],1).reshape(-1,3);X,Y,D=cam.pt(V_)
    if (D<60).any():return
    C=argb(ink(col),(np.stack([g*0+.03,g*.20,g*.62],1)*a).reshape(-1));tris(c,np.stack([X,Y],1),C,[q*3+k for q in range(n-1) for k in(0,1,3,1,4,3,1,2,4,2,5,4)])
    ribbon(c,cam,P0+H_[:,None]*tl.pl.N,5.5,col,.9*a,mixc(col,'#ffffff',.75),edge=g*(.35+.65*e))
FC=dict(a1=TEAL,a2='#8FA0FF',a3='#A9E08A',a4='#FF8F6E',a5='#F07FA8')
def g_audio(c,cam,tl,t,T):
    up=ss5(ramp(t,b26+.10,b26+.75))*(1-ss5(ramp(t,bT-.30,bT+.15)))          # every track stands up as light
    if up>.01:
        cut=14.97 if t>=HOOKC else 19.6;fence(c,cam,tl,'a1','hook',0,cut,215*up,TEAL,.9*up,T,.24);fence(c,cam,tl,'a1','score',10.67,60,170*up*ss5(ramp(t,b26+.25,b26+.9)),'#58D8F0',.85*up,T,.74)
        for a in AUD:
            if a['row']=='a1' or t<born(a):continue
            k=1-math.exp(-7*(t-born(a)))*math.cos(18*(t-born(a)));fence(c,cam,tl,a['row'],a['bus'],a['t0'],a['t1'],{'a2':230,'a3':170,'a4':200,'a5':170}[a['row']]*up*max(k,0),FC[a['row']],.95*up,T)
    for a in AUD:
        q=t-born(a)
        if a['row']=='a1' or not -.02<=q<.8:continue
        v,h=tl.v[a['row']];w=(a['t1']-a['t0'])*tl.pps;u=tl.u(a['t0'])
        if u>tl.hw or u+w<-tl.hw:continue
        with on(c,cam,tl.pl.lift(10)):neon(c,u,v,max(w,30),h,CO[a['row']][0],.95*math.exp(-max(q,0)*4.5))
        if q>=0:sparks(c,cam,tl.pl.at(u+w/2,v+h/2,14),q,22,820+int(a['t0']*7)%300,600,.5,1000,tl.pl.N,1.1,mixc(CO[a['row']][0],'#ffffff',.35),2.6)
    q=t-HOOKC;v,h=tl.v['a1'];u=tl.u(14.97)
    if 0<=q<.8:curtain(c,cam,tl,u,v-10,v+h*.5,330,.95*hit(t,HOOKC,6));sparks(c,cam,along(tl,u,v,v+h*.5,190,851,18),q,190,851,1100,.7,1700,tl.pl.N,1.2,GOLDL,2.4,glint=.06);X,Y,_=cam.pt([tl.pl.at(u,v+h*.25,20)]);flare(c,X[0],Y[0],340,.42*hit(t,HOOKC,9),streak=1.4)
    q=t-FADE[1]-.02          # the two pieces melt into each other
    if 0<=q<.7:ring(c,cam,tl.pl.lift(12),tl.u(11.6),v+h/2,q,460,.65,TEAL,12,.8,asp=.6)
def spill(c,cam,t,x,q):          # a transition plays on the monitor, and its movement leaves the screen
    x0,x1,y0,y1=mrect(cam,t);k=x['kind'];s=x['i']*3+1
    if k=='whip':speedlines(c,q+.05,.42,n=90,seed=s,a=1.7,radial=False,y0=y0,y1=y1)
    elif k=='punch':speedlines(c,q+.05,.44,(x0+x1)/2,(y0+y1)/2,110,s,1.7,r0=(y1-y0)*.42)
    elif k in('flash','leak','xf'):flare(c,(x0+x1)/2,(y0+y1)/2,560,.75*math.exp(-abs(q)*7),streak=1.3)
def g_trans(c,cam,tl,t,T):
    side_,_=side_plane(t);v,h=tl.v['v1']
    for j,(Tx,L) in enumerate(NEAR):
        if L-CFD<t<L+.03:trail(c,cam,lambda q_:chippos(Tx,clamp((q_-L+CFD)/CFD),tl,side_)[0],min(t,L),.22,34,GOLD,.9,12)
        q=t-L
        if 0<=q<.7:ring(c,cam,tl.pl.lift(16),tl.u(Tx),v+h/2,q,360,.6,GOLD,10,.85,asp=.62);sparks(c,cam,tl.pl.at(tl.u(Tx),v+h/2,22),q,70,900+j,820,.6,1500,tl.pl.N,1.1,GOLDL,3.)
    for x in CUTS:
        q=t-(x['T']-T0)
        if x['kind'] in('whip','punch','flash','leak','xf') and -.05<=q<.45:spill(c,cam,t,x,q)
        elif x['kind']=='cut' and bT<x['T']-T0<bS+.05 and 0<=q<.8:          # a plain cut gets a small light of its own, on the beat
            u=tl.u(x['T']);w=next((s['t1']-s['t0'] for s in SHOTS if abs(s['t0']-x['T'])<.02),.6)*tl.pps
            with on(c,cam,tl.pl.lift(12)):neon(c,u,v,w,h,GOLD,.26*math.exp(-q*4.2))
            ring(c,cam,tl.pl.lift(16),u+w/2,v+h/2,q,430,.7,GOLD,10,.8,asp=.62);sparks(c,cam,along(tl,u,v,v+h,130,951,18),q,130,951,1150,.75,1700,tl.pl.N,1.2,GOLDL,3.);curtain(c,cam,tl,u,v-10,v+h+20,210,.34*hit(t,x['T']-T0,7))
def speed_at(T):
    i=next((i for i,s in enumerate(SHOTS) if s['t0']<=T<s['t1']),None)
    if i is None:return 1.
    s=SHOTS[i];v=s['sp']
    if i+1<len(SHOTS) and s['t1']-T<.2:v=lerp(v,(v+SHOTS[i+1]['sp'])/2,ss(1-(s['t1']-T)/.2))
    if i and T-s['t0']<.2:v=lerp(v,(v+SHOTS[i-1]['sp'])/2,ss(1-(T-s['t0'])/.2))
    return v
def g_speed(c,cam,tl,t,T):
    v,h=tl.v['v1'];al=env(t,bS+.05,b29+.05,.45,.4);n=130;s=np.linspace(-1.7,1.9,n);k=ss5(ramp(t,bS+.10,bS+.85));P_=[tl.pl.at(tl.u(T+x),v+h*.5,60+k*(speed_at(T+x)-.35)*300) for x in s];E=np.clip((s+1.7)/.5,0,1)*np.clip((1.9-s)/.5,0,1);ribbon(c,cam,P_,15,GOLD,.95*al,edge=E)
    X,Y,_=cam.pt([tl.pl.at(tl.u(T),v+h*.5,60+k*(speed_at(T)-.35)*300)]);flare(c,X[0],Y[0],190+120*kick(t),.75*al,streak=.6)
    for x in CUTS:
        q=t-(x['T']-T0)
        if x['kind'] in('whip','punch','flash','leak','xf') and -.05<=q<.45 and bS+.45<t<b29:spill(c,cam,t,x,q)
# ------------------------------------------------------------------ colour: every grain is one real pixel of the picture, on its way from the raw to the graded colour
_cg=np.stack(np.meshgrid(np.arange(6,180,4.4),np.arange(6,320,4.4)),-1).reshape(-1,2).astype(int)
@functools.lru_cache(4)
def pixels(n):
    A=reel('trans').raw(n,4);Z=reel('grade').raw(n,4);x=np.minimum(_cg[:,0],A.shape[1]-1);y=np.minimum(_cg[:,1],A.shape[0]-1);return A[y,x][:,::-1].astype(np.float32),Z[y,x][:,::-1].astype(np.float32)
SCW=(-510.,1020.,350.);SCC=np.array([[255,92,78],[92,240,140],[92,150,255]],np.float32)          # the scope on the desk: left edge, width, height; its three colours
_wt=np.linspace(b29,WZ+.02,481);_wq=np.array([wipe_q(float(x)) for x in _wt])
def scope(c,cam,tl,t):
    """the red, green and blue of the picture as an editor reads them: each column pours its pixels out of the lower edge of the picture as the light passes it (never over the people in it), and every pixel flies to its own value on the scope"""
    al=env(t,b29-.05,HT0+.18,.4,.45);n=int(clamp(int((T0+t)*30+.3),2238,2401));A,Z=pixels(n);x=_cg[:,0]/180.;y=_cg[:,1]/320.;tx=np.interp(x,_wq,_wt);m=len(x);r=rn(1300,m);v=tl.V*.93;u0,wd,hg=SCW;w3=wd/3;mp,_=monitor_plane(t)
    if al<=.01:return
    for i in range(4):          # the frame of the scope: value lines at 0, 25, 50, 100
        q=(0,.25,.5,1.)[i];X,Y,D=cam.pt([tl.pl.at(u0-8,v,6+hg*q),tl.pl.at(u0+wd-10,v,6+hg*q)]);c.drawLine(float(X[0]),float(Y[0]),float(X[1]),float(Y[1]),P('#F6EFE0',.26*al,w=1.6,blend=ADD))
    P0=mp.O+(MX+540*x)[:,None]*mp.U+(MY+960*(.93+.07*y))[:,None]*mp.V+6*mp.N;pix=np.clip(Z*1.25+36,0,255);fall=ss(ramp(t,HT0-.35,HT0+.12))
    for k in range(3):
        L=Z[:,k]/255.;P1=tl.pl.O+(u0+k*w3+x*w3*.94)[:,None]*tl.pl.U+v*tl.pl.V+(8+L*hg*(1-fall))[:,None]*tl.pl.N;M_=P0*.35+P1*.65+np.array([0,-30,330.])+(r[:,2:5]-.5)*160;d=.50+.22*r[:,k]
        def at(q):e=np.clip(q,0,1)[:,None];e=e*e*(3-2*e);return (1-e)**2*P0+2*e*(1-e)*M_+e*e*P1
        q=(t-tx-.07*r[:,5+k%3]-.16*(1-y))/d;ok=q>0
        if not ok.any():continue
        X1,Y1,D1=cam.pt(at(q));X0,Y0,_=cam.pt(at(q-.03));f=np.clip(q,0,1);land=np.exp(-np.clip(q-1,0,9)*4.)*(q>=1);C=pix*(1-f[:,None]**3)+SCC[k]*f[:,None]**3+land[:,None]*90;zf=cam.f/np.maximum(D1,60);mv=q<1
        a=np.where(mv,.62*np.clip(q*3.4,0,1),.40+.6*land)*al*ok;dots(c,X0,Y0,X1,Y1,(3.5+2.0*r[:,6])*zf*np.where(mv,1.2,1.),a,np.clip(C,0,255),0,a=1.5);s_=ok&(r[:,7]<.10);dots(c,X1[s_],Y1[s_],X1[s_],Y1[s_],9.*zf[s_],a[s_]*.8,np.clip(C[s_],0,255),1)
def g_colour(c,cam,tl,t,T):
    q=wipe_q(t);scope(c,cam,tl,t);r=grade_r(t);al=env(t,b29-.05,b30+.1,.45,.4)
    if r>0:
        for g in(-1,1):
            u=tl.u(T+g*r)
            if abs(u)<tl.hw:curtain(c,cam,tl,u,tl.v['v1'][0]-14,sum(tl.v['v1'])+14,230,.85*al,GOLD)
    if 0<q<1:mp=monitor_plane(t)[0];sparks(c,cam,mp.at(MX+540*q,MY+960*(.72+.28*hsh(int(t*30),5)),10),(t*30)%1/30+.05,14,int(t*30)*3,420,.5,-200,mp.N,1.,GOLDL,2.6)
TRAIN=['FORUM INTELEKTUAL DIRAJA','FROM A DREAM TO A BOOK.','MEET AND GREET','REACHING THE NEXT GENERATION.','15 INVITATIONS. ONE SHARED MISSION.','BREAKING THE SILENCE.','CHANGING THE CONVERSATION.','ONE MESSAGE.','COUNTLESS CONNECTIONS.','IT WAS ALWAYS ABOUT THE PEOPLE.','IT IS A MISSION.']
assert all(any(x['text']==s for x in TXT) for s in TRAIN)          # only titles that are in the finished film
@functools.lru_cache(1)
def _train():          # every letter with its place in the train
    o=[];x=0.;sz=62.
    for j,s in enumerate(TRAIN):
        for i,ch in enumerate(s):
            w=DISPM.width(s[:i+1],sz)-DISPM.width(s[:i],sz)
            if ch!=' ':o.append((ch,x+w/2,j))
            x+=w
        x+=95
    return o,x
def g_words(c,cam,tl,t,T):          # the other titles of the film leave the panel in one long line and run across the desk to their places
    t0=b30+.50;q=t-t0
    if q<=0:return
    sp,_=side_plane(t);V_=tl.V;K=np.array([sp.at(LW*.55,LH-40,-60),sp.at(LW*.50,LH+110,60),tl.pl.at(455,V_*.62,250),tl.pl.at(265,V_*1.02,330),tl.pl.at(-60,V_*1.06,330),tl.pl.at(-330,V_*.86,290),tl.pl.at(-520,V_*.52,250),tl.pl.at(-700,V_*.16,230),tl.pl.at(-1000,V_*-.1,220)])
    s=np.linspace(0,1,len(K));f=np.linspace(0,1,240);from scipy.interpolate import CubicSpline;Q=CubicSpline(s,K)(f);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];o,tot=_train();run=(tot+L[-1])*(.10*q+.90*ss(q/2.55)*1.)          # the head of the line
    al0=1-ss(ramp(t,b31-.05,b31+.35));e=np.clip(np.minimum(L/160,(L[-1]-L)/260),0,1);hd=np.clip((run-L)/120,0,1);ribbon(c,cam,Q+np.array([0,26,0.]),20,GOLD,.55*al0,edge=e*hd*np.clip((L-(run-tot))/200,0,1));R3=[]
    L0=float(L[62])
    for ch,x,j in o:
        l=run-x
        if not L0<l<L[-1]-20:continue
        P_=np.array([np.interp(l,L,Q[:,i]) for i in range(3)]);l2=min(l+14,L[-1]);tn=np.array([np.interp(l2,L,Q[:,i]) for i in range(3)])-P_;R3.append((float((P_-cam.C)@cam.F),ch,P_,-tn/max(np.linalg.norm(tn),1e-6),min((l-L0)/160,(L[-1]-l)/260,1.),j))
    for dd,ch,P_,U,a,j in sorted(R3,key=lambda x:-x[0]):
        if dd<150:continue
        a*=ss((float(U@cam.R)-.12)/.30)          # a letter shows once it has come round and faces the reader
        if a<.01:continue
        dn=cam.D-U*(cam.D@U);dn/=max(np.linalg.norm(dn),1e-6);pl=Plane(P_,U,dn);col='#FFFFFF' if j%2 else '#FFE3A0'
        with on(c,cam,pl):text(c,ch,2.5,3.5,62,'#6d5020',.8*a*al0,DISPM,al=.5);text(c,ch,0,0,62,col,a*al0,DISPM,al=.5)
def g_titles(c,cam,tl,t,T):
    if HT0<t<TLAND:
        C=heropose(cam,tl,t)[0]
        if t<b30-.05:trail(c,cam,lambda q:heropose(cam,tl,max(q,HT0+.001))[0],t,.20,150,GOLD,.55*ramp(t,HT0+.05,HT0+.2)*(1-ramp(t,b30-.22,b30-.06)),14)
    q=t-b30;S_=cam.C+cam.F*1450+cam.D*HY
    if 0<=q<1.2:
        X,Y,_=cam.pt([S_]);flare(c,X[0],Y[0]+170,520,.24*hit(t,b30,6),streak=2.);pf=Plane(S_,cam.R,cam.D);ring(c,cam,pf,0,0,q,1050,.8,GOLD,18,.85,asp=.62)
        for g in(-1,1):sparks(c,cam,S_+cam.R*g*330,q,150,930+g,1500,1.0,900,-cam.F,1.1,GOLDL,3.4)
    q=t-TLAND;v,h=tl.v['t1']
    if 0<=q<.9:u=tl.u(T0+b30+1.2);u=tl.u(next(x for x in TXT if x['text'].startswith(HERO))['t0']+1.0);ring(c,cam,tl.pl.lift(14),u,v+h/2,q,900,.8,GOLD,18,.95,asp=.5);sparks(c,cam,tl.pl.at(u,v+h/2,22),q,190,960,1250,.85,1500,tl.pl.N,1.2,GOLDL,3.3);X,Y,_=cam.pt([tl.pl.at(u,v+h/2,24)]);flare(c,X[0],Y[0],560,.8*hit(t,TLAND,7),streak=1.3)
    for j,x in enumerate(TXT):          # the other titles fall into place like rain
        L=tborn(x);q=t-L;u=tl.u((x['t0']+x['t1'])/2)
        if x['text'].startswith(HERO) or not -.22<q<.6 or abs(u)>tl.hw+120:continue
        v,h=tl.v[x['row']];
        if q<.04:s=np.linspace(0,1,8)[:,None];z=900*(1-ramp(q,-.22,0))**1.2;Q=tl.pl.at(u,v+h/2,16)+tl.pl.N*(z+260*(1-s));ribbon(c,cam,Q,14,GOLD,.8,tail=1.2)
        if q>=0:ring(c,cam,tl.pl.lift(12),u,v+h/2,q,240,.5,GOLD,8,.7,asp=.4);sparks(c,cam,tl.pl.at(u,v+h/2,18),q,20,980+j,640,.5,1100,tl.pl.N,1.1,GOLDL,2.8)
def g_float(c,cam,tl,t,T):
    e=clamp(tl.ex);p=skia.Path();rows=[r for r in ROW if tl.v[r][1]>3]
    if e<.05:return
    for i,x in enumerate(CUTS):          # one thread of light through every cut, from the titles down to the sound
        u=tl.u(x['T'])
        if abs(u)>tl.hw-8 or x['T']>106.8:continue
        Q=[tl.pl.at(u,tl.v[r][0]+tl.v[r][1]/2,tl.z[r]+8) for r in rows[4:]];X,Y,D=cam.pt(Q);p.moveTo(float(X[0]),float(Y[0]));[p.lineTo(float(a),float(b_)) for a,b_ in zip(X[1:],Y[1:])]
        k=(t*1.1+hsh(i,9))%1.;m=k*(len(Q)-1);a=int(m);f=m-a;b_=min(a+1,len(Q)-1);x_,y_=lerp(X[a],X[b_],f),lerp(Y[a],Y[b_],f);lit(c,glow(GOLDL,2.4),x_-13,y_-13,26,26,.85*e*math.sin(math.pi*k))
    c.drawPath(p,P(GOLD,.20*e,w=1.6,blend=ADD));c.drawPath(p,P(GOLD,.06*e,w=6,blend=ADD))
def g_sweep(c,cam,tl,t,T):
    q=t-b32;P0=tl.pl.at(0,tl.V/2,4)
    if 0<=q<1.5:
        for d,r,col,a in((0,1900,GOLD,1.),(.10,1700,TEAL,.55),(.22,1500,GOLD,.45)):ring(c,cam,tl.pl.lift(5),0,tl.V/2,q-d,r,1.1,col,30,a,asp=.62)
        X,Y,_=cam.pt([P0]);flare(c,X[0],Y[0],900,.95*hit(t,b32,4.5),streak=1.4);speedlines(c,q+.03,.55,float(X[0]),float(Y[0]),110,77,1.,r0=360)
        for g in range(6):sparks(c,cam,tl.pl.at(-tl.hw+(g+.5)*tl.hw/3,tl.V*(.2+.6*(g%2)),20),q,95,1000+g,1750,1.2,1500,tl.pl.N,.8,GOLDL,4.2)
    if t<b35+.05:
        v,h=tl.v['v1'];u=tl.u(T);curtain(c,cam,tl,u,-6,tl.V,250,.85*(1-ramp(t,b35-.1,b35+.05)));X,Y,_=cam.pt([tl.pl.at(u,RUL,30)]);flare(c,X[0],Y[0],230+180*kick(t),.55+.35*kick(t),streak=.8)
    for j in range(20):          # the line throws sparks as it crosses the year
        tj=(math.floor(t*32)-j)/32
        if b32+.05<tj<b35:sparks(c,cam,tl.pl.at(tl.u(Tp(tj)),30+(tl.V-60)*hsh(int(tj*32),4),20),t-tj,7,1100+int(tj*32)*5,760,.62,700,tl.pl.N,1.,GOLDL if j%4 else TEAL,3.4)
    for i,(n,Tf) in enumerate(FLAGS):
        q=t-flagt(Tf)
        if 0<=q<.8:P_=tl.pl.at(tl.u(Tf)+60,-40,20);sparks(c,cam,P_,q,70,1200+i,820,.75,700,tl.pl.N,1.1,GOLDL,3.4);X,Y,_=cam.pt([P_]);flare(c,X[0],Y[0],330,.70*hit(t,flagt(Tf),6),streak=1.)
def soundring(c,cam,t,front):
    """the soundtrack as a ring round the screen, back half behind it, front half before it"""
    a=env(t,b35+.35,b36+1.7,.6,.9)
    if a<=.01:return
    n=220;th=np.linspace(0,2*math.pi,n,endpoint=False);K=rcentre(t);i=np.clip(((T0+t-np.abs((th/math.pi)-1)*1.9)*HZ).astype(int),0,BND.shape[1]-1)
    for b,r0_,col,w in((1,640,TEAL,10),(5,700,GOLD,8),(8,760,VIO,8)):
        A=np.maximum.reduce([BND[min(b+j,9)][i] for j in(0,1)]);A=np.convolve(np.r_[A[-3:],A,A[:3]],np.hanning(7)/np.hanning(7).sum(),'valid');r=r0_*(.55+.45*a)+20;P_=K+np.stack([r*.86*np.cos(th+t*.5),r*1.06*np.sin(th+t*.5)*math.sin(RT)-A*120,r*np.sin(th+t*.5)*math.cos(RT)],1);z=P_[:,2]-K[2];m=(z>0)==front;s=np.nonzero(np.diff(np.r_[m[-1],m].astype(int))==1)[0]
        for j in s:ix=(j+np.arange(n))%n;e=int(np.argmin(m[ix])) if not m[ix].all() else n;ix=ix[:max(e,3)];E=np.minimum(np.arange(len(ix)),np.arange(len(ix))[::-1])/8.;ribbon(c,cam,P_[ix],w*(1. if front else .9),col,(.62 if front else .60)*a,mixc(col,'#ffffff',.65),edge=np.clip(E,0,1)*(.45+.55*np.clip(A[ix],0,1)))
def g_ring(c,cam,tl,t,T):
    soundring(c,cam,t,True);x0,x1,y0,y1=mrect(cam,t);mp,_=monitor_plane(t)
    for k in range(NR):
        g=gone(RITEM[k][1] if RITEM[k][0]=='v1' else 100+RITEM[k][1]);ta=RABS[k]
        if not g<t<ta+.3:continue
        r=ritem(k,t,tl);P_=[r[0]] if r is not None else []
        q=t-g
        if 0<=q<.45:sparks(c,cam,P_[0] if P_ else K,q,9,1300+k,520,.45,700,tl.pl.N,1.,GOLDL,3.)
    for k in range(NR):          # every clip that enters the screen lights its frame
        q=t-RABS[k]-.22
        if 0<=q<.7:g=hsh(k,8);e=int(hsh(k,9)*4);x,y=((MW*g,0),(MW,MH*g),(MW*g,MH),(0,MH*g))[e];d=mp.at(x,y,0)-mp.at(MW/2,MH/2,0);sparks(c,cam,mp.at(x,y,6),q,20,1400+k,900,.65,300,d/np.linalg.norm(d),.8,GOLDL,3.4)
    q=t-FO-1.05
    if 0<=q<.8:ring(c,cam,tl.pl.lift(6),0,10,q,900,.75,GOLD,16,.8,asp=.4)
    q=t-b36-.02
    if 0<=q<1.6:X,Y,_=cam.pt([mp.at(MW/2,MH/2,0)]);f=1-ss(ramp(t,b36+1.3,b37-.5));ring(c,cam,mp.lift(-20),MW/2,MH/2,q,1500,1.2,GOLD,24,.75*f);speedlines(c,q+.03,.95,float(X[0]),float(Y[0]),80,99,.8*f,r0=420)
# ------------------------------------------------------------------ the closing title: the light of the whole year gathers into one number
Z2=300.
L2=CL+4*BT          # the second closing title starts where the music resolves; one bar later comes its last chord
L3=L2+4*BT
@functools.lru_cache(1)
def grains():          # places inside the figures 2026
    m=Sheet(1080,420);m.c.clear(0);text(m.c,'2026',540,330,Z2,'#ffffff',1,DISP,-.012,al=.5);a=m.a[...,3]>140;y,x=np.nonzero(a);r=np.random.default_rng(7);e=np.nonzero(cv2.morphologyEx(a.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)));i=r.choice(len(x),2300,False);j=r.choice(len(e[0]),1500,False)
    return np.concatenate([np.stack([x[i],y[i]],1),np.stack([e[1][j],e[0][j]],1)]).astype(np.float32)-np.array([540,330],np.float32)
def gather(q):          # a burst, a swirl, and home
    G=grains();n=len(G);r=rn(77,n);d=.62*r[:,0]*.5;k=np.clip((q-.05-.7*d)/.66,0,1);e=(k*k*k*(k*(6*k-15)+10))[:,None];g=r[:,1]*2*math.pi+2.2*(1-e[:,0]);R_=(260+980*r[:,2]**.7)*(1-np.exp(-5.2*np.clip(q+.02,0,9)))[...,None] if False else (260+980*r[:,2]**.7)*(1-math.exp(-5.2*max(q+.02,0)))
    S_=np.stack([np.cos(g)*R_*.75,np.sin(g)*R_*1.15-60],1);return S_*(1-e)+G*e,e[:,0],r
def ending(t,under):
    """after the recap its last picture goes dark on the hit; its light bursts, gathers into 2026, and the two closing lines follow"""
    q=t-CL;out=1-ss(ramp(t,END-.72,END-.08));y0=842;f=_h;f[:]=np.array([7,5,5],np.float32);k=ss((q-.1)/1.1)*out
    lay(f,light('burst').at(q+.08) if q<4.8 else np.zeros((9,16,3),np.uint8),.92*(1-ss(ramp(q,1.8,4.0)))*out,(1.06,.88,.62),cy=.42,sc=1.05);lay(f,light('silk').loop(q+1.4),(.70+.45*kick(t))*k,cy=.60,sc=1.1);lay(f,light('vortex').loop(q*.7+1),.34*ss(ramp(q,.8,2.4))*out,cy=.43,sc=1.5)
    yy=np.arange(H//2)[:,None]*2.;xx=np.arange(W//2)[None]*2.;f*=(1-.70*ss(ramp(q,.35,.85))*np.exp(-np.abs((yy-(y0+185))/150.)**2.6-np.abs((xx-W/2)/520.)**4)).astype(np.float32)[...,None]          # calm behind the words
    F_=cv2.resize(f,(W,H),interpolation=cv2.INTER_LINEAR);BK.a[...,:3]=cv2.convertScaleAbs(F_);BK.a[...,3]=255;c=BK.c
    if under is not None and q<.5:z=1+.10*q;c.drawImageRect(under,R(W/2-W*z/2,H/2-H*z/2,W*z,H*z),SAMP,skia.Paint(Alphaf=1-ss(q/.40)))
    cam=Cam(0,-(H/2-y0)*0,0,2000,math.radians(lerp(-15,9,ss(ramp(q,.2,6.6)))),math.radians(lerp(5,-4,ss(ramp(q,.2,6.6)))),0,2000,W/2,y0-100);cam.dist=2000.;cam1=cam;pl=Plane((0,100,0),(1,0,0),(0,1,0))
    lit(c,glow('#05060A',1.2),0,0,1,1,0);air(c,cam,cam1,t,.9*k,False,2600);air(c,cam,cam1,t,.8*k,True,2600)
    flare(c,W/2,y0-100,980,1.0*hit(t,CL,4.0)*out,streak=1.5);pf=Plane((0,0,-40),(1,0,0),(0,1,0));ring(c,cam,pf,0,0,q,1500,1.25,GOLD,26,1.);ring(c,cam,pf,0,0,q-.10,1350,1.1,TEAL,12,.5);sparks(c,cam,(0,0,30),q,420,1501,2600,1.6,260,None,1.,GOLDL,5.,2.4,1.,.18);speedlines(c,q+.03,.6,W/2,y0-100,90,31,.9,r0=300)
    sd=ss(ramp(q,.64,1.0));A,e,r=gather(q);B_,_,_=gather(q+SHUT);X0,Y0,_=cam.pt(np.c_[A[:,0],A[:,1]+100,(1-e)*(r[:,3]-.5)*900]);X1,Y1,_=cam.pt(np.c_[B_[:,0],B_[:,1]+100,(1-e)*(r[:,3]-.5)*900]);C=np.where(r[:,5:6]<.80,ink('#FFDF9A'),np.where(r[:,5:6]<.90,ink(TEAL),ink('#FFFFFF')));a=(1-.94*sd)*(.45+.55*r[:,4])*np.clip(q*9,0,1)*out;dots(c,X0,Y0,X1,Y1,3.0+3.6*r[:,6]*(1-.5*e),a,C,1,a=2.0);dots(c,X0,Y0,X1,Y1,2.2,a*e,C,0,a=1.4)
    if sd>0:
        s_=1+.05*(1-ss5(ramp(q,.64,1.4)));al=sd*out;solid(c,cam,pl,'2026',0,0,Z2*s_,DISP,depth=78,n=26,a=al,track=-.012,front=lambda a:goldp(0,-206,0,8,a),rim=.8)
        x=(q-.95)/1.3;x2=(q-3.9)/1.5
        with on(c,cam,pl.lift(1)):
            text(c,'2026',0,0,Z2*s_,'#FFF6DF',.75*math.exp(-max(q-.72,0)*5)*al,DISP,-.012,al=.5)
            for v in(x,x2):sheen(c,'2026',0,0,Z2,DISP,v,.95*out,track=-.012)
        for h in(L2,L3):q2=t-h;ring(c,cam,pf,0,0,q2,1250,.8,GOLD if h==L2 else TEAL,12,.5*out)
        for j in range(9):          # small lights run along the edges of the figures
            v=(q*.55+hsh(j,6))%1.;G=grains()[2300+int(hsh(j+int(q*.55+hsh(j,6)),3)*1499)];X,Y,_=cam.pt([(G[0],G[1]+100,4)]);z=34*math.sin(math.pi*v);dots(c,X,Y,X,Y,np.array([z]),np.array([.95*al*math.sin(math.pi*v)]),ink('#FFF6DF'),3)
    g=eo(ramp(q,.55,1.1));c.drawRect(R(W/2-400*g,y0+64,800*g,3),grad(W/2-400,0,W/2+400,0,[(GOLD,0),(GOLD,out),(GOLD,0)]))
    swap=L2-.15-CL          # the first title rolls away and the next line rolls in on the beat
    for i,(s_,d) in enumerate((('A YEAR OF STORIES,',.74),('IMPACT & INSPIRATION',.86))):
        k_=eo(ramp(q,d-.06,d+.40));o=ei(ramp(q,swap+i*.02,swap+.15+i*.02),2);line(c,s_,y0+158+i*78,56,k_,o,out,INK)
    for i,(s_,beat) in enumerate((('365 DAYS.',0),('COUNTLESS STORIES.',1),('ONE PURPOSE.',2))):
        tb=L2+beat*BT;k_=eo(ramp(t,tb-.05,tb+.40));line(c,s_,y0+158+i*82,58,k_,0,out,GOLDL if i==2 else INK,gold=i==2)
        if 0<=t-tb<.8:Q=Plane((0,(158+i*82-20)+100-0,0),(1,0,0),(0,1,0));[sparks(c,cam,(gx*(230 if i!=1 else 380),(158+i*82-20)+100-0,20),t-tb,34 if i<2 else 70,1600+i*2+gx,820,.75,500,(gx,-.2,.4),.8,GOLDL,2.8,2.4,.8*out) for gx in(-1,1)]
    return BK.a[...,:3]
def line(c,s,y,size,k,o,out,col,gold=False):
    a=k*(1-o)*out
    if a<=.004:return
    c.save();c.clipRect(R(0,y-size*.95,W,size*1.3));dy=size*1.1*(1-k)-size*.7*o;text(c,s,W/2,y+dy+3,size,'#000000',.55*a,DISPM if not gold else DISP,.012,al=.5);text(c,s,W/2,y+dy,size,col,a,DISPM if not gold else DISP,.012,al=.5,paint=goldp(0,y+dy-size*.75,0,y+dy+4,a) if gold else None);c.restore()
