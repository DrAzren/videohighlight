"""A small 3D drawing engine on Skia: flat planes in space, one camera, soft shadows, light, type and film finishing.
Everything is a pure function of time, so any frame can be drawn on its own and always comes out the same."""
import os,math,json,glob,pickle,functools
import numpy as np,cv2,skia
import uharfbuzz as hb
cv2.setNumThreads(1)
HERE=os.path.dirname(os.path.abspath(__file__));WK=os.path.join(HERE,'..','work');AS=os.path.join(WK,'bte')
W,H=1080,1920
# ------------------------------------------------------------------ numbers and easing
clamp=lambda x,a=0.,b=1.:a if x<a else b if x>b else x
lerp=lambda a,b,t:a+(b-a)*t
def ramp(t,a,b):return clamp((t-a)/(b-a)) if b>a else float(t>=a)
ss=lambda x:(lambda v:v*v*(3-2*v))(clamp(x))
ss5=lambda x:(lambda v:v*v*v*(v*(6*v-15)+10))(clamp(x))
eo=lambda x,p=3:1-(1-clamp(x))**p                      # fast in, soft landing
ei=lambda x,p=3:clamp(x)**p
def eio(x,p=3):x=clamp(x);return .5*(2*x)**p if x<.5 else 1-.5*(2-2*x)**p
expo=lambda x:1. if x>=1 else 0. if x<=0 else 1-2**(-10*x)
def back(x,s=1.7):x=clamp(x)-1;return x*x*((s+1)*x+s)+1
def spring(t,f=3.2,d=7.):return 1. if t>1.6 else 0. if t<=0 else 1-math.exp(-d*t)*math.cos(2*math.pi*f*t)
def hsh(i,k=0):x=math.sin(i*127.1+k*311.7+.5)*43758.5453;return x-math.floor(x)          # fixed "random" numbers
def keys(t,K):          # K: (time, value, ease into this key)
    if t<=K[0][0]:return K[0][1]
    for a,b in zip(K,K[1:]):
        if t<=b[0]:return lerp(a[1],b[1],(b[2] if len(b)>2 else ss)((t-a[0])/(b[0]-a[0])))
    return K[-1][1]
# ------------------------------------------------------------------ colour
def rgb(h,a=1.):h=h.lstrip('#');return skia.ColorSetARGB(int(clamp(a)*255+.5),int(h[0:2],16),int(h[2:4],16),int(h[4:6],16))
def mixc(a,b,t):
    a,b=a.lstrip('#'),b.lstrip('#');return '#'+''.join(f'{int(lerp(int(a[i:i+2],16),int(b[i:i+2],16),clamp(t))+.5):02x}' for i in(0,2,4))
BG,INK,INK2,INK3='#0b0c0e','#F6EFE0','#B4AD9F','#7d786e'
GOLD,GOLDL,GOLDD='#EBC877','#FFF0C4','#B98936'
# ------------------------------------------------------------------ camera
class Cam:
    """orbits a target: yaw turns it to the right of the target, pitch lifts it; sx, sy say where the target sits on screen"""
    def __init__(s,x=0,y=0,z=0,dist=2300,yaw=0,pitch=0,roll=0,f=2000,sx=W/2,sy=H/2):
        cy,syw,cp,sp=math.cos(yaw),math.sin(yaw),math.cos(pitch),math.sin(pitch)
        B=np.array([syw*cp,-sp,cy*cp]);s.F=-B;R=np.array([cy,0,-syw]);D=np.cross(R,s.F);c,q=math.cos(roll),math.sin(roll)
        s.R=c*R+q*D;s.D=c*D-q*R;s.C=np.array([x,y,z],float)+dist*B;s.f=f;s.X=f*s.R+sx*s.F;s.Y=f*s.D+sy*s.F
    def pt(s,P):
        d=np.asarray(P,float)-s.C;w=d@s.F;w=np.where(np.abs(w)<1e-3,1e-3,w);return (d@s.X)/w,(d@s.Y)/w,w
    def mat(s,O,U,V):
        d=O-s.C;m=skia.Matrix();q=(s.X@U,s.X@V,s.X@d,s.Y@U,s.Y@V,s.Y@d,s.F@U,s.F@V,s.F@d);k=1/max(abs(q[8]),1e-6);m.setAll(*[float(v*k) for v in q]);return m
class Plane:
    """a flat sheet in space with its own x and y axis and a normal"""
    def __init__(s,O,U,V):s.O,s.U,s.V=(np.asarray(q,float) for q in(O,U,V));n=np.cross(s.U,s.V);s.N=n/np.linalg.norm(n)
    def at(s,u,v,h=0):return s.O+u*s.U+v*s.V+h*s.N
    def lift(s,h):return Plane(s.O+h*s.N,s.U,s.V)
def rot(yaw=0,pitch=0,roll=0):
    a,b,c=yaw,pitch,roll;Y=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);X=np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]]);Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]);return Y@X@Z
def card(C,M,w,h,sc=1.):return Plane(np.asarray(C,float)-M[:,0]*w*sc/2-M[:,1]*h*sc/2,M[:,0]*sc,M[:,1]*sc)
def quat(M):
    t=np.trace(M)
    if t>0:s=math.sqrt(t+1)*2;q=[s/4,(M[2,1]-M[1,2])/s,(M[0,2]-M[2,0])/s,(M[1,0]-M[0,1])/s]
    else:
        i=int(np.argmax(np.diag(M)));j,k=(i+1)%3,(i+2)%3;s=math.sqrt(max(M[i,i]-M[j,j]-M[k,k]+1,1e-9))*2;q=[0]*4;q[0]=(M[k,j]-M[j,k])/s;q[i+1]=s/4;q[j+1]=(M[j,i]+M[i,j])/s;q[k+1]=(M[k,i]+M[i,k])/s
    return np.array(q)
def slerp(A,B,t):
    a,b=quat(A),quat(B);b=-b if a@b<0 else b;q=a+(b-a)*t;w,x,y,z=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
# ------------------------------------------------------------------ pictures
SAMP=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear);LIN=skia.SamplingOptions(skia.FilterMode.kLinear);CUB=skia.SamplingOptions(skia.CubicResampler.Mitchell())
def toimg(a,mip=True):
    a=cv2.cvtColor(a,cv2.COLOR_BGR2BGRA) if a.shape[2]==3 else a;i=skia.Image.fromarray(a,colorType=skia.kBGRA_8888_ColorType);return i.withDefaultMipmaps() if mip else i
class Reel:
    """a numbered set of JPEG frames; packed into one file that all render processes share"""
    def __init__(s,name):
        s.p=os.path.join(AS,name);P=sorted(glob.glob(s.p+'_[0-9]*.pkl')) or glob.glob(s.p+'.pkl')
        if not os.path.exists(s.p+'.bin') or any(os.path.getmtime(q)>os.path.getmtime(s.p+'.bin') for q in P):
            ix={};o=0;t=f'{s.p}.{os.getpid()}.tmp'
            with open(t,'wb') as f:
                for q in P:
                    for k,v in pickle.load(open(q,'rb')).items():ix['|'.join(map(str,k)) if isinstance(k,tuple) else str(k)]=[o,len(v)];f.write(v);o+=len(v)
            json.dump(ix,open(s.p+'.json','w'));os.replace(t,s.p+'.bin')
        s.ix=json.load(open(s.p+'.json'));s.b=np.memmap(s.p+'.bin',np.uint8,'r')
    def has(s,k):return str(k) in s.ix
    def raw(s,k,red=1):o,n=s.ix[str(k)];return cv2.imdecode(np.asarray(s.b[o:o+n]),{1:cv2.IMREAD_COLOR,2:cv2.IMREAD_REDUCED_COLOR_2,4:cv2.IMREAD_REDUCED_COLOR_4}[red])
@functools.lru_cache(32)
def reel(n):return Reel(n)
@functools.lru_cache(900)
def pic(n,k,red=1):return toimg(reel(n).raw(k,red),red<4)
# ------------------------------------------------------------------ paint helpers
ADD=skia.BlendMode.kPlus
def P(c,a=1.,w=0,blend=None,cap=False):
    p=skia.Paint(AntiAlias=True,Color=rgb(c,a) if isinstance(c,str) else c)
    if w:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(w)
    if cap:p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
    if blend is not None:p.setBlendMode(blend)
    return p
def grad(x0,y0,x1,y1,cols,pos=None,blend=None):
    p=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([skia.Point(x0,y0),skia.Point(x1,y1)],[rgb(*c) if isinstance(c,tuple) else rgb(c) for c in cols],pos))
    if blend is not None:p.setBlendMode(blend)
    return p
def rr(x,y,w,h,r):return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,w,h),r,r)
R=skia.Rect.MakeXYWH
def goldp(x0,y0,x1,y1,a=1.):return grad(x0,y0,x1,y1,[('#FFF3CF',a),('#EBC877',a),('#B98936',a),('#F0D28C',a)],[.08,.42,.72,1.])
def _spr(a,col):
    c=[int(col[i:i+2],16) for i in(5,3,1)];o=np.zeros(a.shape+(4,),np.float32);q=np.clip(a,0,1);o[...,3]=q*255
    for i in range(3):o[...,i]=c[i]*q
    return skia.Image.fromarray(o.round().astype(np.uint8),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType).withDefaultMipmaps()
@functools.lru_cache(64)
def glow(col=GOLD,p=2.2):y,x=np.mgrid[-1:1:128j,-1:1:128j];return _spr(np.clip(1-np.sqrt(x*x+y*y),0,1)**p,col)
@functools.lru_cache(64)
def beam(col=GOLD,p=2.4):x=np.linspace(-1,1,128);return _spr(np.repeat((np.clip(1-np.abs(x),0,1)**p)[None],4,0),col)
@functools.lru_cache(64)
def beamf(col=GOLD,p=2.4):x=np.linspace(-1,1,128);y=np.linspace(0,1,96);return _spr(((np.clip(1-np.abs(x),0,1)**p)[None]*(y*y*(3-2*y))[:,None]).astype(np.float32),col)
def softbeam(c,x,y,w,h,col=GOLD,p=2.4,a=1.,f0=0.,f1=0.):          # upright beam of light whose ends fade over f0 and f1
    k=min(1.,h/max(f0+f1,1e-6));f0,f1=f0*k,f1*k
    if f0>0:lit(c,beamf(col,p),x,y,w,f0,a)
    if h-f0-f1>0:lit(c,beam(col,p),x,y+f0,w,h-f0-f1,a)
    if f1>0:c.save();c.translate(0,y+h);c.scale(1,-1);lit(c,beamf(col,p),x,0,w,f1,a);c.restore()
@functools.lru_cache(32)
def shad(r=.34):          # soft rectangle: 128 px, blurred edge of 32 px on every side
    a=np.zeros((128,128),np.float32);a[32:96,32:96]=1;return _spr(cv2.GaussianBlur(a,(0,0),32*r),'#000000')
def shadow(c,x,y,w,h,b,a=.6):          # nine pieces, so the soft edge keeps its width
    i=shad();p=skia.Paint(Alphaf=a);X=[x-b,x+min(b,w/2),x+w-min(b,w/2),x+w+b];Y=[y-b,y+min(b,h/2),y+h-min(b,h/2),y+h+b];S=[0,63,65,128]
    for r in range(3):
        for q in range(3):
            if (r!=1 or q!=1) and X[q+1]-X[q]>.01 and Y[r+1]-Y[r]>.01:c.drawImageRect(i,skia.Rect.MakeLTRB(S[q],S[r],S[q+1],S[r+1]),skia.Rect.MakeLTRB(X[q],Y[r],X[q+1],Y[r+1]),LIN,p)
def lit(c,img,x,y,w,h,a=1.):p=skia.Paint(Alphaf=clamp(a));p.setBlendMode(ADD);c.drawImageRect(img,R(x,y,w,h),LIN,p)
class on:
    """with on(c,cam,plane): draw in the plane's own coordinates"""
    def __init__(s,c,cam,pl):s.c=c;s.m=cam.mat(pl.O,pl.U,pl.V)
    def __enter__(s):s.c.save();s.c.concat(s.m);return s.c
    def __exit__(s,*a):s.c.restore()
def seen(cam,pl,x,y,w,h,m=40):          # is this rectangle on screen?
    X,Y,Z=cam.pt([pl.at(x,y),pl.at(x+w,y),pl.at(x+w,y+h),pl.at(x,y+h)])
    if (Z<20).all():return False
    if (Z<20).any():return True
    return X.max()>-m and X.min()<W+m and Y.max()>-m and Y.min()<H+m
# ------------------------------------------------------------------ type
class Face:
    def __init__(s,file,**ax):
        s.path=os.path.join(HERE,'fonts',file);VP=skia.FontArguments.VariationPosition;co=VP.Coordinates([VP.Coordinate(int.from_bytes(k.encode(),'big'),v) for k,v in ax.items()]);vp=VP(co);fa=skia.FontArguments();fa.setVariationDesignPosition(vp)
        s.tf=skia.Typeface.MakeFromFile(s.path).makeClone(fa);s.hb=hb.Font(hb.Face(hb.Blob.from_file_path(s.path)));s.hb.set_variations(ax);s.up=s.hb.face.upem;s.c={}
    def shape(s,t,size,track=0.,tn=False):
        if not t:return None,0.,[],[],None
        k=(t,round(size,2),round(track,3),tn)
        if k not in s.c:
            q=hb.Buffer();q.add_str(t);q.guess_segment_properties();hb.shape(s.hb,q,{'kern':True,'liga':track==0,'tnum':tn,'lnum':True});g=[i.codepoint for i in q.glyph_infos];xs=[];x=0.;z=size/s.up
            for p in q.glyph_positions:xs.append(x+p.x_offset*z);x+=p.x_advance*z+track*size
            f=skia.Font(s.tf,size);f.setSubpixel(True);f.setEdging(skia.Font.Edging.kAntiAlias);f.setHinting(skia.FontHinting.kNone);b=None
            if g:B=skia.TextBlobBuilder();B.allocRunPosH(f,g,xs,0.);b=B.make()
            if len(s.c)>4000:s.c.clear()
            s.c[k]=(b,x-track*size if g else 0.,g,xs,f)
        return s.c[k]
    def width(s,t,size,track=0.,tn=False):return s.shape(t,size,track,tn)[1]
UI=Face('ArchivoVF.ttf',wght=520,wdth=100);UIB=Face('ArchivoVF.ttf',wght=680,wdth=104);DISP=Face('ArchivoVF.ttf',wght=800,wdth=125);DISPM=Face('ArchivoVF.ttf',wght=600,wdth=125);SER=Face('CormorantVF-Italic.ttf',wght=600)
def text(c,t,x,y,size,col=INK,a=1.,face=None,track=0.,al=0,tn=False,paint=None):          # al: 0 left, .5 centre, 1 right
    b,w,*_=(face or UI).shape(t,size,track,tn)
    if b and a>.004:c.drawTextBlob(b,x-w*al,y,paint or P(col,a))
    return w
# ------------------------------------------------------------------ finishing
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-.50*np.clip(np.sqrt(((xx-W/2)/(W*.80))**2+((yy-H*.47)/(H*.70))**2)-.40,0,1)**1.5).astype(np.float32)
_r=np.random.default_rng(11);GRAIN=[np.round(cv2.GaussianBlur(_r.normal(0,1,(H+64,W+64)).astype(np.float32),(0,0),.75)*3.4).astype(np.int16) for _ in range(4)]
def bloom(f,k=.36,th=182):          # light spills only from bright parts
    q=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32);l=q.max(2,keepdims=True);q*=np.clip((l-th)/(255-th),0,1)
    g=cv2.GaussianBlur(q,(0,0),5)*.6+cv2.GaussianBlur(q,(0,0),17)*.6+cv2.resize(cv2.GaussianBlur(cv2.resize(q,(W//16,H//16),interpolation=cv2.INTER_AREA),(0,0),12),(W//4,H//4))*.5
    return cv2.resize(g*k,(W,H),interpolation=cv2.INTER_LINEAR)
def grain(n,amp=1.):x,y=int(hsh(n,1)*63),int(hsh(n,2)*63);return GRAIN[n%4][y:y+H,x:x+W].astype(np.float32)*amp
class Sheet:
    """a drawing surface backed by a numpy picture"""
    def __init__(s,w=W,h=H):s.a=np.zeros((h,w,4),np.uint8);s.s=skia.Surface(s.a,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType);s.c=s.s.getCanvas()
