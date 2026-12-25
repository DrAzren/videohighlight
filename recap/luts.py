"""Builds grade/pq.cube, hlg.cube (HDR phone footage to Rec.709) and look.cube (the film look)."""
import numpy as np, os
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'grade');os.makedirs(O,exist_ok=True)
def grid(n):
    r=np.linspace(0,1,n);b,g,rr=np.meshgrid(r,r,r,indexing='ij');return np.stack([rr,g,b],-1).reshape(-1,3)
def save(name,a,n):
    with open(f'{O}/{name}.cube','w') as f:
        f.write(f'LUT_3D_SIZE {n}\n');np.savetxt(f,np.clip(a,0,1),fmt='%.6f')
M=np.array([[1.6605,-.5876,-.0728],[-.1246,1.1329,-.0083],[-.0182,-.1006,1.1187]])
def oetf(x):return np.where(x<=.0031308,12.92*x,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
def tone(nits):                                  # nits (BT.2020 linear) -> sRGB-ish 709
    x=nits/203@M.T;x=np.maximum(x,0)*1.55
    c=lambda v:v*(1+v/60)/(1+v)
    L=(x@[.2126,.7152,.0722])[:,None];lum=x*c(L)/np.maximum(L,1e-6)
    return oetf(np.clip(.45*c(x)+.55*np.minimum(lum,1.05),0,1))
def pq(e):
    m1,m2,c1,c2,c3=.1593017578,78.84375,.8359375,18.8515625,18.6875
    p=np.maximum(e,0)**(1/m2);return 10000*(np.maximum(p-c1,0)/(c2-c3*p))**(1/m1)
def hlg(e):
    a,b,c=.17883277,.28466892,.55991073
    s=np.where(e<=.5,e*e/3,(np.exp((e-c)/a)+b)/12);Y=(s@[.2627,.678,.0593])[:,None];return 1000*np.maximum(Y,1e-9)**.2*s
def look(c):
    L=(c@[.2126,.7152,.0722])[:,None]
    mx,mn=c.max(1),c.min(1);d=np.maximum(mx-mn,1e-6);r,g,b=c.T
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
    def w(cen,wid):x=np.abs((h-cen+180)%360-180);return np.clip(1-x/wid,0,1)**.8
    sat=.93-.36*w(125,62)-.30*w(255,75)-.16*w(195,45)-.10*w(330,45)          # calm greens, blues, magentas; keep skin and gold
    x=L+(c-L)*sat[:,None]
    x=np.clip((x-.018)/.982,0,1)                                              # rich black
    sc=x*x*(3-2*x);x=.62*x+.38*sc                                             # soft contrast
    hi=np.clip(L,0,1)**1.4;sh=(1-np.clip(L,0,1))**3
    x=x*(1+hi*np.array([.012,-.004,-.075]))+sh*np.array([-.002,.000,.004])    # warm light, neutral shadow
    return np.minimum(x,1-.28*np.maximum(x-.80,0))                            # highlight roll-off
if __name__=='__main__':
    g=grid(49);save('pq',tone(pq(g)),49);save('hlg',tone(hlg(g)),49);g=grid(33);save('look',look(g),33);print(os.listdir(O))
