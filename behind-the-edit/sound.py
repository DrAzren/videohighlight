"""The sound: the recap's own soundtrack, untouched and at its own time, with light interface sounds laid under it.
Every interface sound is made here from noise and placed on the moment its picture lands; its level follows the music around it."""
import sys,wave,json,subprocess,numpy as np
from scipy import signal as S
import film as F
from engine import *
SR=48000;OUT='../work/bte/mix_bte.wav';N=int(round(F.END*SR));rng=np.random.default_rng(26)
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64)
def band(x,a,z,o=2):return S.sosfilt(S.butter(o,[a,min(z,SR*.47)],'band',fs=SR,output='sos'),x,axis=0)
def env(n,at,de):t=np.arange(n)/SR;return np.minimum(t/at,1)*np.exp(-np.maximum(t-at,0)/de)
def noise(n):return rng.standard_normal(n)
def tick(f=3600,de=.006):n=int(.05*SR);return band(noise(n),f*.7,f*1.5)*env(n,.0006,de)
def snap(f=2600):          # a small part clicking into place: bright edge, short woody body
    n=int(.14*SR);t=np.arange(n)/SR;a=band(noise(n),f*.7,f*2.2)*env(n,.0005,.007);a/=np.abs(a).max();w=np.sin(2*np.pi*(310*t+18*(1-np.exp(-t*60))/60*8))*env(n,.001,.022);return a*.8+w*.55
def snip():                # two blades meeting
    n=int(.16*SR);o=np.zeros(n)
    for d,f,g in((0,5200,.55),(.034,7400,1.)):
        k=int(d*SR);m=n-k;x=band(noise(m),f*.75,f*1.35)*env(m,.0012,.011);o[k:]+=g*x/np.abs(x).max()
    return o
def whoosh(d,lo=350,hi=2600,pk=.55):          # air moving past: a band of noise that opens and closes
    n=int(d*SR);t=np.linspace(0,1,n);x=noise(n);e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.6);o=np.zeros(n);K=6
    for k in range(K):
        c=lo*(hi/lo)**(k/(K-1));g=np.exp(-((np.log(c)-np.log(lo*(hi/lo)**e))**2)/.35);o+=band(x,c*.75,c*1.35,1)*g
    return o*e
def events():
    E=[(3.60+k*.05,'tick',.55,.25) for k in range(15)]                                          # cards into the library
    E+=[(L,'snap',.95,-.15+.15*i) for i,L in F.FIRST]                                           # the first three clips
    last=0
    for i,L in sorted(F.LAND.items(),key=lambda x:x[1]):
        if F.D0+.02<L<F.D1+.02 and L-last>.045:E.append((L,'deal',.60,.30));last=L              # the whole film is dealt out
    E+=[(x,'snip',1.05,0.) for x in F.CUTT]+[(F.CUTT[j]+.13,('air',.34),.45,-.35) for j in(0,2,4)] # six cuts; the pieces that go turn to dust
    E+=[(L,'wall',.60,-.1+.02*j) for j,L in enumerate(sorted(L for k,L in F.LLAND.items() if k[0]=='w'))]          # fifteen layers
    E+=[(F.SHOTS[j]['t0']-F.T0,'snap',.70,0.) for j in F.OFFS]                                  # cuts pulled onto the beat
    E.append((F.HOOKC,'snip',1.,.05));E+=[(F.born(a)+.02,'snap',.8,.1) for a in F.AUD if a['row']=='a2']
    E+=[(L,'snap',.85,0.) for T,L in F.NEAR[:5]]                                                # transitions dropped onto their cuts
    E.append((F.TLAND,'snap',.95,-.1))                                                          # the title
    E+=[(F.flagt(T),'tick',.6,-.4+.16*i) for i,(_,T) in enumerate(F.FLAGS)]                     # chapter markers
    last=0
    for L in sorted(F.RABS):
        if L+.22-last>.075:E.append((L+.22,'deal',.34,0.));last=L+.22                           # every clip goes into the picture
    for t,d,g in((2.98,.62,.8),(4.46,.50,.6),(6.10,.50,.65),(7.34,.42,.65),(9.18,.46,.7),(16.12,.50,.7),(18.72,.50,.7),(26.35,.55,.6),(29.95,1.10,.75),(41.10,.90,.6),(43.95,1.10,.75),(53.45,.80,.6)):E.append((t,('air',d),g,0.))
    return sorted(E,key=lambda e:e[0])
def tone(k,i):
    if k=='tick':return tick(3300+500*(i%3),.006)
    if k=='deal':return tick(2100+420*((i*7)%5),.009)
    if k=='wall':return tick(1900+150*i,.012)
    return snap(2300+260*(i%4)) if k=='snap' else snip()
def main():
    m=load('../work/mix.wav')[int(round(F.T0*SR)):][:N];f=int(.02*SR);m=m.copy();m[-f:]*=np.linspace(1,0,f)[:,None];assert len(m)==N,(len(m),N)
    ui=np.zeros_like(m);cnt={};mb=band(m.mean(1),1500,9000);log=[]
    for t,k,g,pan in events():
        if isinstance(k,tuple):x=whoosh(k[1]);at=int((t-k[1]*.55)*SR);w=band(m.mean(1)[max(at,0):at+len(x)],300,3200);rf=np.sqrt(np.mean(w**2));me=np.sqrt(np.mean(band(x,300,3200)**2));lv=np.clip(rf*g*.55/me*np.abs(x).max(),.012,.085*min(1,g/.6))
        else:
            i=cnt.get(k,0);cnt[k]=i+1;x=tone(k,i);at=int(t*SR);n=int(.03*SR);rf=np.sqrt(np.mean(mb[max(at-n,0):at+n]**2));me=np.sqrt(np.mean(band(x,1500,9000)[:n]**2));lv=np.clip(rf*g*1.5/me*np.abs(x).max(),.022,.14)
        x=x/np.abs(x).max()*lv;at=max(at,0);x=x[:N-at];L,Rr=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4);ui[at:at+len(x),0]+=x*L*1.2;ui[at:at+len(x),1]+=x*Rr*1.2;log.append((round(t,3),k if isinstance(k,str) else 'air',round(20*np.log10(lv),1)))
    # never push the soundtrack over its own ceiling: where the sum would pass it, the interface gives way
    up=lambda x:np.abs(S.resample_poly(x,4,1,axis=0)).max(1);c=10**(-1.0/20);p=up(m+ui);over=p>np.maximum(c,up(m)+1e-4)
    if over.any():
        g=np.ones(N);
        for s in np.unique(np.nonzero(over)[0]//4//480):g[max(s*480-960,0):s*480+1440]=.35
        g=np.convolve(np.pad(g,240,'edge'),np.hanning(481)/np.hanning(481).sum(),'valid')[:N];ui*=g[:,None]
    o=m+ui;f=int(.004*SR);o[:f]*=np.linspace(0,1,f)[:,None]
    pcm=(np.clip(o,-1,1)*(2**23-1)).round().astype('<i4');b_=pcm.reshape(-1,1).view(np.uint8).reshape(-1,4)[:,:3].tobytes()
    with wave.open(OUT,'wb') as w:w.setnchannels(2);w.setsampwidth(3);w.setframerate(SR);w.writeframes(b_)
    print('events',len(log),'over',int(over.sum()),'ui peak dB',round(20*np.log10(np.abs(ui).max()),1),'length',N/SR);print(log)
    np.save('../work/bte/ui.npy',ui.astype(np.float32))
if __name__=='__main__':main()
