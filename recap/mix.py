"""Sound: score, his own voice, real applause, and sparse effects. Writes work/mix.wav (48 kHz stereo)."""
import os,sys,glob,subprocess
import numpy as np,scipy.signal as sg
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import edl
from edl import b,DUR
SR=48000;N=int(DUR*SR);WK=os.path.join(HERE,'..','work');A=os.path.join(HERE,'audio')
def load(f,ss=0,t=None):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
db=lambda x:10**(x/20)
def fade(x,i=.01,o=.05):
    x=x.copy();a,z=int(i*SR),int(o*SR)
    if a:x[:a]*=np.linspace(0,1,a)[:,None]
    if z:x[-z:]*=np.linspace(1,0,z)[:,None]**1.5
    return x
def flt(x,f,kind,o=2):return sg.sosfilt(sg.butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
def norm(x,p=-1):return x/np.abs(x).max()*db(p)
def lvl(x,r):                                    # set loudness of the active part, dBFS rms
    e=np.sqrt(sg.fftconvolve((x**2).mean(1),np.ones(2400)/2400,'same').clip(0));return x*db(r)/np.sqrt((e[e>e.max()*.12]**2).mean())
rng=np.random.default_rng(3);ir=rng.normal(0,1,(int(2.4*SR),2))*np.exp(-np.arange(int(2.4*SR))/SR*3.1)[:,None];ir=flt(flt(ir,5200,'lp'),180,'hp');ir/=np.sqrt((ir**2).sum(0))
def hall(x,w):
    y=np.zeros((len(x)+len(ir),2));y[:len(x)]=x
    for c in(0,1):q=sg.fftconvolve(x[:,c],ir[:,c]);y[:len(q),c]+=w*q
    return y
def new():return np.zeros((N,2))
def put(bus,x,t,g=0):
    i=int(t*SR);
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i);bus[i:i+n]+=x[:n]*db(g)
score,voice,amb,fx=new(),new(),new(),new()
# --- score
m=load(f'{A}/score.mp3');f=np.interp(np.arange(len(m))/SR,[0,b(4)-.02,b(4)+.25,DUR+9],[0,0,1,1])[:,None];put(score,m*f,0)
hook=load(f'{A}/score_hook.mp3',64.0,16.5);n=len(hook);hook*=np.interp(np.arange(n)/SR,[0,.004,b(5)-.3,b(5)+1.6],[0,1,1,0])[:,None]      # second score, full drive from frame one; its own stop lands on b(4)
# --- voice (separated locally from his own recordings)
V=f'{WK}/wav/sep/htdemucs'
v1=fade(load(f'{V}/v_reel0/vocals.wav',0,4.32),.02,.12);q1=fade(load(f'{V}/v_reelq/vocals.wav',3.30,2.05),.03,.12)          # q1: the participant's question
for v,t,w,g in((v1,b(4)+.64,.22,-17),(q1,b(5,3)+.18,.18,-18)):
    v=flt(v,90,'hp');v=lvl(v,g);v=np.tanh(v*1.6)/1.6;put(voice,hall(v,w),t)
# "Doktor, saya boleh sembuh ke?": the recording is muffled, and its two microphones cancel each other around 1.6 kHz on a phone speaker.
# Line them up, clean the pause noise, open the tone, even out the level, then bring it well forward.
def together(x,a,z):          # shift the left microphone onto the right by the measured delay, then use both as one centred voice
    y=sg.resample_poly(sg.sosfiltfilt(sg.butter(3,[500,6000],'bp',fs=SR,output='sos'),x[int(a*SR):int(z*SR)],axis=0),8,1);n=307;c=[(y[n+k:len(y)-n+k,0]*y[n:len(y)-n,1]).sum() for k in range(-n,n+1)];d=(int(np.argmax(c))-n)/8
    print('microphones',d,'samples apart');m=(np.fft.irfft(np.fft.rfft(x[:,0])*np.exp(2j*np.pi*np.fft.rfftfreq(len(x))*d),len(x))+x[:,1])/2;return np.stack([m,m],1)
def quiet(x,a,z,beta=1.2,floor=-8):          # gentle clean-up, noise taken from the pause at a..z seconds
    f,t,S=sg.stft(x[:,0],SR,nperseg=2048,noverlap=1536);P=np.abs(S)**2;n=np.exp(sg.savgol_filter(np.log(np.median(P[:,(t>=a)&(t<=z)],1)*1.44+1e-16),15,2))[:,None]
    q=np.sqrt(np.clip(1-beta*n/np.maximum(P,1e-16),db(floor)**2,1));q=sg.convolve2d(np.pad(q,((2,2),(1,1)),mode='edge'),np.ones((5,3))/15,'valid');y=sg.istft(S*q,SR,nperseg=2048,noverlap=1536)[1][:len(x)];return np.stack([y,y],1)
def eq(x,pts,n=4096):          # linear-phase tone curve through (Hz, dB) points
    f,q=zip(*pts);h=np.roll(np.fft.irfft(db(np.interp(np.log(np.fft.rfftfreq(n,1/SR).clip(20)),np.log(f),q))),n//2)*np.hanning(n);return sg.fftconvolve(x,h[:,None],axes=0)[n//2:n//2+len(x)]
def press(x,th,ra,at=.004,re=.09):          # compressor
    A,R=np.exp(-1/at/SR),np.exp(-1/re/SR);y=0.;e=np.empty(len(x))
    for i,v in enumerate(np.abs(x).max(1)):q=A if v>y else R;y=q*y+(1-q)*v;e[i]=y
    return x*db(np.minimum(0,(th-20*np.log10(e.clip(1e-9)))*(1-1/ra)))[:,None]
def top(x,c,n=240):          # look-ahead limiter, slower than one cycle of the voice so it stays clean
    from scipy.ndimage import minimum_filter1d;h=np.hanning(2*n+1);return x*np.convolve(np.pad(minimum_filter1d(np.minimum(1,c/np.abs(x).max(1).clip(1e-9)),2*n+1),n,mode='edge'),h/h.sum(),'valid')[:,None]
CLEAR=[(80,-10),(125,-6),(160,-5),(200,-4),(250,-3),(315,-2.5),(400,1.5),(500,4),(630,8.5),(800,10.5),(1000,11.5),(1250,10.5),(1600,8.5),(2000,10),(2500,13),(3150,14),(4000,13),(5000,11.5),(6300,9),(8000,7),(12000,3)]
v2=eq(quiet(together(flt(load(f'{V}/v_047/vocals.wav',7.40,1.80),90,'hp'),.35,1.7),.03,.26),CLEAR);v2=fade(v2[int(.35*SR):int(1.73*SR)],.035,.09)          # from just before "Doktor" (7.75 s in the clip), so no word or room noise leads in
v2=top(lvl(press(lvl(v2,-20),-24,3),-20)*db(10),db(-3.2));put(voice,hall(v2,.03),b(7)+.63)
# --- natural sound
def nat(i,ss,t,at,g,fi=.25,fo=.6):
    f=[x for x in glob.glob(f'{WK}/src/gp/{i:03d}_*') if x.endswith('.mp4')][0];x=flt(load(f,ss,t),140,'hp');put(amb,fade(lvl(x,g),fi,fo),at)
nat(158,16.6,3.0,b(4)+.4,-34);nat(251,1.3,3.4,b(12,2)-.3,-19);nat(153,4.36,2.64,b(28,3.74),-19,.5,.35)          # the cheer rises just before its shot
nat(230,13.0,2.75,b(6)+.4,-30,.4,.7);nat(63,20.0,3.0,b(31)-.1,-36,.5,1.0)
# --- effects
def tone(f0,f1,d,dec,g=1):
    t=np.arange(int(d*SR))/SR;f=f1+(f0-f1)*np.exp(-t*28);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*dec);return np.stack([x,x],1)*g
def heart(t,g):
    for d,q in((0,0),(.30,-4)):put(fx,hall(fade(flt(tone(92,46,.42,11),170,'lp'),.003,.1),.10),t+d,g+q)
for t,g in((80.30,-9),(81.40,-10),(82.50,-11)):heart(t,g)
ia,ib=load(f'{A}/sfx/impact_a.mp3'),load(f'{A}/sfx/impact_b.mp3');ib=ib[int(.0*SR):]
imp=lambda t,x,g,lp=None:put(fx,flt(x,lp,'lp') if lp else x,t-.01,g)
imp(.012,ia,-9);imp(b(0,2),ib,-13);imp(b(2),ib,-9);imp(b(4),ia,-4.5);imp(b(4),tone(70,34,2.2,1.7),-9);imp(b(12),ib,-9);imp(b(16),ia,-12,2500);imp(b(17),ib,-11);imp(b(22),ia,-10);imp(b(24),ib,-9);imp(b(30),ia,-9,500);imp(b(37),ib,-14,1200);imp(b(40),ib,-10,1500)
r=norm(load(f'{A}/sfx/riser.mp3'));rp=3.60
for t,g in((b(4),-15),(b(12),-19),(b(22),-19),(b(32),-14)):
    x=r[:int(rp*SR)];put(fx,fade(x,.2,.02),t-rp,g)
w=norm(load(f'{A}/sfx/whoosh.mp3'))
for s in edl.S:
    if s['tr'][0]=='whip':put(fx,w,s['t0']-.06,-21)
    if s['tr'][0]=='page':
        p=load(f'{A}/sfx/page.mp3',2.95,.75);put(fx,fade(norm(p),.02,.1),s['t0']+.02,-13)
sh=load(f'{A}/sfx/shutter.mp3');e=np.abs(sh).max(1);on=[];k=0
while k<len(e):
    if e[k]>.25*e.max():on.append(k);k+=int(.22*SR)
    k+=48
print('shutter clicks',len(on),[round(o/SR,2) for o in on]);cl=[fade(sh[max(0,o-300):o+int(.15*SR)],.002,.06) for o in on]
for k in range(15):put(fx,norm(cl[k%len(cl)]),edl.WALL['t0']+k*edl.WALL['step'],-17-(k%3)*1.5)
for t in(b(17),b(18),b(18,2),b(21)):put(fx,norm(cl[int(t)%len(cl)]),t,-16)
# --- ducking under the voice, then a gentle bus and a true-peak safe ceiling
HOOK=2
env=np.sqrt(sg.fftconvolve((voice**2).mean(1),np.ones(9600)/9600,'same').clip(0));d=np.clip(env/db(-26),0,1);d=sg.sosfiltfilt(sg.butter(1,3,'lp',fs=SR,output='sos'),d).clip(0,1);duck=db(-5*d)[:,None]
auto=np.interp(np.arange(N)/SR,[0,10.4,10.9,18.3,19.2,31,32.2,79.5,85,86,106,DUR],[2.5,2.5,6,5.5,3.5,3.5,0,0,2,-.3,0,1])
ampS=db(auto)[:,None]
hk=new();put(hk,hook,0,HOOK)
line=np.interp(np.arange(N)/SR,[b(7)+.25,b(7)+.6,b(7)+1.98,b(7)+2.4],[0,-4,-4,0]);score*=db(line)[:,None]          # the music makes room for "Doktor, saya boleh sembuh ke?"
mx=(score*ampS+hk)*duck*db(-2.5)+voice+amb+fx*db(-1)
fo=np.ones(N);z=int(1.1*SR);fo[-z:]=np.linspace(1,0,z)**1.6;mx*=fo[:,None]
def limit(x,c=db(-1.6)):
    pk=np.maximum.reduceat(np.abs(x).max(1),np.arange(0,len(x),48));g=np.minimum(1,c/np.maximum(pk,1e-9));g=np.minimum.reduce([np.roll(g,q) for q in range(-6,7)]);g=np.convolve(np.pad(g,6,mode='edge'),np.ones(13)/13,'valid');return x*np.interp(np.arange(len(x)),np.arange(len(g))*48+24,g)[:,None]
import tempfile
def write(x,f):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',f],input=x.astype(np.float32).tobytes())
def lufs(f):
    e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;t=e[e.rindex('Summary'):];import re;return float(re.search(r'I:\s+(-?[\d.]+)',t)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',t)[1]),float(re.search(r'LRA:\s+(-?[\d.]+)',t)[1])
o=os.environ.get('MIX') or f'{WK}/mix.wav';g=.7          # start from the gain of earlier versions, so a change to one line leaves the rest of the mix as it was
for _ in range(4):
    write(limit(mx*db(g)),o);L=lufs(o);print('LUFS %.1f  true peak %.1f  LRA %.1f'%L);
    if abs(L[0]+14)<.25:break
    g+=-14-L[0]
def st(x,n):print(n,' '.join(f'{20*np.log10(np.sqrt((x[int(t*SR):int((t+2)*SR)]**2).mean())+1e-6):.0f}' for t in range(0,112,2)))
for x,n in(((score*ampS+hk)*duck*db(-2.5+g),'score'),(voice*db(g),'voice'),(amb*db(g),'amb'),(fx*db(g-1),'fx')):st(x,n)
