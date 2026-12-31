"""The sound of the film: three stretches of the recap's own soundtrack, joined on the bar, and the sounds of the desk on top.
Every effect belongs to something that can be seen: its moment comes from film.py. Its level is set against the music at that moment,
so that a click is heard on a phone and never louder than the music. The recorded sounds are free ones (CC0, see README); air, thumps,
glitter and dust are made here."""
import sys,wave,subprocess,functools,re,numpy as np
from scipy import signal as S
from scipy.ndimage import minimum_filter1d,maximum_filter1d
import film as F,stage as ST
clamp=F.clamp;b,B,T0,BT=ST.b,ST.B,ST.T0,F.BT
SR=48000;OUT='../work/bte/mix_bte.wav';SFX='../work/bte/sfx/';N=int(round(F.END*SR));rng=np.random.default_rng(26);CL=F.CL
def load(p,ch=2):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True).stdout;x=np.frombuffer(r,np.float32).astype(np.float64);return x.reshape(-1,2) if ch==2 else x
def band(x,a,z,o=2):return S.sosfilt(S.butter(o,[a,min(z,SR*.47)],'band',fs=SR,output='sos'),x,axis=0)
def high(x,f,o=2):return S.sosfilt(S.butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
def low(x,f,o=2):return S.sosfilt(S.butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
def nz(x):return x/max(np.abs(x).max(),1e-9)
def noise(n):return rng.standard_normal(n)
# ------------------------------------------------------------------ the music
STR=[(0.,b(16)),(B(20),b(20)),(CL,b(39))]          # film time -> time in the recap: bars 16-17, 20-37, and from 39 to the end
def music():
    x=load('../work/mix.wav');o=np.zeros((N,2));n=int(.08*SR);r=np.linspace(0,np.pi/2,n)[:,None]          # each change is made 90 ms before the bar line, so the new bar starts with its own attack
    for k,(t,T) in enumerate(STR):
        a=0 if k==0 else int(round((t-.09)*SR));z=N if k==len(STR)-1 else int(round((STR[k+1][0]-.09)*SR));d=int(round((T-t)*SR));q=x[a+d:z+d];o[a:a+len(q)]=q
        if k:
            pt,pT=STR[k-1];e=int(round((pT-pt)*SR));o[a-n:a]=x[a-n+e:a+e]*np.cos(r)+x[a-n+d:a+d]*np.sin(r)
    q=np.arange(N)/SR;o*=(1-np.clip((q-58.95)/1.0,0,1)**1.5)[:,None];f=int(.004*SR);o[:f]*=np.linspace(0,1,f)[:,None];return o          # the last chord dies away with the picture
# ------------------------------------------------------------------ recorded sounds
@functools.lru_cache(None)
def smp(name,rate=1.,cut=None,hp=0,rev=False):          # -> sound, the sample where it is loudest
    x=load(SFX+name,1)
    if rate!=1:n=int(len(x)/rate);x=np.interp(np.arange(n)*rate,np.arange(len(x)),low(x,min(.45*SR/rate,.45*SR)) if rate>1 else x)
    if hp:x=high(x,hp)
    x=nz(x);k=int(np.argmax(np.convolve(np.abs(x),np.ones(96)/96,'same')));e=np.convolve(np.abs(x),np.ones(48)/48,'same');a=max(int(np.argmax(e>e.max()*.03))-48,0);x=x[a:];k-=a
    if cut:x=x[:int(cut*SR)+k]
    f=min(int(.012*SR),len(x)//3);x=x.copy();x[-f:]*=np.linspace(1,0,f)
    if rev:x=x[::-1].copy();k=len(x)-1-k
    return x,max(k,0)
def mixd(*L):          # several sounds on one point: (sound, loudest sample), level, delay in ms
    k=max(p-int(d*.048) for (x,p),g,d in L);n=max(k-p+int(d*.048)+len(x) for (x,p),g,d in L);o=np.zeros(n)
    for (x,p),g,d in L:a=k-p+int(d*.048);o[a:a+len(x)]+=g*x
    return nz(o),k
# ------------------------------------------------------------------ made sounds
def thump(f0=120,f1=48,d=.22,drive=2.2):          # a soft drum: the overtones let a small speaker show it
    n=int(d*3.2*SR);t=np.arange(n)/SR;f=f1+(f0-f1)*np.exp(-t/.035);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/d)*np.minimum(t/.0025,1);return nz(np.tanh(drive*x)*np.exp(-t/(d*1.4))),int(.008*SR)
def air(d,lo=300,hi=3000,pk=.6,body=.35):          # something moves past: stereo noise that opens and closes
    n=int(d*SR);t=np.linspace(0,1,n);e=np.where(t<pk,(t/pk)**2.3,((1-t)/(1-pk))**1.7);o=np.zeros((n,2));K=7
    for c_ in(0,1):
        x=noise(n)
        for k in range(K):c=lo*(hi/lo)**(k/(K-1));g=np.exp(-((np.log(c)-np.log(lo*(hi/lo)**e))**2)/.4);o[:,c_]+=band(x,c*.75,c*1.35,1)*g
        o[:,c_]+=body*band(noise(n),90,320,1)*e*2
    return nz(o*e[:,None]),int(pk*n)
def turning(d,w,lo=350,hi=2400):          # the ring: air that runs round the head, faster and faster
    x,k=air(d,lo,hi,.80,.5);t=np.linspace(0,1,len(x));p=.85*np.sin(w(t));m=x.mean(1);return nz(np.stack([m*np.cos((p+1)*np.pi/4),m*np.sin((p+1)*np.pi/4)],1)*1.4+x*.35),k
def glitter(d,n,shape=lambda q:q,lo=2300,hi=9500,de=.10,rise=0.,seed=1,pan=None):          # many small bells on the notes A and D, which every chord of this music carries
    r=np.random.default_rng(seed);L=int((d+.5)*SR);o=np.zeros((L,2));P_=[f*2.**k for f in(1760.,2349.3) for k in(-1,0,1,2)];P_=[f for f in P_ if lo<=f<=hi]
    for j in range(n):
        q=shape(r.random());a=int(q*d*SR);m=min(int(.45*SR),L-a);t=np.arange(m)/SR;f=P_[int(clamp((q*rise+(1-abs(rise))*r.random())*len(P_),0,len(P_)-1))]*(1+.002*r.standard_normal());x=np.sin(2*np.pi*f*t)*np.exp(-t/(de*(.5+r.random())))*np.minimum(t/.001,1)*(.35+.65*r.random())*(2600/f)**.35;p=pan(q)+.3*r.standard_normal() if pan else r.uniform(-.8,.8);p=clamp(p,-1,1);o[a:a+m,0]+=x*np.cos((p+1)*np.pi/4);o[a:a+m,1]+=x*np.sin((p+1)*np.pi/4)
    return nz(o),0
def dust(d,n=260,seed=3):          # a piece of film falls into grains
    r=np.random.default_rng(seed);L=int(d*SR);o=np.zeros((L,2))
    for j in range(n):
        q=r.random()**1.9;a=int(q*(L-300));m=int(r.uniform(20,130));x=r.standard_normal(m)*np.hanning(m)*(1-q)**1.2*r.uniform(.2,1);p=clamp(-.15-.8*q+.3*r.standard_normal(),-1,1);o[a:a+m,0]+=x*np.cos((p+1)*np.pi/4);o[a:a+m,1]+=x*np.sin((p+1)*np.pi/4)
    t=np.linspace(0,1,L);h=band(np.stack([noise(L),noise(L)],1),2500,8000,1)*(np.minimum(t/.05,1)*(1-t)**2.2)[:,None]*.10;return nz(high(o,1800)+h),0
# ------------------------------------------------------------------ the desk
def tuned(name,note,**k):          # a sound with a pitch of its own, moved onto a note of the music at that moment (MIDI number)
    return smp(name,round(440*2**((note-69)/12)/{'drop_001':2060.,'drop_002':789.,'drop_003':731.,'select_002':593.,'select_007':773.,'toggle_001':1407.,'pluck_001':1761.}[name[:-4]],4),**k)
PRESS=lambda:mixd((smp('middle-click-press.wav'),1.,0),(smp('click.wav',.92),.62,1),(smp('click_003.ogg',.8),.35,0))
RELEASE=lambda:mixd((smp('middle-click-release.wav',1.06),1.,0),(smp('mouserelease1.wav'),.45,1),(smp('click.wav',1.18),.26,2))
WHEEL_=lambda i:mixd((smp('tick_002.ogg',.82+.05*(i%3)),.7,0),(smp('click_003.ogg',1.05),.8,0),(smp('switch13.wav',.9),.35,0))
SNAP=lambda i,note:mixd((tuned('drop_003.ogg',note),1.,0),(smp('metalLatch.ogg',1.+.04*(i%4)),.55,2),(thump(150,62,.09),.55,0))
CARDS_=['card-slide-1.ogg','card-slide-3.ogg','card-place-1.ogg','card-slide-5.ogg','card-slide-2.ogg','card-place-4.ogg','card-slide-8.ogg','card-place-3.ogg','card-slide-4.ogg']
def CARD(i):return smp(CARDS_[i%9],round(.92+.05*((i*5)%7),3),.10)
BLADE=lambda i:mixd((smp('knifeSlice2.ogg',1.+.05*(i%3),.26),1.,14),(smp('chop.ogg',1.05,.12),.55,14),(smp('switch1.wav',1.),.25,14))
TOK=lambda i:mixd((tuned('drop_001.ogg',[93,95,97,100,102][i//2%5]+12*(i//10)),1.,0),(smp('chip-lay-1.ogg',round(.9+.03*i,3)),.5,1))
CHIP=lambda i:smp(['chip-lay-2.ogg','chips-stack-2.ogg','chips-stack-5.ogg','chips-stack-6.ogg'][i%4],round(.80+.05*((i*3)%5),3))
CLACK=lambda i,note:mixd((smp('metalLatch.ogg',.9+.05*i),1.,0),(tuned('drop_002.ogg',note),.9,0),(smp('switch5.wav',1.),.35,1),(thump(140,58,.10),.6,0))
SET=lambda i:mixd((smp('bookPlace1.ogg' if i%2 else 'bookPlace3.ogg',1.04-.04*i),1.,0),(smp('drop_004.ogg',1.),.35,0),(thump(120,52,.13),.5,0))
TICK=lambda i:smp('tick_001.ogg' if i%2 else 'tick_002.ogg',round(.62+.035*((i*3)%5),3))
def STAMP():return mixd((smp('doorClose_2.ogg',.92),.8,0),(smp('bookPlace3.ogg',.8),.9,0),(smp('metalLatch.ogg',.8),.45,3),(thump(105,40,.42,2.6),.75,0))
def SLAM():return mixd((smp('doorClose_4.ogg',.85),1.,0),(smp('doorClose_1.ogg',.9),.5,0),(smp('metalLatch.ogg',.75),.4,2),(thump(120,38,.55,2.8),.95,0))
def events():
    """time, sound, how far above the music it stands (dB), left-right, kind"""
    E=[];o=lambda t,s,g,p=0.,k='':E.append((t,s,g,p,k))
    # the title opens and the desk unfolds
    x=load(SFX+'card-shuffle.ogg',1);x=nz(x[int(.30*SR):int(1.20*SR)]);n=int(len(x)/1.7);x=high(np.interp(np.arange(n)*1.7,np.arange(len(x)),x),600)*np.linspace(1,0,n)**.8
    o(.10,air(.85,260,4200,.14,.5),4,0,'air');o(.07,(x,0),5,0,'riffle');o(.06,glitter(1.1,46,lambda q:q**2,seed=5),2,0,'spark');o(F.TO+.30,air(.72,260,3600,.78),1.5,0,'air');o(4.,SLAM(),4,0,'thump')
    for k in range(15):o(F.cin(k),CARD(k),6,.10+.35*((k%3)-1),'card')
    for k in range(15):
        if k%3==0:o(F.cgo(k)+.22,smp('swish-%d.wav'%(4,5,6,8,3)[k//3],1.1,None,200),-1,-.5+.25*(k//3),'air')
    o(4.52,mixd((smp('toggle_003.ogg',.8),.7,0),(smp('switch5.wav',.9),1.,0)),4,-.25,'ui');o(B(20)+.01,mixd((thump(90,44,.30),1.,0),(smp('toggle_004.ogg',.9),.35,0)),3,0,'thump');o(B(20)+.02,glitter(.7,22,seed=8,de=.12),1,0,'spark')
    # the library: wheel, two clips by hand
    n=0
    for x in F.WHEEL:
        for d in(0,.040,.085):o(x+d,WHEEL_(n),6-1.5*(d>0),.35,'wheel');n+=1
    for i,(c,L) in enumerate(F.FIRST):
        o(F.PICK[i]+.16,air(.62,300,2600,.45,.25),0,.1,'air');o(L,SNAP(i,(78,77)[i]),8,-.15+.2*i,'snap');e=L+(.42 if i==0 else .30);n=9 if i==0 else 6
        for j in range(n):o(L+.10+(e-L-.10)*(j/n)**.8,TICK(j),2.5,.35-.05*j,'tick')          # the ruler ticks while the clip is trimmed
        o(e,smp('drop_001.ogg',1.1),5,.1,'snap')
    # the year is dealt out
    last=0;j=0
    o(F.DS+.46,air(1.05,260,3000,.60,.5),2.5,0,'air')          # the sweep over the rest of the year
    x=load(SFX+'card-shuffle.ogg',1);x=nz(x[int(1.25*SR):int(2.60*SR)]);n=int(len(x)/1.5);x=np.interp(np.arange(n)*1.5,np.arange(len(x)),x);x=x*np.minimum(np.linspace(0,1,n)/.12,1)*np.minimum(np.linspace(1,0,n)/.30,1);o(F.DS-.04,(high(x,500),0),3,.15,'riffle')
    for i,L in sorted(F.LAND.items(),key=lambda x:x[1]):
        if F.D0+.30<L<F.D1+.02 and L-last>.055:o(L,CARD(j),6.5 if L<F.DS else 4,.10+.3*np.sin(j*1.7),'card');last=L;j+=1
    o(F.D1+.12,smp('card-fan-2.ogg',2.2,.16),3,-.1,'air')
    # four cuts
    for j,x in enumerate(F.CUTT):o(x,BLADE(j),8.5,0,'blade');o(x+.01,(thump(130,60,.08)[0],0),2,0,'thump')
    for j in F.GO:o(F.CUTT[j]+.10,dust(1.05,seed=3+j),3,0,'dust')
    o(F.KB+.12,smp('swish-2.wav',1.,None,180),0,.4,'air');o(F.KB+.20,CLACK(0,79),7,.15,'snap');o(F.KB+.46,SNAP(2,79),5,-.2,'snap');o(F.KB+.60,air(.60,280,2800,.5),1.5,0,'air')
    # fifteen studio clips
    o(F.GRP+.12,smp('toggle_003.ogg',.9),3,.35,'ui')
    for j,L in enumerate(sorted(L for k,L in F.LLAND.items() if k[0]=='w')):o(L,TOK(j),7,-.35+.05*j,'tok')
    o(F.WL+14*F.WS_+.02,mixd((thump(130,55,.14),1.,0),(smp('drop_004.ogg',.9),.6,0)),5,0,'thump')
    # the music stands up; the cuts are pulled onto the beat
    o(B(24)-.02,air(.70,200,2600,.80,.8),2,0,'air');o(B(24),SLAM(),4,0,'thump')
    r=np.random.default_rng(12);t=B(24)+.2
    while t<B(25)-.1:o(t,CHIP(int(r.integers(4))),-1.5,-.05+.3*r.standard_normal(),'grain');t+=r.uniform(.05,.15)
    for q,j in enumerate(F.OFFS):
        t=F.SHOTS[j]['t0']-T0;o(t-.03,smp('scratch_001.ogg',1.25,None,900,True),1.5,.25,'air');o(t,CLACK(q,(77,82,77,82)[q%4]),8,0,'snap')
    # sound tracks: the opening music is cut, faded; the voices come in
    o(B(26)+.22,air(.62,250,2600,.5,.6),2,0,'air');o(F.HOOKC,BLADE(1),8,.05,'blade')
    for j in range(8):o(F.FADE[0]+(F.FADE[1]-F.FADE[0])*(j+.5)/8,TICK(j),4-.35*j,.1-.05*j,'tick')
    last=0;j=0
    for a in sorted(F.AUD,key=F.born):
        t=F.born(a)+.02
        if a['row']=='a2':o(t,SET(j),8,.05,'snap');j+=1
        elif a['row']!='a1' and t-last>.075 and t<F.bT-.1:o(t,CHIP(j),3.5,-.45+.1*(j%8),'chip');last=t;j+=1
    # transitions
    o(F.bT+.05,air(.85,240,3200,.55,.7),2.5,0,'air')
    for i,(T,L) in enumerate(F.JOIN):o(L,mixd((smp('bookClose.ogg',1.1),1.,0),(smp('card-place-1.ogg',1.),.6,0)),5.5,.05,'clap')
    for i,(T,L) in enumerate(F.NEAR):o(L-F.CFD+.30,air(.50,400,3200,.55,.2),0,.3-.2*i,'air');o(L+.004,SNAP(i,(76,81,81)[i%3]),6.5,.15,'snap')
    last=0;j=0
    for T,L in sorted(((x['T'],F.chipborn(x)) for x in F.CUTS if x['kind']!='cut'),key=lambda q:q[1]):
        if L>F.NEAR[-1][1]+.05 and L-last>.06 and L<F.bS+1.1:o(L,CHIP(j),3-.12*j,.2+.04*j*(1 if T>T0+F.bS else -1),'chip');last=L;j+=1
    # speed: the frames rise like a flip-book and lie down again
    o(F.TABC[1]+.14,tuned('toggle_001.ogg',88),3,.4,'ui');x,k=smp('bookFlip1.ogg',1.15);o(F.bS+.24,(x[:int(.52*SR)]*np.linspace(1,.5,len(x[:int(.52*SR)])),0),5,0,'riffle');o(F.bS+.95,air(1.5,260,2200,.5,.6),1,0,'air')
    o(F.b29-.44,smp('bookFlip2.ogg',1.1),4.5,.1,'riffle');o(F.b29-.10,air(.62,280,2800,.6),1.5,0,'air')
    # colour: the light runs across the picture from left to right
    o(F.WA+.02,glitter(F.WZ-F.WA,64,seed=21,rise=.55,de=.13,pan=lambda q:-.8+1.6*q),4,0,'spark');o(F.WA+.86,air(1.5,500,3800,.55,.1),-.5,0,'air');o(F.WA+.42,dust(1.5,240,9),0,0,'dust')
    for i in range(6):o(F.b30-.90+.07*i+.10,tuned('select_007.ogg',(76,78,81,83,85,88)[i]),2.5,.35,'ui')
    # the title: picked up, set down, pressed into its track; the others follow
    o(F.HT0+.38,air(.66,260,3000,.72,.6),2.5,.1,'air');o(F.b30,STAMP(),8,0,'stamp');o(F.b30+.03,glitter(.9,30,lambda q:q**1.6,seed=31),1,0,'spark')
    o(F.TLAND-.06,air(.42,300,2600,.75,.3),1,0,'air');o(F.TLAND,mixd((CLACK(1,79),1.,0),(smp('bookPlace2.ogg',.95),.8,0)),8,0,'snap');last=0;j=0
    for x in sorted(F.TXT,key=F.tborn):
        L=F.tborn(x)
        if L>F.TLAND+.1 and L-last>.055 and L<F.b31+.2:o(L,TICK(j) if j%3 else CHIP(j),4-.09*j,-.5+.13*(j%8),'chip');last=L;j+=1
    # the tracks float apart, wait, and fall together on the drop
    o(F.b31+.95,air(1.9,180,1700,.42,.9),1.5,0,'air')
    for i in range(10):o(F.b31+.42+.135*i,mixd((CHIP(i),1.,0),(smp('switch13.wav',.8),.5,0)),4.5,-.45+.1*i,'tok')
    o(F.b32-.02,air(.40,240,3400,.93,.6),2,0,'air');o(F.b32,SLAM(),8,0,'stamp')
    # the line runs through the year
    last=0;j=0
    for x in F.CUTS:
        t=F.b32+x['T']/113.6*(F.b35-F.b32)
        if F.b32+.35<t<F.b35-.05 and t-last>.052:o(t,TICK(j),2.2,-.75+1.5*(t-F.b32)/(F.b35-F.b32),'tick');last=t;j+=1
    for i,(_,T) in enumerate(F.FLAGS):o(F.flagt(T)+.02,mixd((tuned('pluck_001.ogg',(98,98,93,94,94,96)[i%6]),1.,0),(smp('drop_001.ogg',1.2),.6,0)),6.5,-.6+.24*i,'pop')
    o(F.b33+.45,air(1.5,240,2100,.5,.5),.5,0,'air');o(F.b34+.45,air(1.5,240,2100,.5,.5),.5,0,'air')
    # the clips circle the screen and go into it
    last=0;j=0
    for L in sorted(F.gone(i if row=='v1' else 100+i) for row,i in F.RITEM):
        if L-last>.05:o(L+.03,CARD(j),6,-.5+1.*((j*3)%8)/7,'card');last=L;j+=1
    w=lambda q:2*np.pi*(1.05*q*3.0+.46*(q*3.0)**2)/(2*np.pi)*1.0;o(F.b36-.05,turning(3.1,w),1.5,0,'air');last=0;j=0
    for L in sorted(F.RABS):
        t=L+.22
        if t-last>.062 and t<F.b37-.9:o(t,CHIP(j) if j%2 else tuned('select_002.ogg',(74,77,79,81,84,86,89,91,93,96,98)[min(j//4,10)]),4,.35*np.sin(j*2.1),'pop');last=t;j+=1
    o(F.b37-.55,air(1.7,200,3600,.72,.9),3,0,'air')
    # the closing
    o(CL+.05,glitter(1.2,60,lambda q:q**1.7,seed=41,de=.14),2,0,'spark');o(CL+.62,air(.95,350,4200,.82,.2),1,0,'air');o(CL+.86,(thump(110,50,.20)[0],0),2,0,'thump')
    for i,(t,g) in enumerate(((F_L2,-1.5),(F_L2+BT,-2.),(F_L2+2*BT,-2.))):o(t+.03,air(.40,600,4200,.45,.1),g-2,0,'air');o(t+.03,glitter(.5+.3*(i==2),12+14*(i==2),seed=50+i,de=.12+.08*(i==2)),g,0,'spark')
    # the mouse goes on top of everything
    for t,d in F.CLICKS:
        x=pan_of(t);big=2. if abs(t-F.PLAY)<.01 else 0.;o(t,PRESS(),13+big,x,'press');o(t+max(d,.075),RELEASE(),10+big,x,'release')
    return sorted(E,key=lambda e:e[0])
F_L2=CL+4*BT
def pan_of(t):          # the click comes from where the pointer is
    m=F.mouse(t,F.camera(t),F.tline(t));return 0. if m is None else float(clamp((m[0][0]-540)/540*.6,-.6,.6))
# ------------------------------------------------------------------ levels
BANDS=[(500,1200),(1200,2600),(2600,5200),(5200,10000)]          # where a phone speaker sounds
PEAK=dict(press=(.11,.48),release=(.08,.36),wheel=(.05,.28),snap=(.08,.40),blade=(.08,.40),tok=(.06,.32),card=(.04,.26),tick=(.02,.16),chip=(.025,.18),grain=(.01,.07),clap=(.05,.30),pop=(.04,.26),ui=(.03,.20),riffle=(.04,.24),spark=(.02,.16),dust=(.03,.18),air=(.03,.28),thump=(.08,.42),stamp=(.12,.58))
def rms(x):return np.sqrt(np.mean(x*x)+1e-16)
def level(x,k,at,M,g,kind):          # the gain that puts the sound g dB over the music in the band where it shows best
    m=x if x.ndim==1 else x.mean(1);long=kind in('air','spark','dust','riffle');w=int((.10 if long else .025)*SR);best=0
    for (a,z),mb in zip(BANDS,M):
        e=band(m,a,z);c=np.convolve(e*e,np.ones(w)/w,'same') if len(e)>w else np.full(1,np.mean(e*e));p=int(np.argmax(c));q=at-k+p;h=int((.10 if long else .045)*SR);best=max(best,np.sqrt(c.max()+1e-16)/rms(mb[max(q-h,0):max(q+h,1)]))
    lo,hi=PEAK[kind];g+=dict(air=2.5,spark=2.,dust=1.5,tick=1.,grain=2.).get(kind,0.);return clamp(10**(g/20)/max(best,1e-6),lo,hi)
def limiter(x,c):          # looks 3 ms ahead; the peaks between the samples count too
    p=np.abs(S.resample_poly(x,4,1,axis=0)).max(1).reshape(-1,4).max(1);p=np.maximum(p,maximum_filter1d(np.abs(x).max(1),3));n=int(.003*SR)|1;g=np.minimum(1,c/np.maximum(p,1e-9));g=minimum_filter1d(g,2*n+1)
    r=np.empty_like(g);a=np.exp(-1/(.045*SR));v=1.
    for i,q in enumerate(g):v=q if q<v else q+(v-q)*a;r[i]=v          # quick down, slow up
    h=np.hanning(n+2)[1:-1];r=np.convolve(np.pad(r,n//2,'edge'),h/h.sum(),'valid');return x*r[:,None],r
def lufs(p):
    r=subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
def save(p,o):
    pcm=(np.clip(o,-1,1)*(2**23-1)).round().astype('<i4');d=pcm.reshape(-1,1).view(np.uint8).reshape(-1,4)[:,:3].tobytes()
    with wave.open(p,'wb') as w:w.setnchannels(2);w.setsampwidth(3);w.setframerate(SR);w.writeframes(d)
def main():
    m=music()*10**(-2.2/20);mm=m.mean(1);M=[band(mm,a,z) for a,z in BANDS];ui=np.zeros((N+SR,2));log=[]
    for t,(x,k),g,pan,kind in events():
        at=int(round(t*SR));lv=level(x,k,min(at,N-1),M,g,kind);y=(x if x.ndim==2 else x[:,None]*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.25)*lv;a=at-k
        if a<0:y=y[-a:].copy();f=min(int(.02*SR),len(y));y[:f]*=np.linspace(0,1,f)[:,None];a=0
        y=y[:max(N-a,0)];ui[a:a+len(y)]+=y;log.append((round(t,3),kind,round(20*np.log10(lv),1)))
    ui=ui[:N];r=np.random.default_rng(7);n=int(.42*SR);q=np.arange(n)/SR;ir=high(np.stack([r.standard_normal(n),r.standard_normal(n)],1)*np.exp(-q/.085)[:,None],450);ir/=np.sqrt((ir**2).sum(0));wet=np.stack([S.fftconvolve(ui[:,c],ir[:,c])[:N] for c in(0,1)],1);ui=ui+.16*np.pad(wet,((int(.011*SR),0),(0,0)))[:N]          # one small room round the desk
    q=np.arange(N)/SR;ui*=(1-ss_(np.clip((q-(F.b37-.10))/.08,0,1))*(q<CL-.01))[:,None]          # the finished recap plays alone
    # while a sound of the desk is there, the music makes a little room for it, only in the bright range
    e=np.abs(band(ui.mean(1),1200,9000));e=maximum_filter1d(e,int(.004*SR));a=np.exp(-1/(.09*SR));v=0.;E=np.empty(N)
    for i in range(N):v=e[i] if e[i]>v else e[i]+(v-e[i])*a;E[i]=v
    ref=np.sqrt(S.fftconvolve(band(mm,1200,9000)**2,np.ones(4801)/4801,'same').clip(1e-12));dk=1-.34*np.clip(E/(ref*2.2),0,1);h=np.hanning(481);dk=np.convolve(np.pad(dk,240,'edge'),h/h.sum(),'valid')[:N]
    fir=S.firwin(1025,[1200,9000],pass_zero=False,fs=SR);mb=np.stack([S.fftconvolve(m[:,c],fir,'same') for c in(0,1)],1);m2=m+mb*(dk-1)[:,None]
    g=1.3
    for _ in range(3):
        o,gr=limiter((m2+ui)*g,10**(-1.35/20));save(OUT,o);I,P=lufs(OUT);print('loudness',I,'peak',P,'most the limiter takes',round(20*np.log10(gr.min()),1),'dB, more than 1 dB for',round(100*np.mean(gr<.89),1),'% of the time')
        if abs(I+14.)<.12:break
        g*=10**((-14.-I)/20)
    from collections import Counter
    print('sounds',len(log),dict(Counter(k for _,k,_ in log)),'length',N/SR,'desk peak',round(20*np.log10(np.abs(ui).max()),1));np.savez('../work/bte/ui.npz',ui=(ui*g).astype(np.float32),m=(m2*g).astype(np.float32),m0=(m*g).astype(np.float32),gr=gr.astype(np.float32))
    import json;json.dump(log,open('../work/bte/ui.json','w'))
def ss_(x):return x*x*(3-2*x)
if __name__=='__main__':main()
