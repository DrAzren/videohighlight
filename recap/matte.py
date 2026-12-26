"""a1_walk only: removes the old burned-in caption from the reel and cuts out Dr Azren so "2026." sits behind him."""
import cv2,numpy as np,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));O=os.path.join(HERE,'..','work','shots')
from rembg import new_session,remove
ses=new_session('u2net_human_seg');c=cv2.VideoCapture(f'{O}/a1_walk.mp4');FR=round(c.get(5));H,W=1920,1080
import subprocess
pipe=lambda p,pf:subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',pf,'-s',f'{W}x{H}','-r',str(FR),'-i','-','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv420p',p],stdin=subprocess.PIPE)
# follow the hall screen with optical flow from frame 60, where the small date line is at x 220-344, y 341-359
G=[]
while True:
    ok,f=c.read()
    if not ok:break
    G.append(cv2.cvtColor(f[:700,:760],cv2.COLOR_BGR2GRAY))
c.set(0,0);REF=60;T0=np.float32([[220,341],[344,341],[344,359],[220,359]]);QUAD=[None]*len(G);QUAD[REF]=T0;roi=np.zeros_like(G[0]);roi[250:440,110:455]=255
for step in(1,-1):
    q=T0.copy();p=cv2.goodFeaturesToTrack(G[REF],160,.01,5,mask=roi);i=REF
    while 0<=i+step<len(G):
        n,ok,_=cv2.calcOpticalFlowPyrLK(G[i],G[i+step],p,None,winSize=(31,31),maxLevel=4);ok=ok[:,0]>0;M,inl=cv2.estimateAffinePartial2D(p[ok],n[ok],ransacReprojThreshold=2);i+=step
        q=cv2.transform(q[None],M)[0];QUAD[i]=q;p=n[ok][inl[:,0]>0]
        if len(p)<40:
            x0,yy0=q.min(0);r2=np.zeros_like(roi);r2[max(0,int(yy0)-90):int(yy0)+90,max(0,int(x0)-110):int(x0)+230]=255;p=cv2.goodFeaturesToTrack(G[i],160,.01,5,mask=r2)
print([q.mean(0).round().tolist() for q in QUAD[::60]])
MASK=not os.path.exists(f'{O}/a1_walk_m.mp4') or '--mask' in sys.argv      # the cut-out is slow: keep it unless asked
a=pipe(f'{O}/a1_walk_c.mp4','bgr24');m=pipe(f'{O}/a1_walk_m.mp4','gray') if MASK else None;k=0;last=None
y0,y1=int(.645*H),int(.81*H);K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))
g=np.interp(np.arange(H)/H,[.56,.72],[1,.38]).astype(np.float32)[:,None,None]
while True:
    ok,f=c.read()
    if not ok:break
    fm=np.zeros((700,760),np.float32);cv2.fillConvexPoly(fm,QUAD[k].round().astype(int),1);fm=cv2.GaussianBlur(cv2.dilate(fm,np.ones((5,9))),(0,0),2)[...,None]
    t_=f[:700,:760].astype(np.float32);f[:700,:760]=(t_*(1-fm)+cv2.GaussianBlur(t_,(0,0),11)*fm).astype(np.uint8)          # soften it (brief: no dates)
    r=f[y0:y1];gray=r.min(2);sat=r.max(2).astype(int)-gray;t=cv2.morphologyEx(gray,cv2.MORPH_TOPHAT,K)
    mk=((t>26)&(sat<75)).astype(np.uint8)*255;mk=cv2.dilate(mk,np.ones((7,7),np.uint8));f[y0:y1]=cv2.inpaint(r,mk,5,cv2.INPAINT_TELEA)
    if MASK:
        x=np.array(remove(cv2.cvtColor(cv2.resize(f,(540,960)),cv2.COLOR_BGR2RGB),session=ses,only_mask=True));x=cv2.resize(x,(W,H)).astype(np.float32)
        x[:, int(.66*W):]=0;last=x if last is None else .25*last+.75*x
    a.stdin.write((f*g).astype(np.uint8).tobytes())
    if MASK:m.stdin.write(np.clip((last-60)*1.7,0,255).astype(np.uint8).tobytes())
    k+=1
for p in filter(None,(a,m)):p.stdin.close();p.wait()
print('matte',k)
