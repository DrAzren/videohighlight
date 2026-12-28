"""Cuts, reframes, converts HDR and grades every shot in edl.py into work/shots/<id>.mp4 (30 or 60 fps intermediates)."""
import sys,os,glob,json,subprocess,hashlib,concurrent.futures as cf
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import edl
WK=os.path.join(HERE,'..','work');OUT=os.path.join(WK,'shots');os.makedirs(OUT,exist_ok=True)
G=os.path.join(HERE,'grade');TAIL=1.0
P={}
def path(src):
    if isinstance(src,int):return [f for f in glob.glob(f'{WK}/src/gp/{src:03d}_*') if f.endswith(('.mp4','.jpg'))][0]
    return os.path.join(WK,src)
def probe(f):
    if f not in P:
        j=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_format','-of','json',f],capture_output=True,text=True).stdout)
        v=j['streams'][0];w,h=v['width'],v['height']
        rot=[abs(int(x.get('rotation',0))) for x in v.get('side_data_list',[]) if 'rotation' in x]
        if rot and rot[0] in(90,270):w,h=h,w
        n,d=map(int,v['avg_frame_rate'].split('/'));P[f]=dict(w=w,h=h,fps=n/max(d,1),tr=v.get('color_transfer','bt709'),dur=float(j['format']['duration']))
    return P[f]
def items():
    for s in edl.S:
        if s['src'] in(None,'black'):continue
        yield dict(s,w=edl.W,h=edl.H,out=s['id'])
    for k,(src,inp,cx,cy,zb) in enumerate(edl.WALL['tiles']):
        yield dict(id=f'w{k:02d}',out=f'w{k:02d}',src=src,inp=inp,sp=1.0,cx=cx,cy=cy,zb=zb,w=352,h=376,t0=0,t1=3.4,z=(1,1))
    for q,sp in enumerate(edl.SPLIT):
        for k,(src,inp,cx,cy,zb,*v) in enumerate(sp['bands']):
            yield dict(id=f's{q}{k}',out=f's{q}{k}',src=src,inp=inp,sp=v[0] if v else 1.0,cx=cx,cy=cy,zb=zb,w=1080,h=636,t0=sp['t0'],t1=sp['t1'],z=(1,1),**({'sr':v[1]} if len(v)>1 else {}))
def card(f,o,y0,y1,top=None):
    # a framed still over its own blurred background, drawn at 2x so the push stays sharp
    from PIL import Image,ImageOps,ImageFilter,ImageEnhance
    im=ImageOps.exif_transpose(Image.open(f)).convert('RGB');bg=ImageOps.fit(im,(1080,1920)).filter(ImageFilter.GaussianBlur(60));bg=ImageEnhance.Brightness(bg).enhance(.28).resize((2160,3840))
    c=im.crop((0,int(im.height*y0),im.width,int(im.height*y1)));c=c.resize((1900,int(1900*c.height/c.width)),Image.LANCZOS);x,y=130,(1330-c.height//2+185 if top is None else top*2)
    sh=Image.new('L',bg.size,0);sh.paste(190,(x,y+30,x+c.width,y+c.height+50));bg.paste((0,0,0),mask=sh.filter(ImageFilter.GaussianBlur(50)));bg.paste(ImageEnhance.Brightness(c).enhance(.93),(x,y));bg.save(o,quality=95)
def layers(f,o,cx,sc):
    # people cut out over their own backdrop, which is filled in behind them and thrown out of focus (the printing on it goes too, so no date shows)
    import cv2
    from PIL import Image
    from rembg import new_session,remove
    im=Image.open(f).convert('RGB');m=np.asarray(remove(im,session=new_session('u2net_human_seg'),only_mask=True,post_process_mask=True)).astype(np.float32)/255
    a=np.asarray(im)[...,::-1].astype(np.float32);k=1-cv2.dilate(((m>.05)|(a.mean(2)<118)).astype(np.float32),np.ones((31,31)));B=lambda x,q:cv2.GaussianBlur(x,(0,0),q)
    n_=lambda q:B(a*k[...,None],q)/np.maximum(B(k,q),1e-4)[...,None]
    bg=n_(260)
    for q in(110,45):w=np.clip(B(k,q)*1.6-.35,0,1)[...,None];bg=bg*(1-w)+n_(q)*w          # soft focus, filled in behind the people
    H,W=a.shape[:2];q=2200/H;bg=cv2.resize(bg,None,fx=q,fy=q);x=int(cx*q-620);bg=bg[:,x:x+1240]
    y_,x_=np.mgrid[0:2200,0:1240].astype(np.float32);r=np.sqrt(((x_-620)/820)**2+((y_-980)/1250)**2);v=np.clip(1.0-.60*r**1.8,.20,1)[...,None];bg=bg*v**np.float32([1.35,1.22,1.0])*np.float32([.80,.86,.93])
    M=np.float32([[sc,0,540-cx*sc],[0,sc,1920-H*sc]]);fg=cv2.warpAffine(a,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);al=cv2.warpAffine(cv2.GaussianBlur(cv2.erode(m,np.ones((7,7))),(0,0),1.3),M,(1080,1920),flags=cv2.INTER_LINEAR)
    for n,i in(('bg',bg),('fg',fg)):
        t=f'{o}_{n}.png';cv2.imwrite(t,np.clip(i,0,255).astype(np.uint8));subprocess.run(['ffmpeg','-v','error','-y','-i',t,'-vf',f'format=gbrp,lut3d={G}/look.cube:interp=tetrahedral,format=rgb24',f'{o}_{n}2.png'],check=True)
    i=cv2.imread(f'{o}_fg2.png');cv2.imwrite(f'{o}_fg.png',np.dstack([i,(np.clip(al,0,1)*255).astype(np.uint8)]));os.replace(f'{o}_bg2.png',f'{o}_bg.png');os.remove(f'{o}_fg2.png')
def wipe(f,o,t,n,box):
    # takes a printed line of dark blue text off a bright screen: only the letters change (they take the clean screen dy px above them), never a person in front of it
    import cv2
    p=probe(f);x,y,w,h,dy=box;R=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{t:.3f}','-t',f'{n:.3f}','-i',f,'-an','-vf','fps=30,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    T=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f"{p['w']}x{p['h']}",'-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv444p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','ultrafast','-qp','0','-g','15',o],stdin=subprocess.PIPE)
    K=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
    while 1:
        b=R.stdout.read(p['w']*p['h']*3)
        if len(b)<p['w']*p['h']*3:break
        a=np.frombuffer(b,np.uint8).reshape(p['h'],p['w'],3).copy();c=a[y:y+h,x:x+w].astype(np.float32);d=cv2.GaussianBlur(c,(0,0),1.0);L=d@np.float32([.07,.72,.21]);q=d[...,0]-d[...,2]
        man=cv2.morphologyEx(((L<188)&(q<16)).astype(np.uint8),cv2.MORPH_OPEN,K(9));_,l_,st,_=cv2.connectedComponentsWithStats(man);man=np.isin(l_,[k for k in range(1,len(st)) if st[k,4]>900])&(cv2.dilate((q>30).astype(np.uint8),K(3))==0);man=man.astype(np.uint8);txt=cv2.dilate(((L<178)&(q>20)&(man==0)).astype(np.uint8),K(9))
        al=(np.clip(cv2.GaussianBlur(txt.astype(np.float32),(0,0),1.4)*1.7,0,1)*(1-man))[...,None];a[y:y+h,x:x+w]=np.clip(a[y-dy:y-dy+h,x:x+w]*al+c*(1-al)+.5,0,255).astype(np.uint8);T.stdin.write(a.tobytes())
    T.stdin.close();T.wait()
def make(s):
    f=path(s['src']);o=f"{OUT}/{s['out']}.mp4"
    if s.get('poster'):return s['id'],'poster'
    if s.get('layers'):layers(f,f"{OUT}/{s['out']}",*s['layers']);return s['id'],'layers'
    if s.get('card'):card(f,f"{OUT}/{s['out']}.jpg",*s['card']);return s['id'],'card'
    key=hashlib.md5(json.dumps({k:s.get(k) for k in('src','inp','sp','cx','cy','zb','w','h','g','mi','blur','still')}|({'sr':s['sr']} if s.get('sr') else {})|({'wipe':s['wipe']} if s.get('wipe') else {})|({'even':1} if s.get('even') else {})|{'d':round(s['t1']-s['t0'],3)},sort_keys=True).encode()+open(f'{G}/look.cube','rb').read(20000)).hexdigest()
    if os.path.exists(o) and os.path.exists(o+'.key') and open(o+'.key').read()==key:return s['id'],'cached'
    if s.get('still'):
        from PIL import Image,ImageOps
        im=ImageOps.exif_transpose(Image.open(f)).convert('RGB');pw,ph=im.size;p=dict(w=pw,h=ph,fps=60,tr='bt709',dur=99)
        src=['-loop','1','-framerate','60','-t','0.1','-i',f];n=0.1
    else:
        p=probe(f);n=min((s['t1']-s['t0'])*s['sp']+(.4 if s.get('sr') else TAIL)*max(s['sp'],.6),p['dur']-s['inp']-.02);src=['-ss',f"{s['inp']:.3f}",'-t',f'{n:.3f}','-i',f]
        if s.get('wipe'):f2=f"{OUT}/{s['out']}_wipe.mp4";wipe(f,f2,s['inp'],n,s['wipe']);f=f2;s=dict(s,inp=0.0);src=['-t',f'{n:.3f}','-i',f];p=probe(f)
    ar=s['w']/s['h'];cw=min(p['w'],p['h']*ar)/s['zb'];ch=cw/ar
    x=min(max(s['cx']*p['w']-cw/2,0),p['w']-cw);y=min(max(s['cy']*p['h']-ch/2,0),p['h']-ch)
    crop=f"crop={int(cw)//2*2}:{int(ch)//2*2}:{int(x)//2*2}:{int(y)//2*2}"
    conv={'smpte2084':f',scale=in_color_matrix=bt2020:in_range=tv,format=gbrp10le,lut3d={G}/pq.cube:interp=tetrahedral',
          'arib-std-b67':f',scale=in_color_matrix=bt2020:in_range=tv,format=gbrp10le,lut3d={G}/hlg.cube:interp=tetrahedral'}.get(p['tr'],',format=gbrp')
    # gentle auto exposure and white balance so shots from many phones sit together
    A=[]
    for q in(.1,.5,.9):
        a=list(src)
        if not s.get('still'):a=['-ss',f"{s['inp']+n*q:.3f}",'-i',f]
        r=subprocess.run(['ffmpeg','-v','error',*a,'-frames:v','1','-vf',f'{crop},scale=96:{int(96/ar)//2*2}{conv},format=rgb24','-f','rawvideo','-'],capture_output=True).stdout
        if r:A.append(np.frombuffer(r,np.uint8).reshape(-1,3)/255)
    a=np.concatenate(A);L=a@[.2126,.7152,.0722];m=np.exp(np.log(L+.02).mean());hi=np.percentile(L,97)
    gam=np.clip((np.log(.34)/np.log(max(m,.03)))**.55,.80,1.18) if not s.get('still') else 1
    g=s.get('g',1.0)*float(np.clip((.90/max(hi,.3))**.5,.88,1.18) if not s.get('still') else 1)
    avg=a[(L>.08)&(L<.92)].mean(0);wb=np.clip((avg.mean()/avg)**.22,.94,1.06);wb=wb/(wb@[.2126,.7152,.0722]) if not s.get('still') else np.ones(3)
    e=1/gam if False else gam
    lut=lambda c:f"clip(65535*pow(min(val/65535*{g*c:.4f}\\,1)\\,{e:.4f})\\,0\\,65535)"
    adj=f",format=gbrp16le,lutrgb=r='{lut(wb[0])}':g='{lut(wb[1])}':b='{lut(wb[2])}',lut3d={G}/look.cube:interp=tetrahedral"
    rate='fps=30' if p['fps']<45 or s['sp']>=.97 else 'fps=60'          # 30 fps sources are flow-interpolated in render.py when slowed
    if s.get('even'):rate='setpts=N/(60*TB),fps=60'          # with sp=.5: every recorded frame is shown exactly once, so uneven phone timing leaves no hitch
    blur=f",gblur=sigma={s['blur']}" if s.get('blur') else ''
    vf=f"{rate},{crop}{conv}{',scale=%d:%d:flags=lanczos'%(s['w'],s['h'])}{adj}{blur},format=yuv420p,setsar=1"
    if s.get('sr'):
        import enhance as E,cv2
        iw=s['sr'];ih=int(iw/ar)//2*2;v2=vf.replace(f"scale={s['w']}:{s['h']}:flags=lanczos",f'scale={iw}:{ih}:flags=area').replace('format=yuv420p','format=bgr24')
        R=subprocess.Popen(['ffmpeg','-v','error',*src,'-an','-vf',v2,'-f','rawvideo','-'],stdout=subprocess.PIPE);T=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f"{s['w']}x{s['h']}",'-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','9','-g','30',o],stdin=subprocess.PIPE);k=0
        while 1:
            b=R.stdout.read(iw*ih*3)
            if len(b)<iw*ih*3:break
            a=np.frombuffer(b,np.uint8).reshape(ih,iw,3);z=(s['w'],s['h']);u=cv2.addWeighted(cv2.resize(E.up(a),z,interpolation=cv2.INTER_AREA),.75,cv2.resize(a,z,interpolation=cv2.INTER_CUBIC),.25,0);T.stdin.write(u.tobytes());k+=1
        T.stdin.close();T.wait();open(o+'.key','w').write(key);return s['id'],f'enhanced {k} frames'
    r=subprocess.run(['ffmpeg','-v','error','-y','-threads','2',*src,'-an','-vf',vf,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','9','-g','30',o],capture_output=True,text=True)
    if r.returncode:return s['id'],'FAIL '+r.stderr[-300:]
    open(o+'.key','w').write(key);return s['id'],f"ok mean {m:.2f} gam {gam:.2f} gain {g:.2f}"
if __name__=='__main__':
    want=set(sys.argv[1:]);J=[i for i in items() if not want or i['id'] in want]
    J.sort(key=lambda s:-(s['t1']-s['t0'])*s['sp'])
    with cf.ThreadPoolExecutor(4) as ex:
        for r in ex.map(make,J):print(*r,flush=True)
    print('PREP DONE')
