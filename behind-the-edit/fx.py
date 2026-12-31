"""Light, particles and depth: what makes the workspace glow. Everything is a pure function of time, like the rest of the film.
All of it is drawn once per frame: light has no edges, so it needs no extra pictures for its motion blur; moving grains are drawn as the
short lines they leave while the shutter is open. The soft light clips (work/bte/hf) were generated for this film: no people, no words."""
from parts import *
RN=np.random.default_rng(2026).random((8192,8)).astype(np.float32)          # one table of fixed "random" numbers for every particle
rn=lambda s,n:RN[(np.arange(n)+int(s)*977)%8192]
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
@functools.lru_cache(256)
def ink(c):return np.array([int(c[i:i+2],16) for i in(1,3,5)],np.float32)
TEAL,VIO,COR,BLU='#5FE3CB','#9B84F0','#FF9A78','#7FA4FF'
SHUT=.5/60                                                                   # the shutter is open for half a frame
# ------------------------------------------------------------------ how loud the music is: the light breathes with it
def _follow(x,up,dn):
    o=np.zeros_like(x);v=0.
    for i,q in enumerate(x):v+=(q-v)*(up if q>v else dn);o[i]=v
    return o
_low=TK['low']/np.percentile(TK['low'],99.5);KICK_=_follow(np.clip(_low,0,1.2),.75,.055);_all=(TK['score']+TK['hook']);_all=_all/np.percentile(_all,99.5);LOUD_=_follow(np.clip(_all,0,1.2),.30,.03);_I=np.arange(len(KICK_))
def kick(t):return float(np.interp(heard(t)*HZ,_I,KICK_))
def loud(t):return float(np.interp(heard(t)*HZ,_I,LOUD_))
# ------------------------------------------------------------------ many small lights in one call
def _white(a):q=np.clip(a,0,1)*255;return skia.Image.fromarray(np.dstack([q]*4).round().astype(np.uint8).copy(),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType).withDefaultMipmaps()
@functools.lru_cache(1)
def atlas():          # 0 soft light, 1 grain with a halo, 2 out-of-focus disc, 3 glint
    y,x=np.mgrid[-1:1:128j,-1:1:128j];r=np.sqrt(x*x+y*y);soft=np.clip(1-r,0,1)**2.3;dot=np.clip(np.clip(1-r,0,1)**3*.42+np.exp(-(r/.15)**2),0,1)*np.clip((1-r)*8,0,1)
    e=np.clip((.98-r)/.62,0,1);disc=e*e*(3-2*e)*.62;g=np.clip(1-r,0,1);glint=np.clip(np.exp(-(r/.10)**2)+.75*g**1.5*(np.exp(-(np.abs(x)/.022)**1.2)+np.exp(-(np.abs(y)/.022)**1.2))+.25*g**4,0,1)
    return _white(np.hstack([soft,dot,disc,glint]))
def argb(C,A):C=np.clip(np.broadcast_to(C,(len(A),3)),0,255).astype(np.uint32);return (np.clip(A*255+.5,0,255).astype(np.uint32)<<24|C[:,0]<<16|C[:,1]<<8|C[:,2]).tolist()
_ATP=None
def dots(c,X0,Y0,X1,Y1,S,A,C,K=1,a=1.,thin=True):
    """soft grains that move from (X0,Y0) to (X1,Y1) while the shutter is open. S radius on screen, A strength, C colour (one, or one each), K which grain"""
    global _ATP
    n=len(X0)
    if not n:return
    S=np.broadcast_to(S,n).astype(np.float32);A=np.broadcast_to(A,n)*a;K=np.broadcast_to(K,n);dx,dy=X1-X0,Y1-Y0;L=np.hypot(dx,dy);cx,cy=(X0+X1)/2,(Y0+Y1)/2;hl=S+L/2;A=A*np.clip((2.2*S+1)/(2.2*S+1+L),.10,1)**.72 if thin else A          # the longer the streak, the thinner its light
    ok=np.nonzero((A>.005)&(S>.3)&(cx>-hl)&(cx<W+hl)&(cy>-hl)&(cy<H+hl)&(L<2600))[0]
    if not len(ok):return
    dx,dy,L,cx,cy,hl,S,A,K=(q[ok] for q in(dx,dy,L,cx,cy,hl,S,A,K));C=C[ok] if np.ndim(C)==2 else C;m=len(ok);w=L>1e-2;ux=np.where(w,dx/np.maximum(L,1e-2),1.);uy=np.where(w,dy/np.maximum(L,1e-2),0.);ax,ay=ux*hl,uy*hl;nx,ny=-uy*S,ux*S
    V=np.stack([cx-ax-nx,cy-ay-ny,cx+ax-nx,cy+ay-ny,cx+ax+nx,cy+ay+ny,cx-ax+nx,cy-ay+ny],1).reshape(-1,2);k=K.astype(np.float32)*128+.5;o=np.full(m,.5,np.float32);e=np.full(m,127.,np.float32);T=np.stack([k,o,k+e,o,k+e,o+e,k,o+e],1).reshape(-1,2)
    q=argb(C,np.clip(A,0,1));cs=[x for x in q for _ in range(4)];ix=[i*4+j for i in range(min(m,8000)) for j in(0,1,2,0,2,3)]
    if _ATP is None:_ATP=skia.Paint(Shader=atlas().makeShader(LIN));_ATP.setBlendMode(ADD)
    for s in range(0,m,8000):          # one call holds up to 65,000 corners
        z=min(m,s+8000);c.drawVertices(skia.Vertices.MakeCopy(skia.Vertices.kTriangles_VertexMode,[skia.Point(*p) for p in V[s*4:z*4].tolist()],[skia.Point(*p) for p in T[s*4:z*4].tolist()],cs[s*4:z*4],ix[:(z-s)*6]),_ATP,skia.BlendMode.kModulate)
def tris(c,XY,C,ix,a=1.,add=True):          # shaded triangles; XY (n,2), C list of colours
    p=skia.Paint(AntiAlias=True,Alphaf=a);pts=[skia.Point(*q) for q in XY.tolist()]
    if add:p.setBlendMode(ADD)
    c.drawVertices(skia.Vertices.MakeCopy(skia.Vertices.kTriangles_VertexMode,pts,pts,C,ix),p,skia.BlendMode.kDst)
# ------------------------------------------------------------------ sparks, rings, trails
def sparks(c,cam,P0,q,n=60,seed=0,sp=900.,life=.75,grav=1500.,N=None,cone=1.,col=GOLDL,w=3.4,drag=2.4,a=1.,glint=.10,hot='#FF9A3C'):
    """grains of light thrown out of one point; q: seconds since the burst"""
    if not 0<=q<life*1.05 or a<=0:return
    r=rn(seed,n);d=unit(r[:,:3]*2-1);d=d if N is None else unit(np.asarray(N,float)*1.15+d*cone);v=sp*(.18+.82*r[:,3]**1.6);L=life*(.45+.55*r[:,4]);g=np.array([0,grav,0.])
    def pos(q):e=(1-np.exp(-drag*q))/drag;return np.asarray(P0,float)+d*(v*e)[:,None]+g*(q*q*.3)
    X1,Y1,D1=cam.pt(pos(q));f=np.clip(1-q/L,0,1)**1.25*a;ok=(D1>40)&(f>.01)&(X1>-300)&(X1<W+300)&(Y1>-300)&(Y1<H+300)
    if not ok.any():return
    X0,Y0,D0=cam.pt(pos(max(q-.034,0)));ok&=D0>40;C=np.clip(ink(col)*(1-.2*r[:,5:6])+(ink(hot)-ink(col))*(.75*(1-f[:,None]/max(a,1e-3)))**1.5,0,255);k=cam.f/np.maximum(D1,60);S=np.maximum(w*k*(.55+.9*r[:,6]),1.3)
    dots(c,X0[ok],Y0[ok],X1[ok],Y1[ok],S[ok]*1.5,np.minimum(f[ok]*1.7,1),C[ok],0);dots(c,X1[ok],Y1[ok],X1[ok],Y1[ok],S[ok]*2.6,f[ok],C[ok],1);m=ok&(r[:,7]<glint);dots(c,X1[m],Y1[m],X1[m],Y1[m],24*k[m]*(.5+r[m,6]),f[m]*.8,C[m],3)
def ring(c,cam,pl,u,v,q,r1=420.,life=.75,col=GOLD,w=10.,a=1.,r0=0.,asp=1.):
    """a wave of light running out over a surface"""
    if not 0<=q<life or a<=0:return
    k=q/life;r=lerp(r0,r1,eo(k,2.6));f=(1-k)**1.7*a
    with on(c,cam,pl):
        for m,b_ in((5.,.07),(2.4,.14),(1.,.38),(.28,.95)):
            p=P(col if m>.5 else GOLDL,clamp(f*b_),w=max(w*m*(1-.55*k),1.2),blend=ADD);c.drawOval(R(u-r,v-r*asp,2*r,2*r*asp),p)
def ribbon(c,cam,Pts,w,col=GOLD,a=1.,core=GOLDL,tail=1.6,flat=False,edge=None):
    """a trail of light along a path in space; the last point is the head. flat: Pts are already on screen; edge: strength of every point"""
    if a<=.01 or len(Pts)<3:return
    if flat:X,Y=np.asarray(Pts,float).T;D=np.ones(len(X));z=1.
    else:
        X,Y,D=cam.pt(np.asarray(Pts,float));z=cam.f;ok=D>60
        if ok.sum()<3:return
        X,Y,D=X[ok],Y[ok],D[ok];edge=edge[ok] if edge is not None else None
    n=len(X);dx,dy=np.gradient(X),np.gradient(Y);L=np.maximum(np.hypot(dx,dy),1e-3);s=np.linspace(0,1,n);E=s**tail if edge is None else edge
    for m,b_,cc in((3.6,.15,col),(1.25,.42,col),(.36,.95,core)):          # soft across: a bright middle line with dark edges
        h=w*m*z/D*(.15+.85*s if edge is None else 1.);nx,ny=-dy/L*h,dx/L*h;V=np.stack([X+nx,Y+ny,X,Y,X-nx,Y-ny],1).reshape(-1,2);A=np.stack([s*0,np.clip(E*b_*a,0,1),s*0],1).reshape(-1)
        tris(c,V,argb(ink(cc),A),[i*3+k for i in range(n-1) for k in(0,1,3,1,4,3,1,2,4,2,5,4)])
def trace(c,cam,pl,x,y,w,h,q,col=GOLD,a=1.,width=5.):
    """light runs round the edge of a panel, from the middle of its lower side to the middle of its upper side, and fades behind itself"""
    if not 0<q<1.7:return
    for g in(-1,1):
        K=np.array([(x+w/2,y+h),(x+w/2+g*w/2,y+h),(x+w/2+g*w/2,y),(x+w/2,y)],float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(K,axis=0).T))];s=np.linspace(max(0,min(q,1)-.55)*d[-1],min(q,1)*d[-1],54);u=np.interp(s,d,K[:,0]);v=np.interp(s,d,K[:,1]);ribbon(c,cam,pl.O+u[:,None]*pl.U+v[:,None]*pl.V+2*pl.N,width,col,a*(1-ramp(q,.85,1.7)))
        if q<1.1:X,Y,D=cam.pt([pl.O+u[-1]*pl.U+v[-1]*pl.V+2*pl.N]);r=70*cam.f/max(D[0],60);lit(c,glow('#FFE7AE',2.4),X[0]-r,Y[0]-r,2*r,2*r,.9*a*(1-ramp(q,.8,1.1)))
def flare(c,x,y,r,a=1.,col='#FFD890',streak=1.):
    """a light seen through a lens: core, halo and a long flat streak"""
    if a<=.01:return
    lit(c,glow(col,2.0),x-r,y-r,2*r,2*r,a*.75);lit(c,glow('#FFF6DF',2.6),x-r*.36,y-r*.36,r*.72,r*.72,a)
    if streak>0:c.save();c.translate(x,y);c.rotate(90);w=r*.085;softbeam(c,-w,-r*2.6*streak,2*w,r*5.2*streak,col,2.2,a*.55,r*2.5*streak,r*2.5*streak);softbeam(c,-w*.3,-r*2.0*streak,w*.6,r*4.0*streak,'#FFF6DF',2.0,a*.8,r*1.9*streak,r*1.9*streak);c.restore()
def speedlines(c,q,life=.34,x=W/2,y=H/2,n=70,seed=5,a=1.,radial=True,y0=0.,y1=H,r0=260.):
    """streaks thrown over the whole frame: out of one point (zoom), or sideways between y0 and y1 (whip)"""
    if not 0<=q<life or a<=0:return
    r=rn(seed,n);k=q/life;f=math.sin(math.pi*min(k*1.25+.12,1))*(1-k)**.6*a;z=eo(k,2.2);C=np.where(r[:,5:6]<.72,ink('#FFE7B8'),np.where(r[:,5:6]<.87,ink(TEAL),ink(VIO)))
    if radial:g=r[:,0]*2*math.pi;d0=r0+(r[:,1]*700+900*z)*(.4+.6*r[:,2]);L=(160+520*r[:,3])*(.3+z);x0,y0_=x+np.cos(g)*d0,y+np.sin(g)*d0;x1,y1_=x+np.cos(g)*(d0+L),y+np.sin(g)*(d0+L)
    else:yq=y0+(y1-y0)*r[:,0];L=(260+800*r[:,3]);xq=-900+r[:,1]*1500+2300*z*(.5+.8*r[:,2]);x0,y0_,x1,y1_=xq,yq,xq+L,yq
    dots(c,x0,y0_,x1,y1_,2.+5*r[:,4]**2,f*(.12+.55*r[:,6]**2),C,0,a=1.,thin=False)
def neon(c,x,y,w,h,col,a):          # a row of the timeline lit from inside
    if a<=.01:return
    c.save();c.translate(x,y+h/2);c.rotate(-90);softbeam(c,-h*1.35,0,h*2.7,w,col,2.2,a,min(160,w*.2),min(160,w*.2));c.restore()
def curtain(c,cam,tl,u,v0,v1,hgt=300.,a=1.,col=GOLD):
    """an upright sheet of light on the timeline, thrown up by a cut; it fades towards its top and both its ends"""
    d=tl.pl.at(u,(v0+v1)/2)-cam.C;a*=clamp(.30+1.6*abs(float(d@tl.pl.U))/float(np.linalg.norm(d)))          # seen from its edge a sheet of light would burn out
    if a<=.01:return
    n=9;s=np.linspace(0,1,n);e=np.sin(math.pi*np.clip(s,.0,1.))**.7;K=((0.,.80),(.10,.42),(.42,.16),(1.,0.));Q=[]
    for h,_ in K:Q.append(tl.pl.O+u*tl.pl.U+(v0+(v1-v0)*s)[:,None]*tl.pl.V+(4+hgt*h)*tl.pl.N)
    X,Y,D=cam.pt(np.concatenate(Q))
    if (D<60).any():return
    C=[]
    for i,(h,b_) in enumerate(K):C+=argb(ink(GOLDL if i==0 else col),b_*a*e)
    tris(c,np.stack([X,Y],1),C,[q for r in range(len(K)-1) for i in range(n-1) for q in(r*n+i,r*n+i+1,(r+1)*n+i,r*n+i+1,(r+1)*n+i+1,(r+1)*n+i)])
# ------------------------------------------------------------------ air: thousands of grains between the camera and the far wall
AIR=RN[:4000,:].copy();AIR[:,0]=AIR[:,0]*5600-2800;AIR[:,1]=AIR[:,1]*3600-2300;AIR[:,2]=AIR[:,2]*3300-1900
AIRC=np.where(AIR[:,7:8]<.70,ink('#FFD795'),np.where(AIR[:,7:8]<.82,ink(TEAL),np.where(AIR[:,7:8]<.94,ink('#FFF3DA'),ink(VIO))))
def _air(t,n,flow,drift):
    q=AIR[:n];h=q[:,3];x=(q[:,0]+2800+drift*t+46*np.sin(t*.33+h*40)*flow)%5600-2800;y=(q[:,1]+2300-t*(9+26*q[:,4])*flow)%3600-2300+26*np.sin(t*.41+h*31);z=q[:,2]+30*np.sin(t*.29+h*53);return np.stack([x,y,z],1)
def air(c,cam0,cam1,t,a=1.,near=False,n=2200,flow=1.,drift=0.,clear=None):
    """near: only the grains in front of the panels. clear: (x0, x1, y0, y1) on screen, a zone that large soft discs leave free"""
    P0,P1=_air(t,n,flow,drift),_air(t+SHUT,n,flow,drift);X0,Y0,D0=cam0.pt(P0);X1,Y1,D1=cam1.pt(P1);i=np.nonzero((D0>150)&(D1>150)&((P0[:,2]>260)==near)&(X0>-300)&(X0<W+300)&(Y0>-300)&(Y0<H+300)&(np.abs(X1-X0)<1500)&(np.abs(P1[:,0]-P0[:,0])<900)&(np.abs(P1[:,1]-P0[:,1])<900))[0]
    if not len(i):return
    X0,Y0,X1,Y1,D=X0[i],Y0[i],X1[i],Y1[i],D0[i];q=AIR[i];foc=cam0.dist;k=cam0.f/D;coc=np.abs(1-foc/D)*foc/900*6.5*np.clip(cam0.f/2000,.6,1.2);s=k*(1.5+2.6*q[:,5]);S=np.clip(np.maximum(s*2.6,coc*2.),1.6,34);b_=np.clip((s*2.6/S)**1.30,.030,1)*np.where(s*3>S,1.25,.62);tw=.55+.45*np.sin(t*(1.1+2.6*q[:,6])+q[:,3]*60);A=a*b_*tw*(.22+.80*q[:,4]);K=np.where(S>9,2,1)
    if clear is not None:x0,x1,y0,y1=clear;A=np.where((X0>x0)&(X0<x1)&(Y0>y0)&(Y0<y1)&(S>7),A*.12,A)
    dots(c,X0,Y0,X1,Y1,S,A,AIRC[i],K)
# ------------------------------------------------------------------ prepared light clips (work/bte/hf): soft pictures on black, 60 a second
class Light:
    def __init__(s,name):s.r=reel('hf/'+name);s.n=1+max(int(k) for k in s.r.ix);s.c={}
    def raw(s,k):
        k=int(clamp(k,0,s.n-1))
        if k not in s.c:
            if len(s.c)>4:s.c.pop(next(iter(s.c)))
            s.c[k]=s.r.raw(k)
        return s.c[k]
    def at(s,q):          # q: seconds into the clip, any fraction
        x=clamp(q*60,0,s.n-1.001);k=int(x);f=x-k;return s.raw(k) if f<.04 else s.raw(k+1) if f>.96 else cv2.addWeighted(s.raw(k),1-f,s.raw(k+1),f,0)
    def loop(s,q):d=(s.n-2)/60;x=q%(2*d);return s.at(x if x<d else 2*d-x)          # to and fro, without a jump
@functools.lru_cache(12)
def light(n):return Light(n)
def lay(dst,im,gain=1.,tint=(1,1,1),sc=1.,cx=.5,cy=.5,turn=0.,flip=False,mask=None):
    """adds a light clip to the picture dst (float32). cx, cy: where its middle lies in the frame; tint is red, green, blue; mask (h,w) weakens it in places"""
    if gain<=.004:return
    h,w=dst.shape[:2];ih,iw=im.shape[:2];k=max(w/iw,h/ih)*sc;M=cv2.getRotationMatrix2D((iw/2,ih/2),turn,k);M[:,2]+=(w*cx-iw/2,h*cy-ih/2)
    if flip:M=M@np.array([[-1,0,iw],[0,1,0],[0,0,1.]])
    q=cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101) if (iw,ih)!=(w,h) or sc!=1 or cx!=.5 or cy!=.5 or turn or flip else im
    q=cv2.multiply(q,(tint[2]*gain,tint[1]*gain,tint[0]*gain,0),dtype=cv2.CV_32F)
    if mask is not None:q*=mask[...,None]
    cv2.accumulate(q,dst)
# ------------------------------------------------------------------ letters with depth
def solid(c,cam,pl,s,x,y,size,face,depth=44.,n=14,a=1.,al=.5,track=0.,front=None,back='#2a1c07',near='#C2923F',rim=.55):
    """a word cut out of thick metal: many thin layers from back to front, then its face"""
    if a<=.004:return
    for i in range(n):
        k=i/(n-1)
        with on(c,cam,pl.lift(-depth*(1-k))):text(c,s,x,y,size,mixc(back,near,k**1.4),a,face,track,al=al)
    with on(c,cam,pl.lift(.6)):
        text(c,s,x,y,size,INK,a,face,track,al=al,paint=front(a) if front else None)
        if rim>0:p=grad(0,y-size*.75,0,y,[('#FFFFFF',rim*a),('#FFFFFF',.05*a)]);p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(max(size*.010,1.2));text(c,s,x,y,size,INK,a,face,track,al=al,paint=p)
def sheen(c,s,x,y,size,face,q,a=1.,al=.5,track=0.):          # a band of light running over the letters, q 0..1
    if not 0<q<1:return
    w=face.width(s,size,track);x0=x-w*al;m=x0-w*.25+w*1.5*q;c.saveLayer();text(c,s,x,y,size,INK,1,face,track,al=al);p=grad(m-150,0,m+150,60,[('#ffffff',0),('#fffdf2',.95*a),('#ffffff',0)]);p.setBlendMode(skia.BlendMode.kSrcIn);c.drawRect(R(x0-40,y-size*1.2,w+80,size*1.6),p);c.restore()
