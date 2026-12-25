"""Contact sheet of the finished film: python qc.py film.mp4 out.jpg [step] [t0 t1] [cols]"""
import cv2,sys,numpy as np
f,o=sys.argv[1:3];st=float(sys.argv[3]) if len(sys.argv)>3 else 1;c=cv2.VideoCapture(f);D=c.get(7)/c.get(5);t0,t1=(float(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else (0,D);C=int(sys.argv[6]) if len(sys.argv)>6 else 16
T=np.arange(t0,min(t1,D-.05),st);w=1920//C;h=w*16//9;im=np.zeros((-(-len(T)//C)*(h+12),C*w,3),np.uint8);F=c.get(5);want={int(round(t*F)):k for k,t in enumerate(T)};n=int(t0*F);c.set(1,n)
while n<=max(want):
    if n in want:
        ok,x=c.read()
        if not ok:break
        k=want[n];a,b=k%C*w,k//C*(h+12);im[b+11:b+11+h,a:a+w-2]=cv2.resize(x,(w-2,h),interpolation=cv2.INTER_AREA);cv2.putText(im,f'{T[k]:.2f}',(a+2,b+9),0,.36,(120,220,255),1)
    elif not c.grab():break
    n+=1
cv2.imwrite(o,im,[1,88])
