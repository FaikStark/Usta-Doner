"""Ertelenmis (deferred) PBR cizici: GGX, golge, IBL, SSAO, parcaciklar, anamorfik lens."""
import ctypes as ct,os,numpy as np,cv2
from PIL import Image
import pbr,env
SUN=env.SUN
SUNCOL=np.array([1.0,.86,.66],np.float32)*3.4
_L=ct.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),"raster.so"))

class Scene:
    def __init__(s,meshes):
        P,UV,N,M=[],[],[],[]
        cache={}; names={}
        for ms in meshes:
            nm=ms.normals()
            for i,t in enumerate(ms.tris):
                P.append(t[1]); UV.append(t[2]); N.append(nm[i]); M.append(names.setdefault(t[0],len(names)))
        s.P=np.array(P); s.UV=np.array(UV); s.N=np.array(N,np.float32); s.M=np.array(M)
        s.names=list(names); s.mats=[pbr.get(n) for n in s.names]
        s.blend=np.array([m["mode"]=="blend" for m in s.mats])[s.M]
        mk=[-1]*len(s.mats); ptr=[]; mw=[]; mh=[]
        for i,m in enumerate(s.mats):
            if m["mask"] is not None:
                mk[i]=len(ptr); ptr.append(m["mask"].ctypes.data_as(ct.c_void_p).value); mh.append(m["mask"].shape[0]); mw.append(m["mask"].shape[1])
        s.mk=np.array(mk,np.int32)[s.M]
        s.ptr=(ct.c_void_p*max(1,len(ptr)))(*ptr); s.mw=np.array(mw or [1],np.int32); s.mh=np.array(mh or [1],np.int32)
        # teget vektorleri
        e1,e2=s.P[:,1]-s.P[:,0],s.P[:,2]-s.P[:,0]; d1,d2=s.UV[:,1]-s.UV[:,0],s.UV[:,2]-s.UV[:,0]
        det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; det=np.where(np.abs(det)<1e-12,1,det)
        T=(e1*d2[:,1:2]-e2*d1[:,1:2])/det[:,None]; B=(e2*d1[:,0:1]-e1*d2[:,0:1])/det[:,None]
        s.T=(T/(np.linalg.norm(T,axis=1,keepdims=True)+1e-12)).astype(np.float32)
        s.B=(B/(np.linalg.norm(B,axis=1,keepdims=True)+1e-12)).astype(np.float32)
        s.shadow=None

    def _call(s,ids,S,UV,size,zb,tid,bw):
        S=np.ascontiguousarray(S,np.float64); UV=np.ascontiguousarray(UV,np.float64); mk=np.ascontiguousarray(s.mk[ids],np.int32)
        c=lambda a:a.ctypes.data_as(ct.c_void_p)
        _L.raster(len(S),c(S),c(UV),c(mk),s.ptr,c(s.mw),c(s.mh),size[0],size[1],c(zb),c(tid),None if bw is None else c(bw))

    def make_shadow(s,center,ext,size=4096):
        f=-SUN; r=np.cross([0,1,0],f); r/=np.linalg.norm(r); u=np.cross(f,r)
        ids=np.nonzero(~s.blend)[0]; q=s.P[ids]-center; k=size/(2*ext); d=q@f
        S=np.stack([q@r*k+size/2,q@u*k+size/2,1000-d],2)  # buyuk = isiga yakin
        # ortografik: q degeri tum koselerde dogrusal
        zb=np.zeros((size,size),np.float32); tid=np.full((size,size),-1,np.int32)
        o=S.copy(); s._ortho(ids,o,(size,size),zb,tid)
        s.shadow=(np.array(center,float),r,u,f,k,size,np.where(tid<0,-1e9,zb))
    def _ortho(s,ids,S,size,zb,tid):
        # perspektif duzeltmesi ortografikte uv'yi hafif bozar; yaprak maskesi icin yeterli
        s._call(ids,S,s.UV[ids],size,zb,tid,None)
    def lit(s,X):
        c,r,u,f,k,n,z=s.shadow; q=X-c
        px=(q@r*k+n/2).astype(np.float32); py=(q@u*k+n/2).astype(np.float32); d=(1000-q@f).astype(np.float32)
        m=len(X)
        rot=((np.arange(m)*0.754877666)%1).astype(np.float32)*6.2832
        def samp(i,N,rad):
            a=rot+i*2.39996; rr=np.sqrt((i+.5)/N)*rad
            return z[np.clip((py+np.sin(a)*rr).astype(np.int32),0,n-1),np.clip((px+np.cos(a)*rr).astype(np.int32),0,n-1)]
        bs=np.zeros(m,np.float32); bc=np.zeros(m,np.float32)
        for i in range(12):
            v=samp(i,12,.28*k); h=v>d+.06; bs+=np.where(h,v-d,0); bc+=h
        pen=np.clip(bs/np.maximum(bc,1)*.035*k,1.2,.3*k)
        out=np.zeros(m,np.float32)
        for i in range(28): out+=d>=samp(i,28,pen)-.04-pen/k*.7
        out/=28
        out[bc==0]=1
        out[(px<0)|(px>=n)|(py<0)|(py>=n)]=1
        return out

    def gbuffer(s,cam,size,sel):
        W,H=size; eye,R,k=cam
        ids=np.nonzero(sel)[0]
        V=(s.P[ids]-eye)@R.T
        z=V[...,2]
        vis=(z>.1).any(1)&~(((V[...,0]>z*W/2/k+.5).all(1))|((V[...,0]<-z*W/2/k-.5).all(1))|((V[...,1]>z*H/2/k+.5).all(1))|((V[...,1]<-z*H/2/k-.5).all(1)))
        ids,V=ids[vis],V[vis]
        front=(V[...,2]>.1).all(1)
        out_id=[ids[front]]; A=np.concatenate([V[front],s.UV[ids[front]],s.N[ids[front]],s.P[ids[front]]],2); out_A=[A]
        for i,v in zip(ids[~front],V[~front]):
            poly=list(np.concatenate([v,s.UV[i],s.N[i],s.P[i]],1)); res=[]
            for j in range(len(poly)):
                a,b=poly[j],poly[(j+1)%len(poly)]; ia,ib=a[2]>.1,b[2]>.1
                if ia: res.append(a)
                if ia!=ib: res.append(a+(b-a)*((.1-a[2])/(b[2]-a[2])))
            for j in range(1,len(res)-1): out_A.append(np.stack([res[0],res[j],res[j+1]])[None]); out_id.append(np.array([i]))
        ids=np.concatenate(out_id); A=np.concatenate(out_A)
        z=A[...,2]; S=np.stack([W/2+A[...,0]/z*k,H/2-A[...,1]/z*k,1/z],2)
        zb=np.zeros((H,W),np.float32); tid=np.full((H,W),-1,np.int32); bw=np.zeros((H,W,2),np.float32)
        s._call(ids,S,A[...,3:5],size,zb,tid,bw)
        # mip secimi icin ucgen basina ekran alani
        d=S[:,1:,:2]-S[:,:1,:2]; area=np.abs(d[:,0,0]*d[:,1,1]-d[:,0,1]*d[:,1,0])/2
        e=A[:,1:,3:5]-A[:,:1,3:5]; uva=np.abs(e[:,0,0]*e[:,1,1]-e[:,0,1]*e[:,1,0])/2
        return dict(zb=zb,tid=tid,bw=bw,ids=ids,A=A,ratio=uva/np.maximum(area,.5))

    def shade(s,g,pix,cam,ao=None):
        """pix: (ys,xs) -> lineer renk, alfa"""
        eye=cam[0]; ys,xs=pix
        t=g["tid"][ys,xs]; A=g["A"][t]; oid=g["ids"][t]
        w=g["bw"][ys,xs]; w=np.concatenate([w,1-w.sum(1,keepdims=True)],1)
        at=np.einsum('nk,nkj->nj',w,A[...,3:])
        uv=at[:,:2]; N=at[:,2:5].astype(np.float32); X=at[:,5:8]
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        V=(eye-X).astype(np.float32); dist=np.linalg.norm(V,axis=1); V/=dist[:,None]
        flip=(N*V).sum(1)<0; N[flip&((N*V).sum(1)<-.35)]*=-1
        n=len(t)
        alb=np.zeros((n,3),np.float32); al=np.ones(n,np.float32); rough=np.zeros(n,np.float32); metal=rough.copy(); coat=rough.copy(); emis=rough.copy()
        Ns=N.copy()
        mid=s.M[oid]; order=np.argsort(mid,kind="stable"); bounds=np.searchsorted(mid[order],np.arange(len(s.mats)+1))
        for m,mat in enumerate(s.mats):
            I=order[bounds[m]:bounds[m+1]]
            if not len(I): continue
            mips=mat["mips"]; h0,w0=mips[0][2].shape
            lv=np.clip((.5*np.log2(np.maximum(g["ratio"][t[I]]*h0*w0,1))+.35).astype(int),0,len(mips)-1)
            for L in np.unique(lv):
                J=I[lv==L]; a,nm,r=mips[L]; h,wd=r.shape
                fx=(uv[J,0]%1)*wd-.5; fy=((1-uv[J,1])%1)*h-.5
                x0=np.floor(fx).astype(int); y0=np.floor(fy).astype(int); tx=(fx-x0).astype(np.float32)[:,None]; ty=(fy-y0).astype(np.float32)[:,None]
                x0%=wd; y0%=h; x1=(x0+1)%wd; y1=(y0+1)%h
                c=(a[y0,x0]*(1-tx)+a[y0,x1]*tx)*(1-ty)+(a[y1,x0]*(1-tx)+a[y1,x1]*tx)*ty
                alb[J]=c[:,:3]; al[J]=c[:,3]; rough[J]=r[y0,x0]
                if mat["bump"]:
                    tn=nm[y0,x0]; oo=oid[J]
                    nn=s.T[oo]*tn[:,0:1]+s.B[oo]*tn[:,1:2]+N[J]*tn[:,2:3]
                    Ns[J]=nn/(np.linalg.norm(nn,axis=1,keepdims=True)+1e-9)
            metal[I]=mat["metal"]; coat[I]=mat["coat"]; emis[I]=mat["emis"]
        NV=np.clip((Ns*V).sum(1),1e-3,1)
        NL=np.clip(Ns@SUN.astype(np.float32),0,1)
        sh=s.lit(X+N*.05).astype(np.float32)*(np.clip(N@SUN.astype(np.float32)*8,0,1))
        leaf=np.array([nm=="yaprak" for nm in s.names])[mid]
        skin=np.array([nm.startswith("ten") for nm in s.names])[mid]
        NL=np.where(skin,np.clip((Ns@SUN.astype(np.float32)+.45)/1.45,0,1),NL); sh=np.where(skin,.25+.75*sh,sh)
        NL=np.where(leaf,.25+.55*np.abs(Ns@SUN.astype(np.float32)),NL); sh=np.where(leaf,.3+.7*s.lit(X+N*.3),sh)
        Hh=V+SUN.astype(np.float32); Hh/=np.linalg.norm(Hh,axis=1,keepdims=True)
        NH=np.clip((Ns*Hh).sum(1),0,1); VH=np.clip((V*Hh).sum(1),0,1)
        F0=.04*(1-metal[:,None])+alb*metal[:,None]
        def ggx(r):
            a2=np.maximum(r,.06)**4; D=a2/(np.pi*(NH*NH*(a2-1)+1)**2); kk=(r+1)**2/8
            return D/(4*(NV*(1-kk)+kk)*(NL*(1-kk)+kk)+1e-4)
        F=F0+(1-F0)*((1-VH)**5)[:,None]
        sun=(NL*sh)[:,None]*SUNCOL
        col=sun*(alb*(1-metal[:,None])*(1-F)/np.pi+F*np.minimum(ggx(rough),30)[:,None])
        Rv=2*NV[:,None]*Ns-V
        lv=np.interp(rough,env.ROUGH,np.arange(4)).astype(np.float32)
        spec=np.zeros((n,3),np.float32)
        for L in range(4):
            wgt=np.clip(1-np.abs(lv-L),0,1); J=np.nonzero(wgt>0)[0]
            if len(J): spec[J]+=env.lookup(env.SPEC[L],Rv[J])*wgt[J,None]
        ab=np.stack([1-rough*.55,.04*(1-rough)+((1-NV)**5)*(1-rough)*.5],1)
        Fenv=F0*ab[:,:1]+ab[:,1:]
        irr=env.lookup(env.IRR,Ns)*1.15+np.array([.055,.05,.045],np.float32)
        occ=(1.0 if ao is None else ao[ys,xs])
        occ=np.asarray(occ,np.float32)*np.ones(n,np.float32)
        col+=occ[:,None]*(alb*(1-metal[:,None])*irr+spec*Fenv*(.55+.45*sh[:,None]))
        J=np.nonzero(coat>0)[0]
        if len(J):
            nv=np.clip((N[J]*V[J]).sum(1),0,1); Rc=2*(N[J]*V[J]).sum(1)[:,None]*N[J]-V[J]
            fc=(.05+.95*(1-nv)**5)*coat[J]
            a2=.07**4; nh=np.clip((N[J]*Hh[J]).sum(1),0,1); D=a2/(np.pi*(nh*nh*(a2-1)+1)**2)
            col[J]=col[J]*(1-fc[:,None]*.5)+env.lookup(env.SPEC[0],Rc)*fc[:,None]*1.25+(np.minimum(D*.02,6)*sh[J]*coat[J])[:,None]*SUNCOL
        col+=alb*emis[:,None]
        col[skin]+=alb[skin]*np.array([.16,.07,.05],np.float32)*(1.2-NV[skin])[:,None]
        glass=np.array([m["mode"]=="blend" for m in s.mats])[mid]
        J=np.nonzero(glass)[0]
        if len(J):
            fc=.08+.92*(1-NV[J])**4
            col[J]=alb[J]*.25+env.lookup(env.SPEC[0],Rv[J])*(fc+.12+.8*(al[J]<.3))[:,None]*1.3+(np.minimum(ggx(rough)[J],60)*sh[J]*.06)[:,None]*SUNCOL
            al[J]=np.clip(al[J]*.75+fc*(.3+al[J]),0,.93)
        fog=(1-np.exp(-np.maximum(dist-35,0)/420)).astype(np.float32)[:,None]
        col=col*(1-fog)+np.array([.52,.56,.66],np.float32)*fog
        return col.astype(np.float32),al

def camera(eye,look,fov,W):
    eye=np.array(eye,float); f=np.array(look,float)-eye; f/=np.linalg.norm(f)
    r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f)
    return eye,np.stack([r,u,f]),(W/2)/np.tan(np.radians(fov)/2)

def ssao(z,k):
    h,w=z.shape
    d=np.where(z>0,1/np.maximum(z,1e-6),1e4).astype(np.float32)
    sm=cv2.resize(d,(w//2,h//2),interpolation=cv2.INTER_NEAREST)
    yy,xx=np.mgrid[0:h//2,0:w//2].astype(np.float32)
    occ=np.zeros_like(sm); rng=np.random.default_rng(2)
    rad=np.clip(.55*k/2/sm,3,70)
    for i in range(14):
        a=i*2.39996; rr=((i+.5)/14)**.7
        ox=np.cos(a)*rr*rad; oy=np.sin(a)*rr*rad
        d1=cv2.remap(sm,(xx+ox).astype(np.float32),(yy+oy).astype(np.float32),cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
        d2=cv2.remap(sm,(xx-ox).astype(np.float32),(yy-oy).astype(np.float32),cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
        c=(2*sm-d1-d2)   # karsilikli ornekler: duz yuzeyde 0
        occ+=np.where((c>.04)&(c<1.2),np.clip(c*3,0,1),0)
    ao=1-np.clip(occ/14*1.5,0,.65)
    ao=cv2.GaussianBlur(ao,(0,0),2)
    return cv2.resize(ao,(w,h))

def base(scene,eye,look,fov,size,ss,mirror_z=None):
    """opak + cam. donus: HDR lineer (ss olcekli), derinlik(z metre), kamera"""
    W,H=size[0]*ss,size[1]*ss
    cam=camera(eye,look,fov,W); k=cam[2]
    g=scene.gbuffer(cam,(W,H),~scene.blend)
    r,u,f=cam[1]
    xs=(np.arange(W)+.5-W/2)/k; ys=(H/2-np.arange(H)-.5)/k
    img=np.zeros((H,W,3),np.float32)
    sy,sx=np.nonzero(g["tid"]<0)
    dirs=f+xs[sx,None]*r+ys[sy,None]*u; dirs/=np.linalg.norm(dirs,axis=1,keepdims=True)
    img[sy,sx]=env.lookup(env.ENV,dirs)
    ao=ssao(g["zb"],k)
    py,px=np.nonzero(g["tid"]>=0)
    for i in range(0,len(py),600000):
        P=(py[i:i+600000],px[i:i+600000]); img[P]=scene.shade(g,P,cam,ao)[0]
    gg=scene.gbuffer(cam,(W,H),scene.blend)
    py,px=np.nonzero((gg["tid"]>=0)&(gg["zb"]>g["zb"]))
    for i in range(0,len(py),600000):
        P=(py[i:i+600000],px[i:i+600000]); c,al=scene.shade(gg,P,cam); img[P]=img[P]*(1-al[:,None])+c*al[:,None]
    depth=np.where(g["zb"]>0,1/np.maximum(g["zb"],1e-6),1e4).astype(np.float32)
    if mirror_z is not None and "cam_vitrin" in scene.names:
        py,px=np.nonzero((gg["tid"]>=0)&(gg["zb"]>g["zb"]))
        t=gg["tid"][py,px]; glass=scene.M[gg["ids"][t]]==scene.names.index("cam_vitrin")
        py,px,t=py[glass],px[glass],t[glass]
        w=gg["bw"][py,px]; w=np.concatenate([w,1-w.sum(1,keepdims=True)],1)
        X=np.einsum('nk,nkj->nj',w,gg["A"][t][...,8:11])
        near=np.abs(X[:,2]-mirror_z)<.06; py,px,X=py[near],px[near],X[near]
        if len(py):
            M=np.diag([1.,1.,-1.]); e2=np.array(eye,float); e2[2]=2*mirror_z-e2[2]
            cm=(e2,cam[1]@M,cam[2])
            sel=(~scene.blend)&(scene.P[:,:,2].min(1)>mirror_z+.08)
            gm=scene.gbuffer(cm,(W,H),sel)
            mir=np.zeros((len(py),3),np.float32); hit=gm["tid"][py,px]>=0
            if hit.any(): mir[hit]=scene.shade(gm,(py[hit],px[hit]),cm)[0]
            dr=X[~hit]-cm[0]; dr/=np.linalg.norm(dr,axis=1,keepdims=True); mir[~hit]=env.lookup(env.ENV,dr)
            v=np.array(eye)-X; v/=np.linalg.norm(v,axis=1,keepdims=True)
            a=(.13+.87*(1-np.abs(v[:,2]))**4).astype(np.float32)[:,None]
            img[py,px]=img[py,px]*(1-a*.8)+mir*a
    # ekran boyutuna indir (HDR tepe degerleri kirpilarak)
    img=cv2.resize(np.minimum(img,12),size,interpolation=cv2.INTER_AREA)
    depth=cv2.resize(depth,size,interpolation=cv2.INTER_NEAREST)
    return img,depth,camera(eye,look,fov,size[0])

def lens(img,depth,focus=None,seed=0,streak=1.0):
    """anamorfik: oval bokeh, yatay mavi parlama, hafif fici bozulmasi, renk sapmasi, vinyet"""
    H,W=img.shape[:2]
    if focus is not None:
        coc=np.clip(np.abs(1-focus/np.maximum(depth,.1))*W/300,0,W/240)
        ker=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(3,W//320)|1,max(5,W//160)|1)).astype(np.float32); ker/=ker.sum()
        bl=cv2.filter2D(img,-1,ker); a=np.clip((cv2.GaussianBlur(coc.astype(np.float32),(0,0),2)-.8)/(W/400),0,1)[...,None]
        img=img*(1-a)+bl*a
    br=np.maximum(img-1.5,0)
    bloom=cv2.GaussianBlur(br,(0,0),W/220)*.35+cv2.GaussianBlur(br,(0,0),W/60)*.25
    small=cv2.resize(np.maximum(img-2.4,0),(W//4,H//2),interpolation=cv2.INTER_AREA)
    st=cv2.GaussianBlur(small,(0,0),sigmaX=W/90,sigmaY=.7)*.9+cv2.GaussianBlur(small,(0,0),sigmaX=W/28,sigmaY=.9)*1.1
    st=cv2.resize(st,(W,H))
    img=img+bloom+st.mean(2,keepdims=True)*np.array([.25,.5,1.3],np.float32)*streak*.6
    x=img*.92
    x=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)          # ACES
    x=x**(1/2.2)
    # sicak-soguk renk ayari
    l=x.mean(2,keepdims=True); x=l+(x-l)*1.08; x=x+(1-l)*np.array([-.012,.004,.022])+l*np.array([.018,.004,-.018])
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    nx=(xx-W/2)/(W/2); ny=(yy-H/2)/(W/2); r2=nx*nx+ny*ny*1.6
    def warp(c,s):
        f=s*(1+.028*r2)/(1+.028*1.05)
        return cv2.remap(c,(W/2+nx*f*W/2).astype(np.float32),(H/2+ny*f*W/2).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    x=np.stack([warp(x[...,0].astype(np.float32),1.0016),warp(x[...,1].astype(np.float32),1.0),warp(x[...,2].astype(np.float32),.9984)],2)
    x*=(1-.34*np.clip(r2-.25,0,1))[...,None]
    x+=np.random.default_rng(seed).normal(0,.006,(H,W,1))
    return (np.clip(x,0,1)*255).astype(np.uint8)
