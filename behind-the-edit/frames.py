"""Pulls pictures out of the finished recap for the animation. Reads only; everything is written under work/bte.
  python frames.py clean A B   every film frame A..B without titles or transitions, small (timeline, library and flying clips)
  python frames.py layers      the 15 wall tiles and the 6 split-screen bands, one by one
  python frames.py raw         the montage shots again, before the colour grade (for the before/after)
  python frames.py stage X A B monitor frames of one stage of the edit: cut (ungraded, hard cuts), trans (ungraded, with transitions), grade (graded, with transitions)
  python frames.py hall        the long hall recording that is cut on screen
  python frames.py scrub       the same recording, larger, for the preview at the line, and the level of its sound
  python frames.py film A B    monitor frames of the finished film itself"""
import os,sys,pickle,shutil,subprocess
import numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));RC=os.path.join(HERE,'..','recap');WK=os.path.join(HERE,'..','work');OUT=os.path.join(WK,'bte');RAW=os.path.join(OUT,'raw_shots');sys.path.insert(0,RC)
MASTER=os.path.join(WK,'out','Dr_Azren_2026_A_Year_of_Impact_v13.mp4')
jpg=lambda f,q=90:cv2.imencode('.jpg',f,[cv2.IMWRITE_JPEG_QUALITY,q])[1].tobytes()
def save(n,d):
    with open(os.path.join(OUT,n+'.pkl'),'wb') as f:pickle.dump(d,f,4)
    print(n,len(d),'frames',round(sum(map(len,d.values()))/1e6,1),'MB')
def main():
    m,*a=sys.argv[1:]
    if m=='clean':
        import render as R;x,z=int(a[0]),int(a[1]);d={}
        for n in range(x,z):
            t=n/30;s=[s for s in R.S if s['t0']-1e-6<=t<s['t1']-1e-6]
            if not s or s[0]['src']=='black':d[n]=jpg(np.zeros((480,270,3),np.uint8));continue
            d[n]=jpg(cv2.resize(np.asarray(R.body(s[0],t),np.uint8),(270,480),interpolation=cv2.INTER_AREA))
        save(f'clean_{x:04d}',d)
    if m=='layers':
        import render as R;d={}
        for k in range(15):
            for q in range(80):d[f'w{k:02d}',q]=jpg(cv2.resize(R.panel(f'w{k:02d}',q/30,352,376),(264,282),interpolation=cv2.INTER_AREA))
        for q in range(2):
            for k in range(3):
                b=(R.edl.SPLIT[q]['bands'][k]+(1.0,))[5]
                for n in range(80):d[f's{q}{k}',n]=jpg(cv2.resize(R.panel(f's{q}{k}',n/30*b,1080,636,b<1),(480,283),interpolation=cv2.INTER_AREA))
        save('layers',d)
    if m=='raw':
        import prep as P;os.makedirs(RAW,exist_ok=True);g=os.path.join(OUT,'nograde');os.makedirs(g,exist_ok=True)
        for n in('hlg.cube','pq.cube'):shutil.copy(os.path.join(P.G,n),g)
        with open(os.path.join(g,'look.cube'),'w') as f:
            f.write('LUT_3D_SIZE 2\n');[f.write(f'{r} {q} {b}\n') for b in(0,1) for q in(0,1) for r in(0,1)]
        P.OUT=RAW;P.G=g;part=int(a[0]);J=[{k:v for k,v in i.items() if k!='sr'} for i in P.items() if i['id'].startswith('a5_')][part::4]          # a small monitor picture needs no upscaling
        for i in J:print(*P.make(i),flush=True)
    if m=='stage':
        import render as R;w=a[0];x,z=int(a[1]),int(a[2]);d={}
        if w!='grade':R.SH=RAW
        if w=='cut':
            for s in R.S:s['tr']=('cut',0)
        for n in range(x,z):
            f=R.frame(n) if w!='cut' else np.asarray(R.frame(n))
            d[n]=jpg(cv2.resize(np.clip(f,0,255).astype(np.uint8),(720,1280),interpolation=cv2.INTER_AREA),92)
        save(f'{w}_{x:04d}',d)
    if m=='sweep':          # the twelve moments the monitor shows while the playhead crosses the finished film
        import film as F;N=sorted({int(F.sweep_T(F.b32+k/120)*30) for k in range(int((F.b35-F.b32)*120)+2)});d={};runs=[]
        for n in N:
            if runs and n-runs[-1][1]<=2:runs[-1][1]=n
            else:runs.append([n,n])
        for x,z in runs:
            p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{x/30-.004:.4f}','-i',MASTER,'-frames:v',str(z-x+1),'-vf','scale=720:1280:flags=area:in_color_matrix=bt709,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
            for n in range(x,z+1):d[n]=jpg(np.frombuffer(p.stdout.read(720*1280*3),np.uint8).reshape(1280,720,3),92)
        save('sweep',d)
    if m=='hall':          # the long royal-forum recording that is cut on screen: every 1/15 s, whole picture
        import prep as P;f=P.path(158);q=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-an','-vf',f'fps=15,scale=270:480:flags=area,format=gbrp16le,lut3d={P.G}/look.cube:interp=tetrahedral,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE);d={};n=0
        while len(b:=q.stdout.read(270*480*3))==270*480*3:d[n]=jpg(np.frombuffer(b,np.uint8).reshape(480,270,3));n+=1
        save('hall',d)
    if m=='scrub':          # the same recording, larger, for the little preview that follows the line while it is cut, and the level of its own sound 120 times a second
        import prep as P;f=P.path(158);a_,z_=120,408;p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-an','-vf',f'fps=15,select=between(n\\,{a_}\\,{z_}),scale=540:960:flags=area,format=gbrp16le,lut3d={P.G}/look.cube:interp=tetrahedral,format=bgr24','-fps_mode','passthrough','-f','rawvideo','-'],stdout=subprocess.PIPE);d={}
        for n in range(a_,z_+1):
            b=p.stdout.read(540*960*3)
            if len(b)<540*960*3:break
            d[n]=jpg(np.frombuffer(b,np.uint8).reshape(960,540,3),88)
        save('scrub',d);x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','24000','-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,np.float32);n=len(x)//200;e=np.sqrt((x[:n*200].reshape(n,200)**2).mean(1));e=np.clip(e/np.percentile(e,99.5),0,1.15);np.save(os.path.join(OUT,'hallsnd.npy'),e.astype(np.float32));print('sound',n/120,'s')
    if m=='film':
        x,z=int(a[0]),int(a[1]);p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{x/30-.004:.4f}','-i',MASTER,'-frames:v',str(z-x),'-vf','scale=720:1280:flags=area:in_color_matrix=bt709,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE);d={}
        for n in range(x,z):d[n]=jpg(np.frombuffer(p.stdout.read(720*1280*3),np.uint8).reshape(1280,720,3),92)
        save(f'film_{x:04d}',d)
main()
