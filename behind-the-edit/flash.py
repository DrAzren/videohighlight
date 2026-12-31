"""Flash check for light-sensitive viewers, after the general-flash rule of WCAG 2.3.1.  python3 flash.py FILM.mp4
A flash is a pair of opposite changes of 10 % or more in relative luminance, the darker side below 0.80, over a quarter of the picture.
More than three of them within one second are not allowed."""
import subprocess,sys,numpy as np
W,H,FPS=54,96,60
def luminance(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}:flags=area,format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,H,W,3).astype(np.float32)/255;a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);return a@np.float32([.2126,.7152,.0722])
def changes(L):          # moments at which a quarter of the picture turns brighter (1) or darker (-1)
    n=len(L);ext=L[0].copy();way=np.zeros((H,W),np.int8);up=np.zeros(n);down=np.zeros(n)
    for i in range(1,n):          # every cell has its own turning points
        x=L[i];rise=(x-ext>=.10)&(ext<.80);fall=(ext-x>=.10)&(x<.80);up[i]=(rise&(way!=1)).mean();down[i]=(fall&(way!=-1)).mean()
        ext=np.where(rise|fall,x,np.where(way==1,np.maximum(ext,x),np.where(way==-1,np.minimum(ext,x),ext)));way=np.where(rise,1,np.where(fall,-1,way)).astype(np.int8)
    out=[]
    for sign,a in((1,up),(-1,down)):          # what happens within five pictures belongs together
        s=np.convolve(a,np.ones(5),'same');i=0
        while i<n:
            j=i
            while j<n and s[j]>=.25:j+=1
            if j>i:out.append(((i+int(np.argmax(s[i:j])))/FPS,sign))
            i=max(j,i+1)
    return sorted(out)
def worst(ev):          # the second with the most flashes
    best=(0,0.)
    for t,_ in ev:
        c=0;last=0
        for u,s in ev:
            if t<=u<t+1 and s!=last:c+=1;last=s
        best=max(best,(c//2,-t))
    return best[0],-best[1]
if __name__=='__main__':
    ev=changes(luminance(sys.argv[1]));n,t=worst(ev);print(f'large changes {len(ev)}; most flashes in one second: {n} (at {t:.2f} s); allowed: 3');sys.exit(n>3)
