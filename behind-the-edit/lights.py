"""Prepares the generated light clips (work/bte/hf/*.mp4) for the film: true black, 60 pictures a second, packed for fast reading.
  python lights.py NAME [WIDTH]          the clips hold only abstract light; nothing of the recap goes into them"""
import os,sys,json,subprocess
import numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));D=os.path.join(HERE,'..','work','bte','hf');cv2.setNumThreads(1)
def main(name,w=540,floor=5.):
    f=os.path.join(D,name+'.mp4');h=w*16//9;fps=eval(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip())
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',f,'-vf',f'scale={w}:{h}:flags=area,format=gbrpf32le,format=bgr48le','-f','rawvideo','-'],stdout=subprocess.PIPE);S=[]
    lut=np.clip((np.arange(65536)/257.-floor)*255/(255-floor),0,255).astype(np.float32)
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);gy,gx=np.mgrid[0:h,0:w].astype(np.float32);ix={};o=0;k=0;i=0;A=None;out=open(os.path.join(D,name+'.bin'),'wb')
    rd=lambda:(lambda b:lut[np.frombuffer(b,np.uint16)].reshape(h,w,3) if len(b)==w*h*6 else None)(p.stdout.read(w*h*6))
    gr=lambda a:cv2.resize(cv2.cvtColor(np.sqrt(a/255)*255,cv2.COLOR_BGR2GRAY),(360,640),interpolation=cv2.INTER_AREA).astype(np.uint8)
    def put(a):
        nonlocal o,k
        b=cv2.imencode('.jpg',np.clip(a+.5,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,91,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111])[1].tobytes();out.write(b);ix[str(k)]=[o,len(b)];o+=len(b);k+=1
    A=rd();ga=gr(A)
    while (B:=rd()) is not None:
        gb=gr(B);F=None
        while k*fps/60<i+1-1e-6:
            q=k*fps/60-i
            if q<1e-3:put(A);continue
            if F is None:F=cv2.resize(dis.calc(ga,gb,None),(w,h),interpolation=cv2.INTER_LINEAR)*(w/360.)
            a=cv2.remap(A,gx-q*F[...,0],gy-q*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);b=cv2.remap(B,gx+(1-q)*F[...,0],gy+(1-q)*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);put(a*(1-q)+b*q)
        A,ga=B,gb;i+=1
    put(A);out.close();json.dump(ix,open(os.path.join(D,name+'.json'),'w'));print(name,f'{w}x{h}',k,'frames',round(o/1e6,1),'MB',flush=True)
main(sys.argv[1],*(int(x) for x in sys.argv[2:]))
