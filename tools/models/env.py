"""Ikindi gokyuzu + ufuk silueti: yansimalar ve ortam isigi icin equirect HDR."""
import numpy as np,cv2
SUN=np.array([.55,.56,.42]); SUN/=np.linalg.norm(SUN)
W,H=2048,1024
def dirs():
    th=(np.arange(W)+.5)/W*2*np.pi-np.pi; ph=(np.arange(H)+.5)/H*np.pi
    s=np.sin(ph)[:,None]
    return np.stack([s*np.sin(th)[None,:],np.repeat(np.cos(ph)[:,None],W,1),s*np.cos(th)[None,:]],2)
def sky(d):
    y=d[...,1]; t=np.clip(y,0,1)[...,None]**.55
    col=np.array([.66,.72,.80])*(1-t)+np.array([.12,.27,.56])*t
    s=np.clip(d@SUN,0,1)[...,None]
    col=col+np.array([1.0,.72,.42])*(s**8*.22+s**350*1.6)+np.array([60,48,34])*(s>.9996)
    return col
def clouds(d):
    rng=np.random.default_rng(3); n=0
    base=[rng.random((int(8*2**i),int(24*2**i))).astype(np.float32) for i in range(5)]
    y=np.clip(d[...,1],.03,1); u=d[...,0]/(y+.12); v=d[...,2]/(y+.12)
    for i,b in enumerate(base):
        n=n+cv2.remap(b,((u*3*(1)+v*.6)*2%b.shape[1]).astype(np.float32),(v*5%b.shape[0]).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)*.5**i
    n/=1.94
    return np.clip((n-.52)*3,0,1)*np.clip(d[...,1]*6,0,1)
def make(buildings=True):
    d=dirs(); col=sky(d); c=clouds(d)[...,None]*.6
    col=col*(1-c)+np.array([.98,.93,.88])*c
    rng=np.random.default_rng(9)
    az=((np.arctan2(d[...,0],d[...,2])+np.pi)/(2*np.pi)*90).astype(int)%90
    h=rng.uniform(.03,.2,90)[az]; tone=rng.uniform(.5,1.2,90)[az]
    bld=(d[...,1]<h)&(d[...,1]>0)
    win=(((d[...,1]*130).astype(int)%3==0)&((np.arctan2(d[...,0],d[...,2])*150).astype(int)%3!=0))
    if not buildings: bld=bld&False
    col[bld]=(np.array([.30,.23,.17])*tone[...,None])[bld]; col[bld&win]=[.07,.09,.12]
    g=d[...,1]<=0
    col[g]=np.array([.13,.11,.095])
    return col.astype(np.float32)
ENV=make()
def _blur(img,s):
    if s<=0: return img
    pad=int(s*3)+1; a=np.concatenate([img[:,-pad:],img,img[:,:pad]],1)
    return cv2.GaussianBlur(a,(0,0),s)[:,pad:-pad]
_h=cv2.resize(ENV,(1024,512),interpolation=cv2.INTER_AREA)
SPEC=[ENV,_blur(_h,3),_blur(_h,10),_blur(_h,28)]
ROUGH=np.array([0,.2,.45,.75])
_s=cv2.resize(np.minimum(ENV,4),(256,128),interpolation=cv2.INTER_AREA)
IRR=_blur(_s,34)
def lookup(img,d):
    h,w=img.shape[:2]; d=d.astype(np.float32).reshape(-1,3)
    u=((np.arctan2(d[:,0],d[:,2])+np.pi)/(2*np.pi)*w-.5)%w
    v=np.clip(np.arccos(np.clip(d[:,1],-1,1))/np.pi*h-.5,0,h-1)
    out=[cv2.remap(img,u[i:i+30000].astype(np.float32)[None],v[i:i+30000].astype(np.float32)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0] for i in range(0,len(d),30000)]
    return np.concatenate(out) if out else np.zeros((0,3),np.float32)
