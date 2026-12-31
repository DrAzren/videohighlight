"""python render.py still OUT.jpg COLS SCALE t t t ...   |   python render.py range OUT.mp4 A B [scale] [samples]"""
import sys,time,subprocess
from glow import *
FPS=60;N=int(round(END*FPS))
WS=Sheet();TS=Sheet();FS=Sheet();cv2.setNumThreads(1);_ac=np.zeros((H,W,4),np.uint16);VIG3=cv2.merge([VIG]*3)
FX=Sheet();LK=[(b22,.0),(b24,.9),(b27,2.05),(b28,.0),(b30,.9),(b31,3.6)]          # soft leaks of light where one scene gives way to the next: moment, second of the clip
def samples(n):          # more sub-frames when the picture moves fast
    t=n/FPS;p,q=camera(t),camera(t+.5/FPS);a,b_=tline(t),tline(t+.5/FPS)
    P_=[(0,-600,0),(400,-300,0),(0,200,200),(-400,100,100)];X,Y,Z=p.pt(P_);U,V,_=q.pt(P_);m=float(np.max(np.hypot(X-U,Y-V)[Z>50])) if (Z>50).any() else 0
    u=a.T(120.);X,Y,Z=p.pt([a.pl.at(120.,300)]);U,V,_=q.pt([b_.pl.at(b_.u(u),300)]);m=max(m,float(np.hypot(X-U,Y-V)[0]) if t>2.7 else 0)
    if 4.2<t<5.3:X,Y,Z=p.pt([(300,-600,0)]);U,V,_=q.pt([(300,-600-scroll(t+.5/FPS)+scroll(t),0)]);m=max(m,float(np.hypot(X-U,Y-V)[0]))          # the library while it scrolls
    if any(0<=t-CUTT[j]<.27 for j in(0,2,4)):m=max(m,32.)          # a piece is being eaten away
    if b27-.45<t<b27+2*BT+.5:m=max(m,20.)          # clips stand up and lie down
    if 2.6<t<4.45:m=max(m,32.)          # cards fly to the library
    if 5.05<t<6.02:m=max(m,56.)          # the first clips fly close by
    if 9.25<t<10.55:m=max(m,38.)          # the studio clips fly to their levels
    if b32-.24<t<b32+.06:m=max(m,52.)          # the floating rows snap together
    if b35+.25<t<b36+1.45:m=max(m,28.)          # clips circle the monitor
    air_=t<.8 or 2.45<t<4.5 or 4.6<t<7.5 or WL-.45<t<b24+.2 or b26<t<b27+.4 or b28-.1<t<b29+.05 or HT0<t<TLAND+.1 or b31+.2<t<b32+.35 or b35<t<b36+1.4;return int(clamp(math.ceil(m/(4. if m<18 else 3.2)),5 if air_ else 3,96))
def frame(n,smp=None,post=True):
    t=n/FPS;nf=n//2
    if b37-1e-6<=t<b40-1e-6:return master(2961+(n-round(b37*FPS))//2)[0]
    if t>=b40-1e-6:
        g=ending(t,endpic(n));q=t-b40;f=g.astype(np.float32);return np.clip(f+bloom(g,.40)+grain(n,.55*ss(q/.6))[...,None],0,255).astype(np.uint8)
    behind(t+.25/FPS,nf);k=smp or samples(n);_ac[:]=0
    for i in range(k):
        world(WS.c,t+(i+.5*(k>1))/k*.5/FPS if k>1 else t,nf);cv2.add(_ac,WS.a,_ac,dtype=cv2.CV_16U)
    f=cv2.cvtColor(_ac,cv2.COLOR_BGRA2BGR).astype(np.float32)*np.float32(1/k);q=1-ss(ramp(t,b36+1.5,b37-.12)) if post else 0.
    FX.c.clear(0);before(FX.c,t,nf);cv2.add(f,FX.a[...,:3],dst=f,dtype=cv2.CV_32F)
    for h,s0 in LK:
        x=t-h+.22
        if 0<x<.62:cv2.accumulate(cv2.resize(light('leaks').at(s0+x),(W,H),interpolation=cv2.INTER_LINEAR).astype(np.float32)*np.float32(.42*math.sin(math.pi*x/.62)),f)
    if q>0:
        g=bloom(np.minimum(f,255.),.42);cv2.accumulate(g*np.float32(q),f);cv2.multiply(f,VIG3 if q==1 else 1-(1-VIG3)*np.float32(q),dst=f);f+=cv2.merge([grain(n,.8*q)]*3)
    TS.c.clear(0);words(TS.c,t);a=TS.a;y=np.nonzero(a[...,3].max(1))[0]
    if len(y):s=slice(y[0],y[-1]+1);a=a[s].astype(np.float32);f[s]=f[s]*(1-a[...,3:]/255)+a[...,:3]
    return cv2.add(f,0,dtype=cv2.CV_8U)
def endpic(n):return master(int(clamp(3201+(n-round(b40*FPS))//2,3201,3212)))[1]          # the recap's own last picture, before its own end card starts
if __name__=='__main__':
    m,out,*a=sys.argv[1:]
    if m=='still':
        co,sc=int(a[0]),float(a[1]);I=[];t0=time.time()
        for q in a[2:]:
            try:f=frame(int(round(float(q)*FPS)),smp=None if sc>.6 else 2)
            except Exception:
                import traceback;L=traceback.format_exc().strip().split('\n');print(q,L[-1],[x.strip() for x in L if 'line' in x][-2:]);f=np.zeros((H,W,3),np.uint8)
            f=cv2.resize(f,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA);cv2.putText(f,f'{float(q):.2f}',(6,16),0,.5,(255,255,255),1,16);I.append(f)
        while len(I)%co:I.append(np.zeros_like(I[0]))
        cv2.imwrite(out,np.vstack([np.hstack(I[i:i+co]) for i in range(0,len(I),co)]),[1,90]);print('stills',len(I),round(time.time()-t0,1),'s')
    if m=='range':
        A,Z=int(a[0]),int(a[1]);sc=float(a[2]) if len(a)>2 else 1.;smp=int(a[3]) if len(a)>3 else None;st=int(a[4]) if len(a)>4 else 1;w,h=int(W*sc)//2*2,int(H*sc)//2*2
        en=['-c:v','libx264','-preset','veryfast','-crf','20'] if sc<1 else ['-c:v','libx264','-preset','medium','-crf','15','-profile:v','high','-level','4.2','-maxrate','45M','-bufsize','60M','-x264-params','keyint=60:scenecut=40']
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(FPS//st),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',*en,'-threads','2',out],stdin=subprocess.PIPE);t0=time.time()
        for n in range(A,Z,st):
            f=frame(n,smp);p.stdin.write((f if sc==1 else cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA)).tobytes())
            if n%60==0:print(n,round(time.time()-t0,1),flush=True)
        p.stdin.close();p.wait();print('DONE',A,Z,round(time.time()-t0,1),flush=True)
