"""Builds the prepared stills in work/src/ex/ (run before prep.py).
couple: the photo with its real backdrop, continued above the frame edge from the event video; only the printed date line is painted out.
gift, royal, shiha, poster: cropped and enhanced locally (enhance.py), with part of the original kept.
nissa: the clinic team photo, turned upright and centred.
kurta: a photo with a fellow speaker, as a slow push-in with real depth."""
import os,sys,glob,subprocess
import numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);WK=os.path.join(HERE,'..','work');X=f'{WK}/src/ex';os.makedirs(X,exist_ok=True)
def rd(k):
    from PIL import Image,ImageOps;import pillow_heif;pillow_heif.register_heif_opener()
    f=[f for f in glob.glob(f'{WK}/src/gp/{k:03d}_*') if not f.endswith('.mp4')][0];return np.asarray(ImageOps.exif_transpose(Image.open(f)).convert('RGB'))[...,::-1].copy()
def enh(a,keep=.3,dn=.5,out=None):
    import enhance as E
    u=E.up(a,dn).astype(np.float32);b=cv2.resize(a,(u.shape[1],u.shape[0]),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);u=u*(1-keep)+b*keep
    if out:u=cv2.resize(u,out,interpolation=cv2.INTER_AREA)
    return np.clip(u,0,255).astype(np.uint8)
def people(a):
    from rembg import new_session,remove;from PIL import Image
    return np.asarray(remove(Image.fromarray(a[...,::-1]),session=new_session('u2net_human_seg'),only_mask=True,post_process_mask=True)).astype(np.float32)/255
def couple():
    a=rd(162);h,w=a.shape[:2];cx,cw=1130,944;T=int(round(cw*16/9))-h        # T rows of backdrop to add above the photo
    m=people(a);near=cv2.dilate((m>.05).astype(np.uint8),np.ones((9,9)))
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
    # the date line runs slightly uphill: refill that strip beside them from the clean board just above and below it
    X_=np.arange(w,dtype=np.float32);t=504-.0146*(X_-625);yy=np.arange(h,dtype=np.float32)[:,None];ok=((g>135)&(m<.04)).astype(np.float32)          # board pixels only
    def S(d):
        i=[np.clip((t+d+j).astype(int),0,h-1) for j in range(-4,5)];c=np.arange(w);q=np.stack([ok[j,c] for j in i])[...,None];v=np.stack([a[j,c].astype(np.float32) for j in i]);B=lambda x:cv2.GaussianBlur(x[None],(0,0),16)[0]
        return B((v*q).sum(0))/np.maximum(B(np.repeat(q.sum(0),3,1)),1e-3)
    k=np.clip((yy-t)/54,0,1)[...,None];fill=S(-7)[None]*(1-k)+S(60)[None]*k+np.random.default_rng(2).normal(0,1.5,(h,w,1))
    al=(np.clip(yy-t+1,0,1)*np.clip(t+55-yy,0,1))[...,None]*cv2.GaussianBlur((m<.62).astype(np.float32),(0,0),.8)[...,None];a=np.clip(a*(1-al)+fill*al,0,255).astype(np.uint8)
    # real backdrop above the frame: register the event video on the printing, then match its colour to the photo
    v=[]
    for t in(0.1,2.3,3.2):
        r=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',glob.glob(f'{WK}/src/gp/155_*')[0],'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;f=np.frombuffer(r,np.uint8).reshape(-1,1080,3)
        s=cv2.SIFT_create(6000);f2=cv2.resize(f,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);k1,d1=s.detectAndCompute(cv2.cvtColor(f2,cv2.COLOR_BGR2GRAY),None);k2,d2=s.detectAndCompute(g,(1-near)*255)
        M=[p for p,q in cv2.BFMatcher().knnMatch(d1,d2,k=2) if p.distance<.75*q.distance];
        if len(M)<12:continue
        P=np.float32([k1[p.queryIdx].pt for p in M]);Q=np.float32([k2[p.trainIdx].pt for p in M]);H,i=cv2.findHomography(P,Q+np.float32([0,T]),cv2.RANSAC,4);v.append((int(i.sum()),t,H,f2))
    n,t,H,f2=max(v,key=lambda x:x[0]);print('couple: inliers',n,'video time',t)
    C=np.zeros((h+T,w,3),np.float32);C[T:]=a;top=cv2.warpPerspective(f2,H,(w,h+T),flags=cv2.INTER_CUBIC).astype(np.float32)
    band=slice(T+4,T+60);fr=(1-near[4:60]).astype(bool);gain=np.median(a[4:60][fr],0)/np.median(top[band][fr],0);top*=gain
    # keep the crest and the board; above the board's top edge carry its own yellow upward
    edge=190;src=top[edge:edge+26].mean(0);src=cv2.GaussianBlur(src[None],(0,0),60)[0]
    fill=np.repeat(src[None],edge+30,0);y=np.arange(edge+30)[:,None,None];w0=np.clip((y-edge)/30,0,1);top[:edge+30]=fill*(1-w0)+top[:edge+30]*w0
    top+=np.random.default_rng(1).normal(0,2.2,top.shape[:2])[...,None]
    seam=44;y=np.arange(seam)[:,None,None]/seam;u=1-near[:seam,:,None].astype(np.float32)
    C[:T]=top[:T];C[T:T+seam]=C[T:T+seam]*(1-(1-y)*u)+top[T:T+seam]*(1-y)*u
    o=C[:,cx-cw//2:cx+cw//2];cv2.imwrite(f'{X}/couple.png',np.clip(o,0,255).astype(np.uint8));print('couple',o.shape)
def gift():
    a=rd(165)[:,560:1180];cv2.imwrite(f'{X}/gift_side.png',enh(a,.25,out=(a.shape[1]*3,a.shape[0]*3)))
    a=rd(169)[:,700:1545];cv2.imwrite(f'{X}/gift_front.png',enh(a,.35,out=(a.shape[1]*2,a.shape[0]*2)))
def royal():a=rd(171)[:,640:1560];cv2.imwrite(f'{X}/royal.png',enh(a,.35,out=(a.shape[1]*2,a.shape[0]*2)))
def shiha():
    """The whole picture down to the app's caption, with both books uncut. Only the app's own buttons over the right edge are painted out."""
    a=rd(45);h,w=a.shape[:2];q=lambda x,y:(780+x/3,560+y/3);M=np.zeros((h,w),np.uint8);S=16
    disc=lambda c,r:cv2.circle(M,(int(c[0]*S),int(c[1]*S)),int(r*S),255,-1,cv2.LINE_AA,4)
    disc(q(662,475),64);disc(q(660,638),32);cv2.rectangle(M,(957,838),(1046,964),255,-1)
    f=a.astype(np.float32);k=((cv2.dilate(M,np.ones((9,9)))==0)&(a.max(2)<70)).astype(np.float32);k[:,:955]=0;k[:600]=0;k[995:]=0;B=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
    d=B(f*k[...,None],36)/np.maximum(B(k,36),1e-6)[...,None]                       # the dark cupboard behind the buttons
    hand=np.zeros((h,w),np.float32);cv2.fillPoly(hand,[np.int32([[int(x*S),int(y*S)] for x,y in(q(*c) for c in((520,318),(548,356),(570,410),(583,470),(586,530),(578,590),(560,650),(455,650),(455,318)))])],1,cv2.LINE_AA,4)
    skin=np.zeros_like(f);rows=range(655,785);edge=np.array([max(np.argmax(M[y,900:]>0)+900,930) for y in rows]);L=np.stack([f[y,e-10:e-3].mean(0) for y,e in zip(rows,edge)]);L=cv2.GaussianBlur(L[:,None],(1,13),3)[:,0]
    for i,y in enumerate(rows):
        r=max(np.flatnonzero(hand[y]>.5).max() if (hand[y]>.5).any() else edge[i],edge[i]+1);t=np.clip((np.arange(w)-edge[i])/(r-edge[i]),0,1);skin[y]=L[i][None]*(1-.42*t[:,None]**2.2)
    g=B(hand,.9)[...,None];n=d*(1-g)+skin*g;m=B((M>0).astype(np.float32),.8)[...,None];a=np.clip(f*(1-m)+n*m,0,255).astype(np.uint8)[:990]
    cv2.imwrite(f'{X}/shiha.png',enh(a,.25,out=(w*2,990*2)))
def reader():a=rd(292);cv2.imwrite(f'{X}/reader.png',a)
def poster():a=rd(245)[:1229];cv2.imwrite(f'{X}/poster.png',enh(a,.15,dn=1.0))         # the strip with the date is cut off
def nissa():
    """The clinic team at their booth: turned upright (the phone was tilted five degrees) and cropped so the booth and the five people sit in the middle."""
    a=rd(303);H,W=a.shape[:2];r=cv2.warpAffine(a,cv2.getRotationMatrix2D((W/2,H/2),-4.95,1.0),(W,H),flags=cv2.INTER_CUBIC);k=W/700;w=604*k;h=w*16/9;x=346*k-w/2;y=1199*k-h
    cv2.imwrite(f'{X}/nissa.png',cv2.resize(r[int(y):int(y+h),int(x):int(x+w)],(1620,2880),interpolation=cv2.INTER_AREA))
def kurta():
    """With a fellow speaker, both in kurta: a slow push-in with real depth. The two men, and the ground towards their feet, travel slightly more
    than the car park behind them; everyone keeps one constant depth, so nobody is stretched."""
    a=rd(181);h,w=a.shape[:2];k=h*9/16;x=int(.489*w-k/2);W,H=1296,2304;a=cv2.resize(a[:,x:int(x+k)],(W,H),interpolation=cv2.INTER_AREA);s=W/1080
    D=cv2.morphologyEx((people(a)>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25),np.uint8));D=cv2.GaussianBlur(cv2.dilate(D,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(181,181))).astype(np.float32),(0,0),48)          # the change of depth falls on the background, outside every outline, and is wide enough to keep its straight lines straight
    yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);cx,cy=540.,600.;d=np.maximum(cv2.resize(D,(1080,1920)),np.clip((yy/1920-.46)/.5,0,1));N=126
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv444p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-qp','4',f'{X}/kurta.mp4'],stdin=subprocess.PIPE)
    for n in range(N):
        p=n/101;z=1.015+.042*p+.013*p*d;q=8*(p-.5);mx=(cx+(xx-cx)/z-q*(.3+.7*d))*s;my=(cy+(yy-cy)/z)*s
        e.stdin.write(cv2.remap(a,mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).tobytes())
    e.stdin.close();e.wait();return D
def books():
    for n,k,cx,cw in(('fuad',282,.485,1440),('iddin',252,.517,3213),('keanu',259,.475,3213),('fikry',283,.405,1440)):
        a=rd(k);h,w=a.shape[:2];x=int(min(max(cx*w-cw/2,0),w-cw));cv2.imwrite(f'{X}/book_{n}.png',cv2.resize(a[:,x:x+cw],(1296,2304),interpolation=cv2.INTER_AREA if cw>1500 else cv2.INTER_LANCZOS4))
if __name__=='__main__':
    what=sys.argv[1:] or ['couple','gift','royal','shiha','reader','poster','nissa','kurta','books']
    for k in what:globals()[k]();print(k,'ok',flush=True)
