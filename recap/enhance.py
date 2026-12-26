"""Local upscale and clean-up for soft sources (Real-ESRGAN general x4v3, runs on CPU, nothing leaves the machine).
No face-restoration model is used, and part of the original is kept, so faces stay as photographed."""
import os,sys,numpy as np,torch,torch.nn as nn
W=os.environ.get('SR_WEIGHTS',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work','sr'))
class Net(nn.Module):
    def __init__(s,f=64,n=32,u=4):
        super().__init__();L=[nn.Conv2d(3,f,3,1,1),nn.PReLU(f)]
        for _ in range(n):L+=[nn.Conv2d(f,f,3,1,1),nn.PReLU(f)]
        s.body=nn.ModuleList(L+[nn.Conv2d(f,3*u*u,3,1,1)]);s.ps=nn.PixelShuffle(u);s.u=u
    def forward(s,x):
        o=x
        for m in s.body:o=m(o)
        return s.ps(o)+nn.functional.interpolate(x,scale_factor=s.u,mode='nearest')
_n=None
def net(dn=.5):
    global _n
    if _n is None:
        g=lambda k:torch.load(f'{W}/{k}.pth',map_location='cpu',weights_only=True)['params']
        a,b=g('realesr-general-x4v3'),g('realesr-general-wdn-x4v3');_n=Net();_n.load_state_dict({k:dn*a[k]+(1-dn)*b[k] for k in a});_n.eval().to(memory_format=torch.channels_last)
    return _n
def up(a,dn=.5,tile=1024,pad=16,fast=True):          # fast: bfloat16, about 5x quicker on CPUs with AMX
    """a: HxWx3 uint8 -> 4x uint8"""
    m=net(dn);h,w=a.shape[:2];x=torch.from_numpy(a.astype(np.float32)/255).permute(2,0,1)[None].to(memory_format=torch.channels_last);o=np.zeros((h*4,w*4,3),np.float32)
    with torch.inference_mode(),torch.autocast('cpu',dtype=torch.bfloat16,enabled=fast):
        for y in range(0,h,tile):
            for z in range(0,w,tile):
                y0,z0,y1,z1=max(y-pad,0),max(z-pad,0),min(y+tile+pad,h),min(z+tile+pad,w);r=m(x[...,y0:y1,z0:z1])[0].float().permute(1,2,0).numpy();e,f=min(y+tile,h),min(z+tile,w)
                o[y*4:e*4,z*4:f*4]=r[(y-y0)*4:(e-y0)*4,(z-z0)*4:(f-z0)*4]
    return np.clip(o*255+.5,0,255).astype(np.uint8)
