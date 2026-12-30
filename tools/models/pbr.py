"""PBR malzeme tablosu: albedo (tex.py) + normal haritasi + puruzluluk + metallik."""
import numpy as np,cv2
from PIL import Image
from tex import MATS
def params(n):
    """(roughness, metallic, clearcoat, bump, emissive)"""
    if n.startswith("boya_"): return (.28,.35,1.0,0,0)
    if n.startswith("ten"): return (.55,0,0,.5,0)
    if n.startswith("kumas"): return (.88,0,0,1.6,0)
    if n.startswith("sac_"): return (.72,0,0,3.5,0)
    if n.startswith("kas"): return (.9,0,0,0,0)
    if n.startswith(("goz","iris","dudak")): return (.18,0,.3 if n!="dudak" else 0,0,.25 if n=="goz_isik" else 0)
    if n=="gozluk": return (.2,.2,1,0,0)
    if n=="ayna": return (.02,1,0,0,0)
    if n.startswith(("mv_","cay")): return (.25,0,.5,0,0)
    if n=="deri": return (.3,0,.3,2,0)
    if n=="et_cig": return (.3,0,.4,3,0)
    if n=="ekmek": return (.65,0,0,4,0)
    if n in("briket","serit","ahsap_cephe"): return (.85,0,0,4,0)
    if n.startswith("cam_arac"): return (.04,0,0,0,0)
    if n.startswith(("vitrin","pencere")): return (.08,0,.6,0,0)
    if n.startswith("tabela"): return (.35,0,.2,.6,0)
    if n.startswith("plaka"): return (.3,0,.3,0,0)
    if n.startswith("tente"): return (.85,0,0,2.2,0)
    if n.startswith("siva"): return (.9,0,0,1.6,0)
    if n.startswith("sac"): return (.45,.55,0,6.0,0)
    T={"asfalt":(.78,0,0,3.5,0),"kaldirim":(.75,0,0,5,0),"toprak":(.95,0,0,4,0),"cimen":(.9,0,0,3,0),"tugla":(.85,0,0,5,0),
       "kiremit":(.6,0,0,7,0),"kepenk":(.4,.6,0,6,0),"krom":(.08,1,0,0,0),"metal":(.3,1,0,0,0),"jant":(.16,1,0,0,0),
       "jant_altin":(.18,1,0,0,0),"jant_siyah":(.22,.9,.5,0,0),"demir":(.4,.8,0,0,0),"lastik":(.8,0,0,0,0),"koyu":(.45,.2,0,0,0),
       "far":(.05,.9,1,0,.25),"kirmizi_isik":(.12,0,1,0,.12),"sari_isik":(.12,0,1,0,.1),"koltuk":(.85,0,0,2.5,0),"ic":(.8,0,0,2,0),
       "et":(.4,0,.2,3,.05),"lamba":(.3,0,0,0,7),"kor":(.6,0,0,0,2.2),"menu":(.5,0,.3,0,.25),"fayans":(.2,0,.3,2,.08),"ten":(.6,0,0,0,0),"neon":(.3,0,0,0,2.2),"ahsap":(.55,0,0,3,0),"govde":(.95,0,0,5,0),"cizgi":(.6,0,0,1,0),
       "bordur_k":(.6,0,0,1,0),"bordur_b":(.6,0,0,1,0),"beyaz":(.5,0,0,.5,0),"yaprak":(.6,0,0,0,0),"tepe":(.95,0,0,3,0)}
    return T.get(n,(.6,0,0,0,0))
_C={}
def weave(h,w):
    y,x=np.mgrid[0:h,0:w]
    return ((np.sin(x*np.pi/2)*np.sin(y*np.pi/2)>0).astype(np.float32)-.5)
def get(n):
    if n in _C: return _C[n]
    rough,metal,coat,bump,emis=params(n)
    a=np.asarray(MATS[n][0],np.float32)/255
    rgb,al=a[...,:3].copy(),a[...,3]
    h,w=al.shape
    lum=rgb@np.array([.3,.6,.1],np.float32)
    if n.startswith(("tente","koltuk","ic","kumas")):
        if h<64: rgb=np.tile(rgb,(16,16,1)); al=np.tile(al,(16,16)); h,w=al.shape
        else: rgb=cv2.resize(rgb,(w*2,h*4),interpolation=cv2.INTER_NEAREST); al=np.ones((h*4,w*2),np.float32); h,w=al.shape
        wv=weave(h,w); rng=np.random.default_rng(1)
        rgb*=(1+wv*.16+(rng.random((h,w))-.5)*.14)[...,None]; lum=wv*.25+.5
    lin=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4).astype(np.float32)
    if bump:
        H=cv2.GaussianBlur(lum.astype(np.float32),(0,0),.8)
        dx=(np.roll(H,-1,1)-np.roll(H,1,1))*.5; dy=(np.roll(H,1,0)-np.roll(H,-1,0))*.5
        N=np.stack([-dx*bump,-dy*bump,np.ones_like(H)],2); N/=np.linalg.norm(N,axis=2,keepdims=True)
    else: N=np.zeros((h,w,3),np.float32); N[...,2]=1
    r=np.full((h,w),rough,np.float32)
    if n in("asfalt","kaldirim"):  # hafif islak / parlak lekeler
        rng=np.random.default_rng(5); s=cv2.resize(rng.random((6,6)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
        r=np.clip(rough-(s-.45)*.9,.22,.95).astype(np.float32)
    mips=[(np.dstack([lin,al]).astype(np.float32),N.astype(np.float32),r)]
    while min(mips[-1][2].shape)>4:
        m=mips[-1]; sz=(m[2].shape[1]//2,m[2].shape[0]//2)
        mips.append(tuple(cv2.resize(t,sz,interpolation=cv2.INTER_AREA) for t in m))
    _C[n]=dict(mips=mips,rough=rough,metal=metal,coat=coat,emis=emis,mode=MATS[n][3],bump=bump,
               mask=(np.ascontiguousarray((al*255).astype(np.uint8)) if MATS[n][3]=="cut" else None))
    return _C[n]
