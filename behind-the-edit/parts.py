"""The working parts that move: standing waveform, beat markers, blade, trim handles, and the side panel with its six tools."""
from stage import *
import stage as ST
ST.TABS[:]=['film','note','trans','speed','wheel','text'];ST.TABN[:]=['Media','Audio','Transitions','Speed','Colour','Text']
def tabs(c,w,act,a=1.):
    x=26
    for i,k in enumerate(ST.TABS):
        q=clamp(1-abs(act-i));icon(c,k,x+14,34,27,mixc(INK3,GOLD,q),a);x+=41
        if q>.01:text(c,ST.TABN[i],x,43,25,GOLD,ss(q*2-1)*a,UIB);x+=(UIB.width(ST.TABN[i],25)+12)*ss(q)
        x+=13
    c.drawRect(R(18,62,w-36,1.4),P('#ffffff',.08*a))
# ------------------------------------------------------------------ the soundtrack standing up, bar by bar
def level(arr,T0,T1):a,z=int(max(T0,0)*HZ),int(max(T1,0)*HZ)+1;return float(arr[a:z].max()) if a<len(arr) else 0.
_bands=os.path.join(AS,'bands.npy');BND=np.load(_bands) if os.path.exists(_bands) else np.zeros((10,13632),np.float32)
def _ch(h):return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
CTY=np.array([_ch(q_) for q_ in('#d8902c','#e0a63f','#cdb355','#86bf80','#35b79c','#33c4b4','#4fc3dc','#6fa8f2','#9488f6','#c08df8')])          # bass gold, middle teal, treble violet
_IX=None
def city(c,cam,tl,T,hmax=300,step=9.,row='a1',u0=None,u1=None,flat=0.,alpha=1.):
    """the soundtrack standing up: ten rows from bass (back) to treble (front), one bar per moment; bars rise as the playhead T passes them"""
    global _IX
    v,h=tl.v[row];pl=tl.pl;dt=step/tl.pps;u0=-tl.hw if u0 is None else u0;u1=tl.hw if u1 is None else u1
    J=np.arange(max(int(math.floor(tl.T(u0)/dt)),0),min(int(math.ceil(tl.T(u1)/dt)),int(113.5/dt)))
    if len(J)<2:return
    ux=float(np.dot(cam.C-pl.O,pl.U));side=ux>0;t=J*dt;u=tl.u(t);o=np.argsort(-np.abs(u-ux));t,u=t[o],u[o];nb=len(BND);m=len(t)
    i0=np.clip((t*HZ).astype(int),0,BND.shape[1]-1);w=max(int(dt*HZ),1);age=T-t;up=np.where(age<=0,0,np.where(age>1.4,1,1-np.exp(-9*np.maximum(age,0))*np.cos(2*math.pi*3.2*np.maximum(age,0))));hot=np.where(age>0,np.exp(-np.maximum(age,0)*5.),0)
    dep=(h-16)/nb;bw=step*.74;L=np.clip(1.08-np.abs(u)/1500,.35,1)
    if _IX is None:_IX=[i*4+k for i in range(4000) for k in(0,1,2,0,2,3)]
    for b in range(nb):
        A=BND[b][i0]
        for q in range(1,w):A=np.maximum(A,BND[b][np.minimum(i0+q,BND.shape[1]-1)])
        k=1.0-.045*b;H=np.maximum(A**1.35*abs(hmax)*k*(1-flat)*up,2.4)*(1 if hmax>=0 else -1);v0=v+8+b*dep;v1=v0+dep*.70
        g=np.clip(H/hmax,0,1)[:,None]*(1 if hmax>=0 else .4);col=CTY[b]*(.62+.55*g)*L[:,None];gold=_ch('#FFE3A0');hh=(hot*.72)[:,None];col=col*(1-hh)+gold*hh;idle=(age<=0);col[idle]=CTY[b]*.30*L[idle][:,None]
        a_,b_=u,u+bw;x=b_ if side else a_;O=np.zeros(m);P3=np.stack([np.stack(s,1) for s in((x,O+v0,O),(x,O+v1,O),(x,O+v1,H),(x,O+v0,H),(a_,O+v1,O),(b_,O+v1,O),(b_,O+v1,H),(a_,O+v1,H),(a_,O+v0,H),(b_,O+v0,H),(b_,O+v1,H),(a_,O+v1,H))],1)
        sh=np.array([.20,.20,.66,.66,.26,.26,.98,.98,1.22,1.22,1.22,1.22]);C=np.clip(col[:,None,:]*sh[None,:,None],0,255).astype(int)
        X,Y,Z=cam.pt(pl.O+P3[...,0].reshape(-1,1)*pl.U+P3[...,1].reshape(-1,1)*pl.V+P3[...,2].reshape(-1,1)*pl.N);ok=(Z.reshape(-1,4)>40).all(1)&(X.reshape(-1,4).max(1)>-60)&(X.reshape(-1,4).min(1)<W+60)&(Y.reshape(-1,4).min(1)<H_+60)&(Y.reshape(-1,4).max(1)>-60)
        I=np.nonzero(ok)[0];n=len(I)
        if not n:continue
        XY=np.stack([X,Y],1).reshape(-1,4,2)[I].reshape(-1,2).tolist();Cq=C.reshape(-1,4,3)[I].reshape(-1,3).tolist();pts=[skia.Point(*p) for p in XY];cs=[0xFF000000|r_<<16|g_<<8|b__ for r_,g_,b__ in Cq]
        c.drawVertices(skia.Vertices.MakeCopy(skia.Vertices.kTriangles_VertexMode,pts,pts,cs,_IX[:n*6]),skia.Paint(AntiAlias=True,Alphaf=alpha),skia.BlendMode.kDst)
H_=H
# ------------------------------------------------------------------ markers, blade, handles
def beatmark(c,cam,tl,T,q,big=False,V=None,col=GOLDL):
    """q: seconds since the beat; the pin drops on the scale and its line runs down through the tracks"""
    if q<-.18:return
    u=tl.u(T);drop=eo((q+.18)/.18,2);fl=math.exp(-max(q,0)*5.5);V=V or tl.V-6;w=11 if big else 8
    with on(c,cam,tl.pl.lift(2.5)):
        if q>=0:
            L=V*eo(q/.16);c.drawRect(R(u-1.1,RUL,2.2,L-RUL if L>RUL else 0),P(col,.18+.62*fl));lit(c,beam(GOLD,2.2),u-34,RUL,68,max(L-RUL,1),.75*fl)
    with on(c,cam,tl.pl.lift(3+130*(1-drop))):
        y=RUL-4;t=skia.Path();t.moveTo(u,y-w*1.5);t.lineTo(u+w,y-w*.4);t.lineTo(u+w,y-w*.4+3);t.lineTo(u,y+w*1.1);t.lineTo(u-w,y-w*.4+3);t.lineTo(u-w,y-w*.4);t.close();c.drawPath(t,goldp(0,y-w*1.5,0,y+w,clamp(drop*1.4)))
        if fl>.05 and q>=0:lit(c,glow(GOLD),u-60,y-60,120,120,fl*.8)
def flag(c,cam,tl,T,name,a=1.,size=25,lev=0):
    """chapter marker on the scale; neighbours stand on two heights so every name can be read"""
    if a<=0:return
    with on(c,cam,tl.pl.lift(4)):
        u=tl.u(T);w=UIB.width(name,size)+24;h=size*1.42;y=-12-h-lev*(h+7)-10*(1-a);c.drawRect(R(u-1,y,2.2,RUL-y),P(GOLD,.9*a));c.drawRRect(rr(u-1,y,w,h,7),P('#2b2415',.97*a));c.drawRRect(rr(u-1,y,w,h,7),P(GOLD,.75*a,w=1.5));text(c,name,u+11,y+h*.5+size*.35,size,GOLDL,a,UIB)
def blade(c,cam,pl,u,v,h,q):
    """the cut itself: a bright line through the clip that opens and is gone in a third of a second"""
    if not 0<=q<.42:return
    a=(1-q/.42)**2.2;ext=46*eo(q/.2)
    with on(c,cam,pl):
        softbeam(c,u-40*(.4+a),v-ext-20,80*(.4+a),h+2*ext+40,'#FFD890',2.6,a*.32,60,60);c.drawRect(R(u-2.6*a-.4,v-ext-14,5.2*a+.8,h+2*ext+28),P('#FFFFFF',a))
def handles(c,w,h,a=1.,l=1.,r_=1.,col=GOLD):
    """trim handles at both ends of a clip"""
    for k,x in((l,-1.),(r_,w-19.)):
        if k<=0:continue
        c.drawRRect(rr(x,-3,20,h+6,6),P(col,a*k))
        for q in(-3.4,3.4):c.drawRect(R(x+10+q-1.2,h/2-22,2.4,44),P('#3a2c0c',.8*a*k))
    c.drawRect(R(8,-3,w-16,4),P(col,a*max(l,r_)));c.drawRect(R(8,h-1,w-16,4),P(col,a*max(l,r_)))
def pill(c,x,y,t,size=26,a=1.,col=GOLDL,bg='#0d0f12',al=.5,face=None):
    w=(face or UIB).width(t,size,0,True)+26;c.drawRRect(rr(x-w*al,y-size*1.05,w,size*1.55,size*.5),P(bg,.86*a));p=P(GOLD,.45*a,w=1.4);c.drawRRect(rr(x-w*al,y-size*1.05,w,size*1.55,size*.5),p);text(c,t,x-w*al+13,y+size*.11,size,col,a,face or UIB,tn=True);return w
# ------------------------------------------------------------------ side panel: one panel, six tools
def head(c,t,y,a=1.):text(c,t,30,y,23,INK3,a,UIB)
def tool_audio(c,T,t,a=1.):
    """five sound tracks with their true level at this moment"""
    head(c,'Tracks',104,a)
    L=[('a1','Music',lambda T:level(TK['score'],T-.02,T+.02)+level(TK['hook'],T-.02,T+.02),.85),('a2','Voice',lambda T:level(TK['voice'],T-.02,T+.02),.62),('a3','Natural sound',lambda T:level(TK['amb'],T-.02,T+.02),.55),('a4','Impacts',lambda T:level(TK['fx'],T-.02,T+.02),.55),('a5','Whooshes',lambda T:0,.55)]
    y=124
    for i,(r,n,f,ref) in enumerate(L[:4]):
        k=eo((t-i*.06)/.35);x=30+60*(1-k);aa=a*k
        c.drawRRect(rr(x-8,y,LW-44,128,12),P('#ffffff',.045*aa));icon(c,RICO[r],x+24,y+36,30,CO[r][0],aa);text(c,n,x+54,y+45,28,INK,aa,UIB)
        v=clamp(f(T)/ref)**.8;n_=40
        for j in range(n_):
            on_=j/n_<v;c.drawRRect(rr(x+8+j*11,y+72,7.5,34,2.5),P(CO[r][0] if j<n_*.72 else GOLD,(.95 if on_ else .13)*aa))
        y+=142
    return y
def tool_curve(c,x,y,w,q,a=1.):
    """tone curve of the film's own colour grade; q: how far it has been pulled"""
    c.drawRRect(rr(x,y,w,w*.92,10),P('#0b0d10',.9*a));h=w*.92
    for i in(1,2,3):c.drawRect(R(x+w*i/4,y,1,h),P('#ffffff',.06*a));c.drawRect(R(x,y+h*i/4,w,1),P('#ffffff',.06*a))
    c.drawPath(poly([(x,y+h),(x+w,y)]),P('#ffffff',.16*a,w=1.6));C=np.array(PJ['curve']);n=len(C);I=np.linspace(0,1,n)
    for k,col in((2,'#6f9dff'),(1,'#7fe0a0'),(0,'#ff8a76')):c.drawPath(poly([(x+w*i,y+h*(1-lerp(i,v,q))) for i,v in zip(I,C[:,k])]),P(col,.62*a,w=2.4,cap=True))
    L=C@[.2126,.7152,.0722];pts=[(x+w*i,y+h*(1-lerp(i,v,q))) for i,v in zip(I,L)];c.drawPath(poly(pts),P(INK,a,w=4,cap=True))
    for i in(int(n*.18),int(n*.5),int(n*.82)):c.drawCircle(*pts[i],8,P(GOLD,a));c.drawCircle(*pts[i],8,P('#1a1408',a,w=2))
def poly(L):
    p=skia.Path();p.moveTo(*L[0])
    for q in L[1:]:p.lineTo(*q)
    return p
@functools.lru_cache(2)
def huewheel(n=256):
    y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j];r=np.sqrt(x*x+y*y);h=((np.degrees(np.arctan2(-y,x))+360)%360)/2;hsv=np.stack([h,np.clip(r,0,1)*150,np.full_like(h,150)],-1).astype(np.uint8);b=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR).astype(np.float32)
    al=np.clip((1-r)*n/2,0,1);o=np.dstack([b*al[...,None],al*255]).round().astype(np.uint8);return skia.Image.fromarray(o,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType).withDefaultMipmaps()
def tint(p):          # direction and strength of the grade's colour shift at one brightness
    C=np.array(PJ['curve']);v=C[int(p*(len(C)-1))];d=v-v.mean();x=d[0]-.5*(d[1]+d[2]);y=.866*(d[1]-d[2]);return x*5.2,-y*5.2
def tool_colour(c,q,a=1.,t=9.):
    head(c,'Tone curve',104,a);tool_curve(c,30,122,LW-60,q,a);y=122+(LW-60)*.92+48;head(c,'Balance',y,a);r=70
    for i,(n,p) in enumerate((('Shadows',.16),('Midtones',.5),('Highlights',.86))):
        k=back(clamp((t-.15-i*.08)/.4));cx=30+r+i*(2*r+20);cy=y+26+r;c.save();c.translate(cx,cy);c.scale(k,k);c.drawImageRect(huewheel(),R(-r,-r,2*r,2*r),SAMP,skia.Paint(Alphaf=.86*a));c.drawCircle(0,0,r-9,P('#15181c',.80*a));c.drawCircle(0,0,r,P('#ffffff',.14*a,w=1.4));dx,dy=tint(p);m=math.hypot(dx,dy);g=min(1,.86/max(m,1e-6));dx,dy=dx*g*q*r,dy*g*q*r
        c.drawLine(0,0,dx,dy,P(GOLD,.7*a,w=2));c.drawCircle(dx,dy,9,P(INK,a));c.drawCircle(dx,dy,9,P('#1a1408',a,w=2));c.restore();text(c,n,cx,cy+r+34,22,INK2,a,UI,al=.5)
    y+=26+2*r+78;head(c,'Contrast',y,a);_slider(c,30,y+22,LW-60,.5+.22*q,a);y+=78;head(c,'Warmth',y,a);_slider(c,30,y+22,LW-60,.5+.16*q,a);return y
def _slider(c,x,y,w,v,a):c.drawRRect(rr(x,y,w,7,3.5),P('#ffffff',.14*a));m=x+w/2;p=x+w*v;c.drawRRect(rr(min(m,p),y,abs(p-m),7,3.5),P(GOLD,.95*a));c.drawCircle(p,y+3.5,13,P(INK,a))
TKIND=['Dissolve','Whip pan','Flash','Punch zoom','Page turn','Light leak']
def tile_trans(c,k,x,y,w,h,A,Z,q,a=1.,sel=0.):
    """one transition, playing on two of the film's own clips; q 0..1"""
    r=rr(x,y,w,h,10);c.save();c.clipRRect(r,True);p=skia.Paint(Alphaf=a);full=R(x,y,w,h);iw,ih=A.width(),A.height();sh=iw*h/w;so=(ih-sh)*.16;S=R(0,so,iw,sh);e=ss5(q)
    def dr(im,dst,al=1.,flt=None):
        pp=skia.Paint(Alphaf=a*al)
        if flt:pp.setImageFilter(flt)
        c.drawImageRect(im,S,dst,SAMP,pp)
    if k=='Dissolve':dr(A,full);dr(Z,full,e)
    elif k=='Whip pan':
        s=math.sin(math.pi*clamp(q))*16;f=skia.ImageFilters.Blur(s,0.01) if s>.6 else None;dr(A,R(x-w*e,y,w,h),1,f);dr(Z,R(x+w-w*e,y,w,h),1,f)
    elif k=='Flash':dr(A if q<.5 else Z,full);c.drawRect(full,P('#fff4da',a*max(0,1-abs(q-.5)*3.4)))
    elif k=='Punch zoom':z=1+.32*math.sin(math.pi*clamp(q))*(1 if q<.5 else 1);dr(A if q<.5 else Z,R(x+w/2-w*z/2,y+h/2-h*z/2,w*z,h*z))
    elif k=='Page turn':dr(Z,full);c.save();c.clipRect(R(x,y,w*(1-e),h));dr(A,full);c.restore();u=x+w*(1-e);c.drawRect(R(u-26*(1-e),y,30*(1-abs(2*e-1))+2,h),grad(u-26,y,u+6,y,[('#000000',0),('#f3e6c4',.9*a)]))
    elif k=='Light leak':dr(A,full,1);dr(Z,full,e);s=math.sin(math.pi*clamp(q));lit(c,glow('#FFB45A'),x-w*.4+w*e,y-h*.5,w*1.3,h*2,s*.95*a)
    c.drawRect(R(x,y+h-40,w,40),grad(0,y+h-40,0,y+h,[('#000000',0),('#000000',.75*a)]));c.restore();c.drawRRect(r,P('#ffffff',.14*a,w=1.4) if sel<=0 else P(GOLD,a*max(sel,.2),w=1.4+3*sel))
    text(c,k,x+2,y+h+28,23,mixc(INK2,GOLD,sel),a,UIB if sel>.4 else UI)
def tool_trans(c,t,pairs,sel,a=1.):
    w=(LW-60-16)/2;h=279
    for i,k in enumerate(TKIND):
        x=30+(i%2)*(w+16);y=92+(i//2)*(h+52);kk=eo((t-i*.05)/.35);q=clamp(((t*.75+i*.17)%1.)*1.5-.25);c.save();c.translate(0,40*(1-kk));tile_trans(c,k,x,y,w,h,*pairs[i],q,a*kk,sel.get(k,0.));c.restore()
def tool_speed(c,T,t,a=1.,S=None):
    """speed and zoom of the clips round the playhead, as set in the edit"""
    S=S or SHOTS;head(c,'Speed',104,a);x,y,w,h=30,122,LW-60,400;c.drawRRect(rr(x,y,w,h,10),P('#0b0d10',.9*a));Y=lambda v:y+h-24-(clamp(v,.4,1.4)-.4)*(h-50)
    for v,l in((.5,'0.5×'),(1.,'1×')):c.drawRect(R(x,Y(v),w,1.2),P('#ffffff',.10*a));text(c,l,x+10,Y(v)-8,21,INK3,a)
    s0,s1=T-1.9,T+1.9;X=lambda q:x+(q-s0)/(s1-s0)*w;c.save();c.clipRect(R(x,y,w,h));pts=[]
    def sp(q):
        i=next((i for i,s in enumerate(S) if s['t0']<=q<s['t1']),None)
        if i is None:return 1.
        s=S[i];v=s['sp']
        if i+1<len(S) and s['t1']-q<.12:v=lerp(v,(v+S[i+1]['sp'])/2,ss(1-(s['t1']-q)/.12))
        if i>0 and q-s['t0']<.12:v=lerp(v,(v+S[i-1]['sp'])/2,ss(1-(q-s['t0'])/.12))
        return v
    N=120;pts=[(X(s0+(s1-s0)*i/N),Y(sp(s0+(s1-s0)*i/N))) for i in range(N+1)];f=poly([(x,y+h)]+pts+[(x+w,y+h)]);c.drawPath(f,grad(0,y,0,y+h,[(GOLD,.30*a),(GOLD,.02)]));c.drawPath(poly(pts),P(GOLD,a,w=4.5,cap=True))
    for s in S:
        if s0<s['t0']<s1:c.drawRect(R(X(s['t0'])-.7,y,1.4,h),P('#ffffff',.16*a))
    c.drawRect(R(X(T)-1.5,y,3,h),P(GOLDL,a));c.restore();v=sp(T);c.drawCircle(X(T),Y(v),10,P(GOLDL,a));cur=next((s for s in S if s['t0']<=T<s['t1']),S[0]);text(c,f"{cur['sp']:.1f}×",x+w-16,y+50,46,INK,a,DISPM,al=1)
    y+=h+50;head(c,'Zoom',y,a);y+=18;h=400;c.drawRRect(rr(x,y,w,h,10),P('#0b0d10',.9*a));c.save();c.clipRect(R(x,y,w,h));Zy=lambda z:y+h-34-(z-1)*(h-90)/.11
    for s in S:
        if s['t1']<s0 or s['t0']>s1:continue
        a0,a1=(X(s['t0'])+6,Zy(s['z'][0])),(X(s['t1'])-6,Zy(s['z'][1]));act=s is cur;c.drawPath(poly([a0,a1]),P(GOLD if act else INK3,a,w=4 if act else 2.4,cap=True))
        for px,py in(a0,a1):dia(c,px,py,11 if act else 8,GOLDL if act else INK3,a)
    c.drawRect(R(X(T)-1.5,y,3,h),P(GOLDL,a));k=clamp((T-cur['t0'])/(cur['t1']-cur['t0']));z=lerp(*cur['z'],k);c.drawCircle(X(T),Zy(z),9,P(INK,a));c.restore();text(c,f'{z*100:.0f}%',x+w-16,y+50,46,INK,a,DISPM,al=1,tn=True)
def dia(c,x,y,s,col,a=1.):t=skia.Path();t.moveTo(x,y-s);t.lineTo(x+s,y);t.lineTo(x,y+s);t.lineTo(x-s,y);t.close();c.drawPath(t,P(col,a))
def tool_text(c,t,items,sel=-1,a=1.):
    """the film's titles as cards"""
    y=92
    for i,(l,f,s) in enumerate(items):
        k=eo((t-i*.07)/.38);q=1. if i==sel else 0.;h=150;c.save();c.translate(70*(1-k),0);c.drawRRect(rr(22,y,LW-44,h,12),grad(0,y,0,y+h,[('#1b1a17',a*k),('#100f0e',a*k)]));c.drawRRect(rr(22,y,LW-44,h,12),P('#ffffff',.10*a*k,w=1.4) if not q else P(GOLD,a*k,w=4))
        L=l.split('|');lh=s*1.08;y0=y+h/2-lh*(len(L)-1)/2+s*.35
        for j,m in enumerate(L):text(c,m,LW/2,y0+j*lh,s,GOLDL if f is DISP else INK,a*k,f,al=.5,paint=goldp(0,y0+j*lh-s*.8,0,y0+j*lh+s*.1,a*k) if f is DISP else None)
        c.restore();y+=h+16
