"""Kucuk mesh kutuphanesi: sag el, Y yukari, metre. OBJ disa aktarim."""
import numpy as np
class Mesh:
    def __init__(s): s.tris=[]  # (mat, pos 3x3, uv 3x2, smooth_group)
    def tri(s,m,p,uv=None,g=0):
        p=np.array(p,float)
        if uv is None: uv=[(0,0),(1,0),(1,1)]
        if np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))>1e-9: s.tris.append((m,p,np.array(uv,float),g))
    def quad(s,m,a,b,c,d,uv=None,g=0):
        """a,b,c,d saat yonu tersi (on yuzden bakinca: sol-alt, sag-alt, sag-ust, sol-ust)"""
        if uv is None: uv=[(0,0),(1,0),(1,1),(0,1)]
        s.tri(m,[a,b,c],[uv[0],uv[1],uv[2]],g); s.tri(m,[a,c,d],[uv[0],uv[2],uv[3]],g)
    def box(s,m,x,y,z,sx,sy,sz,uvs=None,skip=()):
        x0,x1,y0,y1,z0,z1=x-sx/2,x+sx/2,y-sy/2,y+sy/2,z-sz/2,z+sz/2
        def uv(w,h): return None if not uvs else [(0,0),(w/uvs,0),(w/uvs,h/uvs),(0,h/uvs)]
        F={'+z':((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),sx,sy),
           '-z':((x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),sx,sy),
           '+x':((x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),sz,sy),
           '-x':((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0),sz,sy),
           '+y':((x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0),sx,sz),
           '-y':((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),sx,sz)}
        for k,(a,b,c,d,w,h) in F.items():
            if k not in skip: s.quad(m,a,b,c,d,uv(w,h))
    def beam(s,m,a,b,r,n=8,r2=None):
        """a->b silindir/koni"""
        a,b=np.array(a,float),np.array(b,float); r2=r if r2 is None else r2
        d=(b-a)/np.linalg.norm(b-a); u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]); u/=np.linalg.norm(u); v=np.cross(d,u)
        for i in range(n):
            t0,t1=2*np.pi*i/n,2*np.pi*(i+1)/n
            c0,c1=np.cos(t0)*u+np.sin(t0)*v,np.cos(t1)*u+np.sin(t1)*v
            s.quad(m,a+c0*r,a+c1*r,b+c1*r2,b+c0*r2,g=1)
            s.tri(m,[a,a+c1*r,a+c0*r]); s.tri(m,[b,b+c0*r2,b+c1*r2])
    def loft(s,m,rings,closed=False,g=1,mats=None):
        """rings: ayni uzunlukta nokta listeleri"""
        for i in range(len(rings)-1):
            A,B=rings[i],rings[i+1]; n=len(A)
            for j in range(n if closed else n-1):
                k=(j+1)%n
                s.quad(mats(i,j) if mats else m,A[j],A[k],B[k],B[j],g=g)
    def add(s,o,pos=(0,0,0),rot=0,scale=1.0):
        c,sn=np.cos(np.radians(rot)),np.sin(np.radians(rot))
        R=np.array([[c,0,sn],[0,1,0],[-sn,0,c]])
        for m,p,uv,g in o.tris: s.tris.append((m,(p*scale)@R.T+np.array(pos,float),uv,g))
    def normals(s,crease=38):
        P=np.array([t[1] for t in s.tris]); fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
        ln=np.linalg.norm(fn,axis=1,keepdims=True); fu=fn/np.maximum(ln,1e-12)
        out=np.repeat(fu[:,None,:],3,axis=1)
        table={}
        keys=np.round(P*1000).astype(np.int64)
        for i,t in enumerate(s.tris):
            if t[3]:
                for k in range(3): table.setdefault(tuple(keys[i,k]),[]).append(i)
        cc=np.cos(np.radians(crease))
        for i,t in enumerate(s.tris):
            if t[3]:
                for k in range(3):
                    ids=table[tuple(keys[i,k])]
                    sel=[j for j in ids if fu[j]@fu[i]>cc]
                    v=fn[sel].sum(0); out[i,k]=v/max(np.linalg.norm(v),1e-12)
        return out
    def save_obj(s,path,name,mtl="tr.mtl"):
        N=s.normals(); V,T,Nn,F={},{},{},{}
        def idx(d,v):
            k=tuple(np.round(v,4)); 
            if k not in d: d[k]=len(d)+1
            return d[k]
        for i,(m,p,uv,g) in enumerate(s.tris):
            F.setdefault(m,[]).append(" ".join(f"{idx(V,p[k])}/{idx(T,uv[k])}/{idx(Nn,N[i,k])}" for k in range(3)))
        with open(path,"w") as f:
            f.write(f"mtllib {mtl}\no {name}\n")
            for pre,d in (("v",V),("vt",T),("vn",Nn)):
                for k in d: f.write(pre+" "+" ".join(f"{x:g}" for x in k)+"\n")
            for m,fs in F.items():
                f.write(f"usemtl {m}\n"); f.writelines("f "+x+"\n" for x in fs)
