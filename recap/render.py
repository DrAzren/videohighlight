"""Composites the graded shots, transitions, walls, split screens and HyperFrames titles.
python render.py [--range a b] [--out f] [--stills t1 t2 ...] [--notitles]   (parallel full render: render.py --all)"""
import sys,os,subprocess,argparse,math
import numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import edl
from edl import W,H,FPS,DUR
cv2.setNumThreads(1)
SH=os.path.join(HERE,'..','work','shots');TI=os.environ.get('TITLES') or os.path.join(HERE,'..','work','titles.mov')
TF=float(os.environ.get('TITLES_FROM') or 0)          # film time at which that titles file starts, when only part of the titles was rendered
S=edl.S;BY={s['id']:k for k,s in enumerate(S)}
eo=lambda x:1-(1-min(max(x,0),1))**3
ss=lambda x:(lambda v:v*v*(3-2*v))(min(max(x,0),1))
class Clip:
    def __init__(s,name):
        s.c=cv2.VideoCapture(f'{SH}/{name}.mp4');s.fps=s.c.get(cv2.CAP_PROP_FPS);s.n=int(s.c.get(cv2.CAP_PROP_FRAME_COUNT));s.i=-1;s.a=None;s.b=None;s.ok=s.n>0
        if not s.ok:print('MISSING',name,flush=True)
        s.fl=None
    def _to(s,i):
        while s.i<i:
            if s.i<i-2:
                if not s.c.grab():break
                s.i+=1;continue
            ok,f=s.c.read()
            if not ok:s.b=s.b if s.b is not None else s.a;break
            s.a,s.b=s.b,f;s.i+=1;s.fl=None
    def at(s,t,flow=False):           # seconds into the intermediate; flow: make in-between frames even from a 60 fps source
        if not s.ok:return np.zeros((H,W,3),np.uint8)
        x=max(t,0)*s.fps
        if s.fps>45 and not flow:
            s._to(min(int(round(x)),s.n-1));return s.b
        i=min(int(x),s.n-2);fr=x-i;s._to(i+1)
        if s.a is None or fr<.06 or fr>1.5:return s.a if s.a is not None and fr<1 else s.b
        if fr>.94:return s.b
        if s.fl is None:
            k=(270,int(270*s.a.shape[0]/s.a.shape[1]));ga,gb=[cv2.cvtColor(cv2.resize(q,k,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for q in(s.a,s.b)]
            D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);h,w=s.a.shape[:2];sc=w/270
            up=lambda f:cv2.resize(cv2.GaussianBlur(f,(0,0),1.5),(w,h))*sc
            s.fl=(up(D.calc(ga,gb,None)),up(D.calc(gb,ga,None)))
        h,w=s.a.shape[:2];gy,gx=np.mgrid[0:h,0:w].astype(np.float32) if not hasattr(s,'g') else s.g;s.g=(gy,gx)
        f1,f2=s.fl;A=cv2.remap(s.a,gx-f1[...,0]*fr,gy-f1[...,1]*fr,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        B=cv2.remap(s.b,gx-f2[...,0]*(1-fr),gy-f2[...,1]*(1-fr),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(A,1-fr,B,fr,0)
CL={}
def clip(n):
    if n not in CL:CL[n]=Clip(n)
    return CL[n]
def srct(s,u):
    D=s['t1']-s['t0']
    if 'ramp' in s:                    # slow - fast - slow speed ramp, scaled so the average equals sp
        a,m,z=s['ramp'];x=np.linspace(0,1,101);v=a+(m-a)*np.exp(-((x-.52)/.17)**2);v*=s['sp']/v.mean()
        c=np.concatenate([[0],np.cumsum((v[1:]+v[:-1])/2)/100]);return float(np.interp(u/D,x,c))*D if u<=D else c[-1]*D+(u-D)*v[-1]
    return max(u,0)*s['sp']
def warp(f,z,dx=0,dy=0,w=W,h=H):
    M=np.float32([[z,0,(1-z)*w/2+dx],[0,z,(1-z)*h/2+dy]])
    return cv2.warpAffine(f,M,(w,h),flags=cv2.INTER_CUBIC if z>1.02 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
STILL={}
def panel(name,t,w,h,flow=False):
    f=clip(name).at(t,flow);return f if f is not None and f.shape[:2]==(h,w) else np.zeros((h,w,3),np.uint8)
def body(s,t):
    """picture of one shot at timeline time t (no transition)"""
    u=t-s['t0'];D=s['t1']-s['t0'];z0,z1=s['z'];p=u/D;z=z0+(z1-z0)*p;dx=2.2*math.sin(t*1.3+s['t0'])+1.2*math.sin(t*2.9);dy=2.0*math.sin(t*1.1+1+s['t0'])
    m=None
    if s['src']=='black':return np.zeros((H,W,3),np.uint8),None
    if s.get('wall'):
        o=np.full((H,W,3),(6,8,10),np.uint8)
        for k in range(15):
            q=t-(edl.WALL['t0']+k*edl.WALL['step'])
            if q<-.001:continue
            x=6+(k%3)*358;y=8+(k//3)*382;f=panel(f'w{k:02d}',q,352,376)
            f=warp(f,1+.10*(1-eo(q/.3)),0,0,352,376)
            fl=max(0,1-q/.22)**1.6
            if fl>0:f=cv2.add(f,np.full_like(f,int(215*fl)))
            o[y:y+376,x:x+352][:min(376,H-y)]=f[:min(376,H-y)]
        return warp(o,z),None
    if 'split' in s:
        sp=edl.SPLIT[s['split']];o=np.full((H,W,3),(6,8,10),np.uint8)
        for k in range(3):
            q=eo((u-.07*k)/.42);y=k*642;v=(sp['bands'][k]+(1.0,))[5];f=panel(f"s{s['split']}{k}",u*v,W,636,v<1);f=warp(f,1.0+.05*p,0,0,W,636)
            off=int((1-q)*W)*(1 if k%2==0 else -1)
            if off>0:o[y:y+636,off:]=f[:,:W-off]
            elif off<0:o[y:y+636,:W+off]=f[:,-off:]
            else:o[y:y+636]=f
        return o,None
    if s.get('layers'):
        if s['id'] not in STILL:STILL[s['id']]=(cv2.imread(f"{SH}/{s['id']}_bg.png"),cv2.imread(f"{SH}/{s['id']}_fg.png",-1))
        bg,fg=STILL[s['id']];h,w=bg.shape[:2];e=1+.05*(1-eo(u/.5));zb=.90+.03*p;o=cv2.warpAffine(bg,np.float32([[zb,0,W/2-w/2*zb-14*(p-.5)],[0,zb,H/2-h/2*zb]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        q=warp(fg,z*e,10*(p-.5)+dx*.5,0);al=q[...,3:].astype(np.float32)/255;sh=cv2.GaussianBlur(np.roll(al[...,0],(26,18),(0,1))[::4,::4],(0,0),11);o*=1-.16*cv2.resize(sh,(W,H))[...,None]
        return np.clip(o*(1-al)+q[...,:3]*al,0,255).astype(np.uint8),None
    if s.get('poster'):
        if s['id'] not in STILL:
            a=cv2.imread(os.path.join(HERE,'..','work',s['src']));P=[a]
            while P[-1].shape[1]>1500:P.append(cv2.resize(P[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
            bg=cv2.resize(P[-1],(W,H));bg=(cv2.GaussianBlur(bg,(0,0),60)*.34).astype(np.uint8);STILL[s['id']]=(P,bg)
        P,bg=STILL[s['id']];fx,fy,zz=s['poster'];q=ss((p-.24)/.76)**1.5;k=1.0*(zz/1.0)**q*(1+.03*p);r0=W/P[0].shape[1];hh=P[0].shape[0]*r0       # k: poster width in frame widths
        L=0
        while L+1<len(P) and P[L+1].shape[1]>=W*k:L+=1
        g=W*k/P[L].shape[1];w1=(1-(1/k))/(1-(1/zz)) if zz>1 else 0;w1=min(max(w1,0),1);ax=.5*(1-w1)+fx*w1;ay=.5*(1-w1)+fy*w1;tx=W/2-ax*W*k;ty=H*(.47+.0*w1)-ay*hh*k
        M=np.float32([[g,0,tx],[0,g,ty]]);f=cv2.warpAffine(P[L],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0));y0,y1=int(np.clip(ty,0,H)),int(np.clip(ty+hh*k,0,H));x0,x1=int(np.clip(tx,0,W)),int(np.clip(tx+W*k,0,W))
        o=bg.copy();o[y0:y1,x0:x1]=f[y0:y1,x0:x1];return o,None
    if s.get('card'):
        if s['id'] not in STILL:STILL[s['id']]=cv2.imread(f"{SH}/{s['id']}.jpg")
        f=STILL[s['id']];zz=z/2;M=np.float32([[zz,0,W/2-f.shape[1]/2*zz],[0,zz,H*.36-f.shape[0]*.36*zz]]);return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT),None
    nm=s['id']+('_c' if s.get('matte') else '');f=clip(nm).at(srct(s,u),bool(s.get('flow')))
    if s['tr'][0]=='punch':z*=1+.10*(1-eo(u/.24))
    if s.get('shake') and u<.7:
        a=16*math.exp(-6*u);dx+=a*math.sin(u*70);dy+=a*math.cos(u*83);z*=1.02+.05*math.exp(-5*u)
    f=warp(f,z,dx,dy)
    if s.get('sink'):y0,y1=s['sink'];f=(f*(1-np.clip((np.arange(H,dtype=np.float32)/H-y0)/(y1-y0),0,1)**.8)[:,None,None]).astype(np.uint8)
    if s.get('matte'):m=warp(clip(s['id']+'_m').at(srct(s,u)),z,dx,dy)[...,0]
    if s.get('pulse'):f=cv2.convertScaleAbs(f,alpha=math.exp(-u/D*1.7))
    return f,m
rng=np.random.default_rng(7)
GR=[cv2.GaussianBlur(rng.normal(0,1,(H+64,W+64)).astype(np.float32),(0,0),.8) for _ in range(5)];GR=[np.round(g/g.std()*3.1).astype(np.int16) for g in GR]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);R=np.sqrt(((xx-W/2)/(W*.78))**2+((yy-H*.47)/(H*.66))**2);VG=(1-.42*np.clip(R-.42,0,1)**1.5)[...,None]
def leak(p,seed):
    w,h=135,240;y,x=np.mgrid[0:h,0:w].astype(np.float32);r=np.random.default_rng(seed);o=np.zeros((h,w,3),np.float32)
    for k in range(4):
        cx=r.uniform(-.2,1.2)*w+(p-.5)*w*r.uniform(.6,1.4);cy=r.uniform(0,1)*h;s=r.uniform(30,62);c=np.float32([(40,120,255),(70,170,255),(30,80,230),(120,205,255)][k]);o+=np.exp(-(((x-cx)/s)**2+((y-cy)/(s*1.8))**2))[...,None]*c*r.uniform(.5,.95)
    return cv2.resize(o,(W,H))
def screen(f,l):return 255-(255-f)*(1-np.clip(l,0,255)/255)
def hblur(f,k):return cv2.blur(f,(int(k)|1,1))
def page(a,b,p):
    p=ss(p);fx=W*1.12*(1-p)-W*.06;w=max(8,300*math.sin(math.pi*min(max(p,0),1))+30);o=b.astype(np.float32).copy();X=np.arange(W,dtype=np.float32)
    sh=1-.55*np.exp(-np.clip(X-fx,0,None)/110);o*=np.where(X>=fx,sh,1)[None,:,None]
    l=int(max(0,min(W,fx-w)));e=int(max(0,min(W,fx)))
    if l>0:o[:,:l]=a[:,:l]*(1-.35*np.exp(-(l-X[:l])/60))[None,:,None]
    if e>l:
        t=(X[l:e]-(fx-w))/w;src=np.clip(fx-w+(1-t)*w*1.0+w*.9*(1-t),0,W-1).astype(int);back=a[:,src].astype(np.float32);paper=np.float32([206,226,238]);sd=(.55+.45*np.sin(t*math.pi))[None,:,None]
        o[:,l:e]=(back*.10+paper*.90)*sd
    return o
def frame(n):
    t=n/FPS;k=None
    for j,s in enumerate(S):
        if s['t0']-1e-6<=t<s['t1']-1e-6:k=j
    if k is None:return np.zeros((H,W,3),np.uint8),None,.0
    s=S[k];f,m=body(s,t);u=t-s['t0'];nm,d=s['tr'];g=1.0
    if d and u<d and nm!='cut' and nm!='punch':
        p=u/d;prev=S[k-1] if k and abs(S[k-1]['t1']-s['t0'])<.01 else None
        if nm=='flash':f=screen(f.astype(np.float32),np.float32([205,232,250])*(1-p)**2*.9)
        elif nm=='dip':
            if prev is not None and p<.42:f=body(prev,t)[0].astype(np.float32)*(1-p/.42);m=None
            else:f=f.astype(np.float32)*ss((p-.42)/.58 if prev is not None else p)
        elif prev is not None:
            a=body(prev,t)[0].astype(np.float32);x=f.astype(np.float32)
            if nm=='xf':q=ss(p);f=a*(1-q)+x*q
            elif nm=='leak':q=ss(p);f=screen(a*(1-q)+x*q,leak(p,s.get('seed',k))*math.sin(math.pi*p)*.95)
            elif nm=='page':f=page(a,x,p)
            elif nm=='whip':
                q=ss(p);o=int(W*q);z=np.concatenate([a,x],1)[:,o:o+W];f=hblur(z,1+260*math.sin(math.pi*min(max(p,.08),.92)))
    f=np.asarray(f,np.float32)*VG
    return f,m,g
def finish(f,m,ov,n):
    if ov is not None:
        a=ov[...,3:].astype(np.float32)/255
        if m is not None:
            mk=1-m.astype(np.float32)/255;mk[int(H*.52):]=1;a=a*mk[...,None]
        f=f*(1-a)+ov[...,2::-1].astype(np.float32)*a
    r=np.random.default_rng(n);x,y=r.integers(0,64,2);g=GR[n%5][y:y+H,x:x+W]
    return np.clip(f+g[...,None]*(.55+.45*(1-f.mean(2,keepdims=True)/255)),0,255).astype(np.uint8)
def titles(f0,nf):
    if not os.path.exists(TI):return None
    return subprocess.Popen(['ffmpeg','-v','error','-ss',f'{max(f0/FPS-TF-.004,0):.4f}','-i',TI,'-frames:v',str(nf),'-f','rawvideo','-pix_fmt','rgba','-'],stdout=subprocess.PIPE,bufsize=W*H*4)
def rd(p):
    if p is None:return None
    b=p.stdout.read(W*H*4);return np.frombuffer(b,np.uint8).reshape(H,W,4) if len(b)==W*H*4 else None
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--range',nargs=2,type=int);ap.add_argument('--out');ap.add_argument('--stills',nargs='*',type=float);ap.add_argument('--dir',default=os.path.join(HERE,'..','work','st'));ap.add_argument('--notitles',action='store_true');ap.add_argument('--all',action='store_true');a=ap.parse_args()
    if a.stills:
        os.makedirs(a.dir,exist_ok=True)
        for t in sorted(a.stills):
            n=int(round(t*FPS));f,m,_=frame(n);ov=None if a.notitles else rd(titles(n,1));cv2.imwrite(f'{a.dir}/{t:07.2f}.jpg',cv2.resize(finish(f,m,ov,n),(540,960),interpolation=cv2.INTER_AREA))
    elif a.range:
        f0,f1=a.range;tp=None if a.notitles else titles(f0,f1-f0)
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','ultrafast','-crf','6','-g','30',a.out],stdin=subprocess.PIPE)
        for n in range(f0,f1):
            f,m,_=frame(n);e.stdin.write(finish(f,m,rd(tp),n).tobytes())
        e.stdin.close();e.wait()
    elif a.all:
        N=int(round(DUR*FPS));q=5;cut=[0,900,1330,1760,2600,N];O=os.path.join(HERE,'..','work')
        P=[subprocess.Popen([sys.executable,__file__,'--range',str(cut[k]),str(cut[k+1]),'--out',f'{O}/seg{k}.mp4']) for k in range(q)]
        print([p.wait() for p in P]);open(f'{O}/seg.txt','w').write(''.join(f"file 'seg{k}.mp4'\n" for k in range(q)))
