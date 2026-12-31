"""Cover picture for the recap (1080x1920): one real photograph, graded and enlarged locally, with the film's own title above him.
usage: build.py NAME ALBUM_NO CX TOP SCALE HEAD FX FY   (CX, TOP: his centre and the top of his head in photo pixels; HEAD: where that top sits on the cover; FX, FY: his face)"""
import os,sys,asyncio,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(HERE,'..','recap'));import extras as X
OUT=os.path.join(HERE,'..','work','thumb');os.makedirs(OUT,exist_ok=True);W,H=1080,1920
def picture(no,cx,top,k,head):
    a=X.rd(no);w,h=W/k,H/k;x0,y0=cx-w/2,top-head/k;m=12;a=cv2.copyMakeBorder(a,m,m,m,m,cv2.BORDER_REFLECT)
    x,y=int(np.floor(x0)),int(np.floor(y0));assert min(x,y)>=0 and x+w+m<a.shape[1] and y+h+m<a.shape[0],(x0,y0,w,h,a.shape)
    c=a[y:y+int(h)+2*m,x:x+int(w)+2*m];u=X.enh(c,keep=.3,dn=.6);s=k/4                  # 4x locally, then down to the size needed
    M=np.float32([[s,0,-(m+x0-x)*k],[0,s,-(m+y0-y)*k]]);u=cv2.GaussianBlur(u,(0,0),max(.01,.36/s-.36)) if s<1 else u
    return cv2.warpAffine(u,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def grade(p):
    f=p.astype(np.float32)/255;y=f@np.float32([.0722,.7152,.2126]);L=y[...,None]
    f=L+(f-L)*.86                                                                       # the stage light is very blue: calmer colour, natural skin
    f*=np.float32([.94,1.,1.07]);f=np.clip(f,0,1);f=f**.93;s=f*f*(3-2*f);f=f*.62+s*.38   # warmer, gently more contrast
    return np.clip(f,0,1)
def lift(g,c,r,a=.16):
    """A little more light on the face (soft oval, no change to its shape)."""
    y,x=np.mgrid[0:H,0:W].astype(np.float32);d=((x-c[0])/r[0])**2+((y-c[1])/r[1])**2;return np.clip(g*(1+a*np.exp(-d*1.1)[...,None]*(1-g*.55)),0,1)
def grain(g,s=1.9):n=cv2.GaussianBlur(np.random.default_rng(26).normal(0,1,(H,W)).astype(np.float32),(0,0),.62);return np.clip(g+(n/n.std()*s/255)[...,None]*(.55+.45*(1-g)),0,1)
if __name__=='__main__':
    n,no,cx,top,k,head=sys.argv[1],int(sys.argv[2]),*map(float,sys.argv[3:7]);p=picture(no,cx,top,k,head);cv2.imwrite(f'{OUT}/{n}_photo.png',p);g=grain(lift(grade(p),(W/2+(float(sys.argv[7])-cx)*k,head+(float(sys.argv[8])-top)*k),(62*k,80*k)));cv2.imwrite(f'{OUT}/{n}_bg.png',np.clip(g*255+.5,0,255).astype(np.uint8));print(n,p.shape)
