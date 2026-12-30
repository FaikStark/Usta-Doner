"""Ozgun stilize insanlar: yumusak SDF heykel + marching cubes. On yuz +Z, ayak y=0."""
import numpy as np
from skimage.measure import marching_cubes
from mesh import Mesh

# ---- SDF temel sekilleri: (fonksiyon, merkez_min, merkez_max) ----
def ell(c,r):
    c,r=np.array(c,float),np.array(r,float)
    def f(P):
        q=(P-c)/r; k=np.linalg.norm(q,axis=-1); k2=np.linalg.norm(q/r,axis=-1)
        return k*(k-1)/np.maximum(k2,1e-9)
    return (f,c-r,c+r)
def cap(a,b,ra,rb=None):
    a,b=np.array(a,float),np.array(b,float); rb=ra if rb is None else rb; ab=b-a
    def f(P):
        t=np.clip((P-a)@ab/(ab@ab),0,1)
        return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
    m=max(ra,rb); return (f,np.minimum(a,b)-m,np.maximum(a,b)+m)
def rbox(c,h,r,taper=0.0):
    c,h=np.array(c,float),np.array(h,float)
    def f(P):
        q=P-c; q=np.array(q); q[...,0]=q[...,0]*(1+taper*q[...,1]/h[1])
        d=np.abs(q)-(h-r)
        return np.linalg.norm(np.maximum(d,0),axis=-1)+np.minimum(d.max(-1),0)-r
    e=h*np.array((1+abs(taper),1,1)); return (f,c-e,c+e)
def torus(c,R,r,axis=2):
    c=np.array(c,float); o=[i for i in range(3) if i!=axis]
    def f(P):
        q=P-c; l=np.hypot(q[...,o[0]],q[...,o[1]])-R
        return np.hypot(l,q[...,axis])-r
    e=np.full(3,R+r); e[axis]=r; return (f,c-e,c+e)

def blob(m,mat,prims,k=.02,res=.008,cut=None,uv=None):
    """prims yumusak birlestirilir ve aga donusturulur. cut: (sdf) cikarilir"""
    lo=np.min([p[1] for p in prims],0)-res*3-k; hi=np.max([p[2] for p in prims],0)+res*3+k
    n=np.ceil((hi-lo)/res).astype(int)+1
    ax=[lo[i]+np.arange(n[i])*res for i in range(3)]
    P=np.stack(np.meshgrid(*ax,indexing="ij"),-1).astype(np.float32)
    d=None
    for p in prims:
        e=p[0](P)
        if d is None: d=e
        else:
            h=np.clip(.5+.5*(e-d)/max(k,1e-5),0,1); d=e*(1-h)+d*h-k*h*(1-h)
    for c in (cut or []): d=np.maximum(d,-c[0](P))
    if d.min()>0: return
    V,F,N,_=marching_cubes(d,0,spacing=(res,)*3)
    V=V+lo
    for f in F:
        p=V[f]
        e1,e2=p[1]-p[0],p[2]-p[0]
        nn=np.cross(e1,e2); c=p.mean(0)
        i=np.clip(np.round((c-lo)/res).astype(int),1,n-2)
        g=np.array([d[i[0]+1,i[1],i[2]]-d[i[0]-1,i[1],i[2]],d[i[0],i[1]+1,i[2]]-d[i[0],i[1]-1,i[2]],d[i[0],i[1],i[2]+1]-d[i[0],i[1],i[2]-1]])
        if nn@g<0: p=p[[0,2,1]]
        if uv:
            a_=np.argmax(np.abs(nn)); o_=[(2,1),(0,2),(0,1)][a_]
            t=np.stack([p[:,o_[0]]*uv[0],p[:,o_[1]]*uv[1]],1)
        else: t=[(0,0),(1,0),(1,1)]
        m.tri(mat,p,t,1)

def person(skin="ten",hair="sac_kahve",hair_style="curly",top="kumas_yesil",bottom="kumas_lacivert",shoes="boya_bordo",
           mustache=None,glasses=False,female=False,belly=1.0,chef=False,apron=None,earrings=False,walk=0.0,pose="stand",lips="dudak",seed=1):
    m=Mesh(); r=np.random.default_rng(seed)
    hy=1.43; hz=0.0          # bas merkezi
    sh=1.205 if pose!="sit" else 1.08
    hip=.72
    # --- bacaklar ---
    legs=[]; feet=[]
    for s in (-1,1):
        sw=walk*s*.22
        h=(s*.085,hip,0); knee=(s*.095,.42,sw*.55+abs(walk)*.03); ankle=(s*.10,.09+max(0,-walk*s)*.07,sw*1.15)
        if pose=="sit": knee=(s*.12,hip-.02,.36); ankle=(s*.13,.38,.40)
        legs+=[cap(h,knee,.085*belly**.5,.064),cap(knee,ankle,.064,.048)]
        a=np.array(ankle)
        feet.append([ell(a+(0,-.028,.05),(.063,.048,.118)),ell(a+(0,-.005,-.005),(.056,.056,.06))])
    blob(m,bottom,legs+[ell((0,hip+.02,0),(.155*belly,.11,.12*belly))],.05,.009,uv=(3,3))
    for fp in feet:
        blob(m,shoes,fp,.03,.006)
        c=(fp[0][1]+fp[0][2])/2; blob(m,"beyaz",[ell((c[0],c[1]-.034,c[2]),(.067,.018,.122))],0,.006)
    # --- govde ---
    w=.15 if female else .175
    torso=[ell((0,hip+.14,.01),(.15*belly,.14,.115*belly)),ell((0,sh-.11,0),(w,.15,.11)),cap((-w+.04,sh-.03,0),(w-.04,sh-.03,0),.07)]
    if female: torso+=[ell((s*.062,sh-.12,.065),(.062,.06,.06)) for s in (-1,1)]
    neckcut=[cap((0,sh+.02,.015),(0,sh+.2,.02),.062)]
    vcut=[] if chef else [cap((0,sh+.05,.12),(0,sh-.05,.135),.038,.008)]
    arms=[]; hands=[]
    for s in (-1,1):
        sw=-walk*s*.2
        a=(s*(w-.01),sh-.035,0); e=(s*(w+.085),sh-.26,sw*.5); h=(s*(w+.115),sh-.47,sw+.03)
        if pose=="chef" and s>0: e=(s*(w+.09),sh-.24,.08); h=(s*(w-.02),sh-.2,.3)
        if pose=="ride": e=(s*(w+.09),sh-.2,.16); h=(s*.2,sh-.24,.42)
        if pose=="wave" and s>0: e=(s*(w+.17),sh-.1,.03); h=(s*(w+.19),sh+.14,.07)
        arms+=[cap(a,e,.062,.047),cap(e,np.array(e)*.4+np.array(h)*.6,.047,.04)]
        fa=np.array(e)*.4+np.array(h)*.6
        d=np.array(h)-np.array(e); d/=np.linalg.norm(d); h=np.array(h)
        hp=[cap(fa,h,.028,.033),ell(h+d*.022,(.033,.042,.028))]
        side=np.cross(d,(0,0,1)); side/=np.linalg.norm(side)
        for k in range(4):
            base=h+d*.045+side*(k-1.5)*.017
            hp.append(cap(base,base+d*(.052-abs(k-1.5)*.006)+np.array((0,0,.008)),.0095,.008))
        hp.append(cap(h+d*.012+np.array((-s*.02,0,.012)),h+d*.055+np.array((-s*.04,0,.028)),.012,.009))
        hands.append(hp)
    blob(m,top,torso+arms,.045,.008,cut=neckcut+vcut,uv=(4,3.4))
    for hp in hands: blob(m,skin,hp,.012,.0042)
    if not chef:  # yaka + dugmeler
        for s_ in (-1,1): blob(m,top,[cap((s_*.042,sh+.052,.062),(s_*.062,sh+.012,.099),.012,.004),cap((s_*.042,sh+.052,.062),(s_*.098,sh+.035,.07),.012,.004),cap((s_*.062,sh+.012,.099),(s_*.098,sh+.035,.07),.004)],.022,.004,uv=(4,3.4))
        for k in range(3): blob(m,"beyaz",[ell((0,sh-.12-k*.075,.128 if not female else .125),(.009,.009,.006))],0,.0035)
    else:
        for k in range(4):
            for s in (-1,1): blob(m,"koyu",[ell((s*.04,sh-.06-k*.07,.118),(.01,.01,.007))],0,.0035)
    if apron:
        z=.118*belly
        blob(m,apron,[rbox((0,hip-.04,z+.012),(.135,.175,.022),.018,.1)],0,.007,uv=(3,3))
        blob(m,apron,[rbox((0,hip+.2,z+.006),(.085,.085,.018),.014,.12)],0,.006,uv=(3,3))
        blob(m,apron,[rbox((0,hip+.125,z+.03),(.14,.016,.014),.008)],0,.005)
        blob(m,apron,[cap((s*.07,hip+.27,z+.012),(s*.055,sh+.03,.085),.008) for s in (-1,1)],.004,.0045)
        blob(m,"beyaz",[rbox((0,hip-.06,z+.035),(.075,.045,.006),.005)],0,.004)
    # --- boyun + bas ---
    jaw=.105 if female else .122
    head=[ell((0,hy+.02,-.005),(.138,.152,.138)),ell((0,hy-.055,.028),(jaw,.098,.108)),ell((0,hy-.11,.07),(.05,.04,.045)),
          cap((0,sh,0),(0,hy-.08,.005),.052,.058),
          ell((-.075,hy-.045,.085),(.042,.038,.035)),ell((.075,hy-.045,.085),(.042,.038,.035))]
    nose=[cap((0,hy+.022,.128),(0,hy-.027,.158),.014,.022 if female else .03),ell((-.02,hy-.035,.142),(.016,.013,.016)),ell((.02,hy-.035,.142),(.016,.013,.016))]
    sockets=[ell((s*.052,hy+.012,.142),(.036,.03,.03)) for s in (-1,1)]
    blob(m,skin,head+nose,.022,.0048,cut=sockets)
    for s in (-1,1):
        blob(m,skin,[ell((s*.142,hy-.01,-.005),(.022,.046,.032))],0,.0042,cut=[ell((s*.162,hy-.01,.004),(.014,.028,.018))])
        ex=s*.052; ey=hy+.012
        blob(m,"goz_ak",[ell((ex,ey,.108),(.031,.028,.024))],0,.0032)
        blob(m,"iris",[ell((ex*.96,ey-.002,.1285),(.0165,.0175,.007))],0,.0022)
        blob(m,"siyah",[ell((ex*.95,ey-.002,.134),(.0085,.0092,.0036))],0,.0018)
        blob(m,"goz_isik",[ell((ex*.96+.006,ey+.006,.1372),(.0036,.0036,.0022))],0,.0014)
        # goz kapagi + kirpik
        blob(m,skin,[cap((ex-s*.028,ey+.014,.127),(ex,ey+.025,.136),.0062),cap((ex,ey+.025,.136),(ex+s*.028,ey+.014,.125),.0062)],.006,.003)
        if female: blob(m,"siyah",[cap((ex-s*.026,ey+.012,.134),(ex,ey+.022,.1455),.0032),cap((ex,ey+.022,.1455),(ex+s*.034,ey+.018,.13),.0036,.0015)],.003,.0022)
        t=.0062 if female else .012
        blob(m,"kas_gri" if hair=="sac_gri" else "kas",[cap((ex-s*.026,ey+.05,.14),(ex+s*.006,ey+.056,.144),t*.85,t*.8),cap((ex+s*.006,ey+.056,.144),(ex+s*.036,ey+.044,.13),t*.8,t*.35)],.006,.0028)
    blob(m,lips,[cap((-.036,hy-.066,.128),(0,hy-.072,.14),.006,.009 if female else .007),cap((0,hy-.072,.14),(.036,hy-.066,.128),.009 if female else .007,.006)],.006,.0028)
    if mustache:
        blob(m,mustache,[cap((0,hy-.05,.152),(s*.045,hy-.062,.142),.017,.012) for s in (-1,1)]+[cap((s*.045,hy-.062,.142),(s*.082,hy-.045,.11),.012,.003) for s in (-1,1)],.008,.0035)
    # --- sac ---
    face_cut=[ell((0,hy-.05,.15),(.128,.14,.12))]
    def curls(n,rad,yb,back):
        out=[]
        for i in range(n):
            y=1-2*(i+.5)/n; a=i*2.39996; q=np.sqrt(1-y*y); v=np.array((q*np.cos(a),y,q*np.sin(a)))
            if (v[2]>.45 and v[1]<.72) or v[1]<yb or (v[2]>0 and v[1]<back): continue
            c=np.array((0,hy+.025,-.012))+v*np.array((.15,.163,.15))
            out.append(ell(c+r.normal(0,.006,3),(rad,)*3))
        return out
    if hair_style=="curly": blob(m,hair,curls(230,.031,-.3,.3)+[ell((0,hy+.055,-.02),(.14,.135,.14))],.006,.0055,cut=face_cut)
    if hair_style=="big": blob(m,hair,curls(260,.046,-.75,.35)+[ell((0,hy+.04,-.04),(.165,.155,.14))],.01,.0065,cut=face_cut+[cap((0,sh-.2,.02),(0,hy-.1,.02),.075)])
    if hair_style=="short":
        top_=[] if chef else [cap((x,hy+.168,.05),(x+.06,hy+.15,.1),.026,.012) for x in (-.07,-.035,0,.035)]
        blob(m,hair,[ell((0,hy+.045,-.018),(.15,.14,.148))]+top_,.012,.0055,cut=face_cut+([rbox((0,hy+.27,0),(.3,.14,.3),.001)] if chef else []))
    if hair_style=="bald":
        blob(m,hair,[ell((0,hy+.0,-.022),(.147,.11,.142))],0,.0055,cut=face_cut+[ell((0,hy+.14,.02),(.15,.11,.17)),ell((0,hy-.11,.03),(.16,.07,.16))])
    if hair_style=="pony":
        blob(m,hair,[ell((0,hy+.04,-.016),(.15,.148,.147))]+[cap((.0,hy+.15,.085),(-.12,hy+.04,.09),.028,.015)],.014,.0055,cut=face_cut)
        blob(m,hair,[cap((0,hy+.09,-.15),(0,hy+.02,-.23),.04,.062),cap((0,hy+.02,-.23),(.02,hy-.16,-.22),.062,.016)],.02,.0065)
        blob(m,"tente_kirmizi",[torus((0,hy+.085,-.158),.034,.011,2)],0,.0042)
    if chef:
        blob(m,"beyaz",[cap((0,hy+.13,-.01),(0,hy+.19,-.012),.122,.122)],0,.007,cut=[ell((0,hy+.02,0),(.136,.13,.134))])
        blob(m,"beyaz",[ell((x,hy+.27,z),(.085,.075,.085)) for x,z in ((-.065,0),(.065,0),(0,.055),(0,-.06),(0,0))],.03,.007)
    if glasses:
        g=[torus((s*.058,hy+.012,.157),.042,.0058,2) for s in (-1,1)]+[cap((-.018,hy+.02,.162),(.018,hy+.02,.162),.0048)]
        g+=[cap((s*.098,hy+.018,.152),(s*.146,hy+.012,.0),.0048) for s in (-1,1)]
        blob(m,"gozluk",g,.004,.0026)
    if earrings:
        for s in (-1,1): blob(m,"jant_altin",[torus((s*.148,hy-.085,.0),.026,.0052,0)],0,.003)
    return m

CAST={
 "usta_kemal":lambda:person("ten","sac_siyah","short","kumas_beyaz","kumas_koyu","siyah",mustache="sac_siyah",chef=True,apron="kumas_kirmizi",belly=1.15,pose="chef",seed=1),
 "nermin_teyze":lambda:person("ten","sac_bakir","big","kumas_cicek","kumas_zeytin","boya_bordo",female=True,glasses=True,earrings=True,belly=1.25,lips="dudak_kirmizi",seed=2),
 "emre":lambda:person("ten_koyu","sac_kahve","curly","kumas_kot","kumas_koyu","boya_bordo",walk=.0,pose="wave",seed=3),
 "selin":lambda:person("ten","sac_siyah","pony","kumas_mavi_spor","kumas_koyu","boya_mavi",female=True,walk=.8,lips="dudak_kirmizi",belly=.9,seed=4),
 "riza_amca":lambda:person("ten_koyu","sac_gri","bald","kumas_hardal","kumas_kahve","siyah",mustache="sac_gri",belly=1.3,glasses=False,seed=5),
}
