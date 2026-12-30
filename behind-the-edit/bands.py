"""Level of the finished soundtrack in ten frequency bands, 120 times a second: the picture of the music that stands on the timeline."""
import numpy as np,os,wave
HERE=os.path.dirname(os.path.abspath(__file__));WK=os.path.join(HERE,'..','work')
def main():
    w=wave.open(os.path.join(WK,'mix.wav'));sr,ch,sw,n=w.getframerate(),w.getnchannels(),w.getsampwidth(),w.getnframes();raw=w.readframes(n)
    if sw==2:x=np.frombuffer(raw,np.int16).astype(np.float32)/32768
    elif sw==3:b=np.frombuffer(raw,np.uint8).reshape(-1,3);x=((b[:,0].astype(np.int32)<<8|b[:,1].astype(np.int32)<<16|b[:,2].astype(np.int32)<<24)>>8).astype(np.float32)/8388608
    else:x=np.frombuffer(raw,np.float32)
    x=x.reshape(-1,ch).mean(1);hop=sr//120;N=2048;win=np.hanning(N).astype(np.float32);F=len(x)//hop;x=np.pad(x,(N//2,N));ed=np.geomspace(38,13500,11);fr=np.fft.rfftfreq(N,1/sr);o=np.zeros((10,F),np.float32)
    for s in range(0,F,1500):
        k=np.arange(s,min(F,s+1500));S=np.abs(np.fft.rfft(x[(k[:,None]*hop)+np.arange(N)]*win,axis=1)).astype(np.float32)
        for b in range(10):
            q=(fr>=ed[b])&(fr<ed[b+1])
            if q.sum()<2:q=np.zeros_like(q);q[int(round((ed[b]*ed[b+1])**.5/fr[1]))]=True
            o[b,k]=np.sqrt((S[:,q]**2).sum(1))
    d=20*np.log10(o+1e-4);hi=np.percentile(d[:,int(42*120):int(104*120)],99.2,axis=1,keepdims=True);v=np.clip((d-hi+34)/34,0,1.12)          # every band against its own loudest moments
    np.save(os.path.join(WK,'bte','bands.npy'),v.astype(np.float32));print(sr,ch,sw,F,v.mean(1).round(2),v.std(1).round(2))
if __name__=='__main__':main()
