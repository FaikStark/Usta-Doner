"""Turk mahallesi: apartman, dukkan, sokak parcalari. Binalarin on yuzu +Z'ye bakar, taban merkezi on cephede (z=0)."""
import numpy as np
from mesh import Mesh
rng=np.random.default_rng(11)

def face(m,mat,x0,x1,y0,y1,z,tile=None):
    uv=[(0,0),(1,0),(1,1),(0,1)] if tile is None else [(x0/tile,y0/tile),(x1/tile,y0/tile),(x1/tile,y1/tile),(x0/tile,y1/tile)]
    m.quad(mat,(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),uv)

def window(m,x,y,z,w=1.1,h=1.3,kind=None,sill=True,shut=False):
    kind=kind or ("cam","perde","panjur","cam","perde","isik")[rng.integers(6)]
    face(m,"pencere_"+kind,x-w/2,x+w/2,y,y+h,z+.012)
    for dx in (-w/2,w/2): m.box("beyaz",x+dx,y+h/2,z+.05,.07,h+.07,.1)
    m.box("beyaz",x,y+h+.02,z+.05,w+.07,.07,.1)
    if sill: m.box("beyaz",x,y-.04,z+.09,w+.2,.08,.18)

def railing(m,x0,x1,y,z0,z1):
    pts=[(x0,z0),(x0,z1),(x1,z1),(x1,z0)]
    for (ax,az),(bx,bz) in zip(pts[:-1],pts[1:]):
        m.beam("demir",(ax,y+.95,az),(bx,y+.95,bz),.03,6); m.beam("demir",(ax,y+.12,az),(bx,y+.12,bz),.02,4)
        n=max(1,int(np.hypot(bx-ax,bz-az)/.14))
        for k in range(n+1):
            x,z=ax+(bx-ax)*k/n,az+(bz-az)*k/n; m.box("demir",x,y+.5,z,.025,.92,.025,skip=('+y','-y'))

def plant(m,x,y,z):
    m.beam("saksi",(x,y,z),(x,y+.16,z),.09,8,.12)
    for a in (0,60,120): leafcard(m,x,y+.3,z,.34,a)
    if rng.random()<.5: m.box("kirmizi_isik",x+.05,y+.34,z+.08,.06,.06,.06)

def leafcard(m,x,y,z,s,rot,tilt=0):
    c,sn=np.cos(np.radians(rot)),np.sin(np.radians(rot))
    r=np.array([c,0,sn])*s/2; u=np.array([-sn*np.sin(tilt),np.cos(tilt),c*np.sin(tilt)])*s/2; p=np.array([x,y,z])
    m.quad("yaprak",p-r-u,p+r-u,p+r+u,p-r+u)

def balcony(m,x,y,w=2.6,d=.9,z=0):
    m.box("beyaz",x,y-.08,z+d/2,w,.16,d); railing(m,x-w/2+.04,x+w/2-.04,y,z+.02,z+d-.04)
    for dx in (-w/2+.3,w/2-.3):
        if rng.random()<.65: plant(m,x+dx,y,z+d-.22)
    if rng.random()<.35:  # camasir
        m.beam("metal",(x-w/2+.1,y+1.25,z+d-.1),(x+w/2-.1,y+1.25,z+d-.1),.008,4)
        for k in range(4):
            cx=x-w/2+.4+k*.55; c=("boya_bordo","beyaz","boya_mavi","boya_scooter")[rng.integers(4)]
            face(m,c,cx-.18,cx+.18,y+.72,y+1.25,z+d-.1)

def ac(m,x,y,z=0):
    m.box("klima",x,y,z+.16,.8,.52,.3)
    T=np.linspace(0,2*np.pi,15)
    for t0,t1 in zip(T[:-1],T[1:]): m.tri("demir",[(x-.12,y,z+.316),(x-.12+.2*np.cos(t0),y+.2*np.sin(t0),z+.316),(x-.12+.2*np.cos(t1),y+.2*np.sin(t1),z+.316)])
    for k in range(5): m.box("metal",x+.27,y-.14+k*.07,z+.316,.14,.015,.005)

def awning(m,mat,x0,x1,y,z=0,depth=1.25,drop=.5):
    u=(x1-x0)/1.2
    m.quad(mat,(x0,y-drop,z+depth),(x1,y-drop,z+depth),(x1,y,z+.02),(x0,y,z+.02),[(0,0),(u,0),(u,1),(0,1)])
    n=int((x1-x0)/.3); w=(x1-x0)/n
    for i in range(n):
        a=x0+i*w; u0,u1=u*i/n,u*(i+1)/n
        m.quad(mat,(a,y-drop-.2,z+depth),(a+w,y-drop-.2,z+depth),(a+w,y-drop,z+depth),(a,y-drop,z+depth),[(u0,0),(u1,0),(u1,1),(u0,1)])
        m.tri(mat,[(a,y-drop-.2,z+depth),(a+w/2,y-drop-.3,z+depth),(a+w,y-drop-.2,z+depth)],[(u0,0),((u0+u1)/2,0),(u1,0)])
    for x in (x0+.05,x1-.05): m.beam("demir",(x,y-.55,z),(x,y-drop-.02,z+depth-.05),.018,5)

def shopfront(m,kind,x0,x1,awn="tente_kirmizi",closed=False):
    """zemin kat dukkani, 3.4 m"""
    w=x1-x0; cx=(x0+x1)/2
    if closed: face(m,"kepenk",x0+.2,x1-1.35,.35,2.55,.02)
    elif kind=="doner": interior(m,x0+.2,x1-1.35)
    else: shop_interior(m,kind,x0+.2,x1-1.35)
    face(m,"kapi_dukkan",x1-1.25,x1-.25,.02,2.55,.02)
    m.box("koyu",(x0+.2+x1-1.35)/2,.18,.07,w-1.55,.36,.14)
    for x in (x0+.17,x1-1.3,x1-.2): m.box("koyu",x,1.3,.06,.1,2.6,.12)
    m.box("koyu",cx,2.62,.07,w-.3,.12,.14)
    face(m,"tabela_"+kind,x0+.15,x1-.15,2.72,2.72+min(.66,(w-.3)/6.4),.16); m.box("koyu",cx,2.72+min(.66,(w-.3)/6.4)/2,.08,w-.24,min(.7,(w-.24)/6.3),.14)
    if awn and not closed: awning(m,awn,x0+.25,x1-.25,2.7,.17,1.1,.3)

def crate(m,x,y,z):
    for k in range(3): m.box("ahsap",x,y+.04+k*.09,z,.42,.06,.36)
    for a in (-.12,0,.12):
        for b in (-.09,.09): m.beam("cimen",(x+a,y+.2,z+b),(x+a,y+.33,z+b),.035,7,.018)

def goods(m,kind,x0):
    """dukkan onu esyalari"""
    if kind=="manav":
        cols=("kirmizi_isik","sari_isik","cimen","sari","boya_bordo")
        for i in range(4):
            x=x0+.55+i*.7; m.box("ahsap",x,.28,.75,.62,.56,.55)
            for k in range(22): m.box(cols[i%5],x+rng.uniform(-.24,.24),.6+rng.uniform(0,.08),.75+rng.uniform(-.2,.2),.11,.11,.11)
    if kind in ("cay","doner"):
        for x in (x0+1.0,x0+3.0):
            m.beam("demir",(x,0,1.6),(x,.62,1.6),.03,6); m.beam("kirmizi_isik" if kind=="doner" else "ahsap",(x,.62,1.6),(x,.68,1.6),.4,16)
            for dx in (-.65,.65):
                m.box("ahsap",x+dx,.4,1.6,.34,.05,.34); m.box("ahsap",x+dx*1.24,.68,1.6,.04,.5,.34)
                for a in (-.13,.13):
                    for b in (-.13,.13): m.box("demir",x+dx+a,.2,1.6+b,.03,.4,.03)
    if kind=="bakkal":
        for i in range(3):
            for j in range(3-i): crate(m,x0+.5+j*.46+i*.23,i*.3,.55)

def apartment(wall,floors=4,width=9,depth=7,shops=(("bakkal","tente_kirmizi"),),roof=True,goods_=True):
    m=Mesh(); G=3.5; F=3.0; H=G+floors*F; h=width/2
    face(m,wall,-h,h,0,H,0,4)
    for x,d in ((h,1),(-h,-1)):
        m.quad(wall,(x,0,0 if d>0 else -depth),(x,0,-depth if d>0 else 0),(x,H,-depth if d>0 else 0),(x,H,0 if d>0 else -depth),[(0,0),(depth/4,0),(depth/4,H/4),(0,H/4)])
        for f in range(floors):
            for z in (-depth*.3,-depth*.7):
                k=("cam","perde","panjur")[rng.integers(3)]; y=G+f*F+.8
                m.quad("pencere_"+k,(x+d*.02,y,z+d*.45),(x+d*.02,y,z-d*.45),(x+d*.02,y+1.2,z-d*.45),(x+d*.02,y+1.2,z+d*.45))
                m.box("beyaz",x+d*.05,y-.04,z,.14,.08,1.05)
    face(m,wall,-h,h,0,H,-depth,4)
    # dukkanlar
    sw=width/len(shops)
    for i,s in enumerate(shops):
        x0=-h+i*sw
        if s is None:
            face(m,"kapi_apartman",x0+sw/2-.75,x0+sw/2+.75,0,2.6,.02); m.box("beyaz",x0+sw/2,2.75,.3,2.1,.14,.6)
            for dx in (-.82,.82): m.box("beyaz",x0+sw/2+dx,1.32,.05,.14,2.65,.1)
        else:
            shopfront(m,s[0],x0,x0+sw,s[1],closed=len(s)>2)
            if goods_ and len(s)==2: goods(m,s[0],x0)
    m.box("beyaz",0,G+.02,.08,width+.12,.16,.16)
    cols=max(2,int(width/2.9)); cw=width/cols
    bal=[i for i in range(cols) if (i%2==1 if cols>2 else i==0)]
    for f in range(floors):
        y=G+f*F
        for i in range(cols):
            x=-h+cw*(i+.5)
            if i in bal:
                window(m,x,y+.18,0,1.5,2.2,sill=False); balcony(m,x,y+.18,min(cw-.3,2.6))
            else:
                window(m,x,y+.85,0)
                if rng.random()<.4: ac(m,x+(.2 if rng.random()<.5 else -.2),y+.42)
                if rng.random()<.25: plant(m,x+.3,y+.85,.12)
        m.box("beyaz",0,y+F+.02,.03,width+.04,.07,.06)
    for x in (-h+.12,h-.12): m.beam("metal",(x,0,.09),(x,H,.09),.05,6)
    # cati
    m.box("beyaz",0,H+.1,-depth/2,width+.4,.2,depth+.4)
    if roof:
        o=.35; rh=1.5; y=H+.2
        A,B,C,D=(-h-o,y,o),(h+o,y,o),(h+o,y,-depth-o),(-h-o,y,-depth-o)
        R0,R1=(-h+1.6,y+rh,-depth/2),(h-1.6,y+rh,-depth/2)
        u=width/2.5
        m.quad("kiremit",A,B,R1,R0,[(0,0),(u,0),(u*.85,1.6),(u*.15,1.6)]); m.quad("kiremit",C,D,R0,R1,[(0,0),(u,0),(u*.85,1.6),(u*.15,1.6)])
        m.tri("kiremit",[B,C,R1],[(0,0),(3,0),(1.5,1.6)]); m.tri("kiremit",[D,A,R0],[(0,0),(3,0),(1.5,1.6)])
        for x in (-h+2.2,h-2.6):
            m.box("tugla",x,H+1.5,-depth*.3,.6,1.3,.6,uvs=1.5); m.box("koyu",x,H+2.2,-depth*.3,.72,.1,.72)
        # canak anten
        for x in (-1.0,1.7):
            m.beam("metal",(x,H+1.0,-1.8),(x,H+1.7,-1.8),.03,5)
            c=np.array((x,H+1.85,-1.72)); T=np.linspace(0,2*np.pi,17)
            for t0,t1 in zip(T[:-1],T[1:]): m.tri("beyaz",[c,c+(.4*np.cos(t0),.4*np.sin(t0),.12),c+(.4*np.cos(t1),.4*np.sin(t1),.12)])
    return m

def warehouse(mat="sac_gri",w=12,h=4.6,d=8,sign=None):
    m=Mesh(); x=w/2
    face(m,mat,-x,x,0,h,0,3)
    for sx,s in ((x,1),(-x,-1)):
        m.quad(mat,(sx,0,0 if s>0 else -d),(sx,0,-d if s>0 else 0),(sx,h,-d if s>0 else 0),(sx,h,0 if s>0 else -d),[(0,0),(d/3,0),(d/3,h/3),(0,h/3)])
        m.tri(mat,[(sx,h,0),(sx,h,-d),(sx,h+1.2,-d/2)])
    m.quad("sac_gri",(-x-.2,h,.3),(x+.2,h,.3),(x+.2,h+1.25,-d/2),(-x-.2,h+1.25,-d/2),[(0,0),(w/3,0),(w/3,1.6),(0,1.6)])
    m.quad("sac_gri",(x+.2,h,-d-.3),(-x-.2,h,-d-.3),(-x-.2,h+1.25,-d/2),(x+.2,h+1.25,-d/2))
    for cx in (-w/4,w/4): face(m,"kepenk",cx-1.7,cx+1.7,0,3.1,.03); m.box("koyu",cx,3.2,.08,3.6,.18,.16)
    m.box("tugla",0,.3,.05,.5,.6,.1)
    if sign: face(m,sign,-2.4,2.4,3.4,4.4,.12)
    return m

def tree(s=1.0):
    m=Mesh()
    m.beam("govde",(0,0,0),(0,2.1*s,0),.16*s,9,.10*s)
    for a in range(0,360,72):
        t=np.radians(a); m.beam("govde",(0,1.9*s,0),(.8*s*np.cos(t),2.9*s,.8*s*np.sin(t)),.07*s,6,.03*s)
    c=np.array((0,3.4*s,0))
    for _ in range(190):
        v=rng.normal(size=3); v/=np.linalg.norm(v); p=c+v*rng.random()**.35*np.array((1.45,1.2,1.45))*s
        leafcard(m,*p,.8*s,rng.random()*360,rng.uniform(-.9,.9))
    m.box("bordur_b",0,.06,0,1.1,.12,1.1); m.box("toprak",0,.13,0,.9,.03,.9)
    return m

def lamp():
    m=Mesh()
    m.beam("koyu",(0,0,0),(0,.5,0),.13,10,.09); m.beam("koyu",(0,.5,0),(0,5.2,0),.075,10,.055)
    m.beam("koyu",(0,5.2,0),(0,5.45,1.1),.045,8); m.box("koyu",0,5.45,1.35,.36,.14,.62); m.box("lamba",0,5.37,1.37,.26,.03,.46)
    return m

def curb(x0,x1,z,h=.17):
    m=Mesh(); x=x0; i=0
    while x<x1-1e-6:
        w=min(.6,x1-x); m.box("bordur_k" if i%2 else "bordur_b",x+w/2,h/2,z,w,h,.22,skip=('-y',)); x+=w; i+=1
    return m

def ground(mat,x0,x1,z0,z1,y=0,tile=4.0):
    m=Mesh(); nx=max(1,int((x1-x0)/8)); nz=max(1,int((z1-z0)/8))
    xs=np.linspace(x0,x1,nx+1); zs=np.linspace(z0,z1,nz+1)
    for a,b in zip(xs[:-1],xs[1:]):
        for c,d in zip(zs[:-1],zs[1:]):
            m.quad(mat,(a,y,d),(b,y,d),(b,y,c),(a,y,c),[(a/tile,-d/tile),(b/tile,-d/tile),(b/tile,-c/tile),(a/tile,-c/tile)])
    return m

def mark(x,z,w,d,mat="cizgi",y=.015):
    m=Mesh(); m.quad(mat,(x-w/2,y,z+d/2),(x+w/2,y,z+d/2),(x+w/2,y,z-d/2),(x-w/2,y,z-d/2)); return m

def bench():
    m=Mesh()
    for k in range(3): m.box("ahsap",0,.45,-.14+k*.14,1.6,.05,.12); m.box("ahsap",0,.62+k*.14,-.24-k*.02,1.6,.11,.04)
    for x in (-.7,.7): m.box("demir",x,.22,0,.07,.45,.4); m.box("demir",x,.7,-.26,.07,.55,.05)
    return m

def gate(w=9):
    m=Mesh()
    for x in (-w/2,w/2):
        m.box("siva_yesil",x,2.3,0,.34,4.6,.34,uvs=4)
        for k in range(4): m.box("sari" if k%2==0 else "koyu",x,.15+k*.25,0,.46,.25,.46)
    m.box("boya_gri",0,4.95,0,w+.6,.95,.18)
    face(m,"tabela_sanayi",-w/2,w/2,4.52,5.38,.11)
    return m

def solar(m,x,y,z):
    """catida gunes enerjili su deposu"""
    for dx in (-.7,.7):
        for dz in (-.4,.4): m.beam("demir",(x+dx,y,z+dz),(x+dx,y+.6 if dz>0 else y+1.1,z+dz),.03,5)
    m.quad("cam_vitrin" if False else "koyu",(x-.8,y+.55,z+.6),(x+.8,y+.55,z+.6),(x+.8,y+1.15,z-.45),(x-.8,y+1.15,z-.45))
    m.beam("krom",(x-.75,y+1.4,z-.5),(x+.75,y+1.4,z-.5),.3,16)

def spit():
    """dukkan onunde odun atesli doner ocagi"""
    m=Mesh()
    m.box("krom",0,.45,0,.9,.9,.6); m.box("demir",0,1.55,-.24,.82,1.3,.08)
    for k in range(9):
        m.box("kor",0,1.02+k*.125,-.19,.66,.08,.02)
    for x in (-.42,.42): m.box("krom",x,1.55,-.1,.05,1.3,.34)
    m.box("krom",0,2.25,-.05,.95,.12,.55); m.beam("krom",(0,.9,.08),(0,2.2,.08),.018,8)
    T=np.linspace(0,2*np.pi,25)
    prof=[(.98,.1),(1.05,.17),(1.35,.22),(1.7,.27),(1.98,.3),(2.05,.2)]
    meat(m,0,.08,prof,T)
    return m

def ball(m,mat,x,y,z,r,sy=1.0):
    T=np.linspace(0,2*np.pi,17)
    m.loft(mat,[[(x+r*np.sin(p)*np.cos(t),y-r*sy*np.cos(p),z+r*np.sin(p)*np.sin(t)) for t in T] for p in np.linspace(.01,np.pi-.01,9)])

def cone(m,x,z):
    T=np.linspace(0,2*np.pi,25)
    prof=[(1.02,.09),(1.1,.16),(1.4,.21),(1.75,.27),(2.05,.31),(2.13,.18)]
    meat(m,x,z,prof,T)
    m.beam("krom",(x,.9,z),(x,2.3,z),.018,8); m.beam("krom",(x,.95,z),(x,1.0,z),.3,20)

def interior(m,x0,x1):
    """gercek 3B doner vitrini"""
    w=x1-x0
    face(m,"fayans",x0,x1,.35,2.55,.015,1.2)
    for fx in (.14,.36):
        x=x0+w*fx
        m.box("krom",x,1.6,.07,.72,1.25,.08)
        for k in range(8): m.box("kor",x,1.05+k*.15,.12,.6,.07,.02)
        cone(m,x,.34)
    # usta
    x=x0+w*.6
    m.beam("beyaz",(x,.85,.17),(x,1.62,.17),.23,14,.19)
    ball(m,"ten",x,1.83,.19,.15,1.15); ball(m,"sac_kil",x,1.8,.33,.05,.35)
    m.box("sac_kil",x,1.79,.33,.15,.035,.04)
    for dx in (-.055,.055): ball(m,"sac_kil",x+dx,1.87,.32,.018)
    m.beam("beyaz",(x,1.94,.19),(x,2.17,.19),.14,14,.17)
    m.beam("beyaz",(x-.2,1.5,.2),(x-.36,1.22,.42),.065,8); m.beam("beyaz",(x+.2,1.5,.2),(x+.34,1.22,.42),.065,8)
    for dx in (-.36,.34): ball(m,"ten",x+dx,1.2,.44,.055)
    m.box("krom",x-.5,1.27,.46,.34,.035,.02)
    face(m,"menu",x0+w*.73,x0+w*.97,1.15,2.4,.05)
    # tezgah + malzemeler
    m.box("tezgah",(x0+x1)/2,.68,.34,w,.66,.5); m.box("krom",(x0+x1)/2,1.03,.36,w,.05,.6)
    for k,mt in enumerate(("kirmizi_isik","cimen","sari","boya_bordo","cimen")):
        x=x0+w*.68+k*.27
        if x<x1-.15:
            m.box("metal",x,1.09,.45,.24,.07,.24)
            for j in range(14): ball(m,mt,x+rng.uniform(-.08,.08),1.14,.45+rng.uniform(-.08,.08),.035)
    for k in range(9): m.box("lamba",x0+w*(k+.5)/9,2.5,.45,.22,.035,.08)
    face(m,"cam_vitrin",x0,x1,1.06,2.55,.62); face(m,"cam_vitrin",x0,x1,.36,1.0,.62)
    for f in (0,.25,.5,.72,1): m.box("krom",x0+w*f,1.45,.62,.045,2.2,.045)
    for y in (.36,1.04,2.54): m.box("krom",(x0+x1)/2,y,.62,w,.05,.05)
    m.box("koyu",x0,1.45,.32,.06,2.2,.62); m.box("koyu",x1,1.45,.32,.06,2.2,.62)

def meat(m,x,z,prof,T):
    n=len(T)-1
    for (y0,r0),(y1,r1) in zip(prof[:-1],prof[1:]):
        for i in range(n):
            P=lambda k,y,r:(x+r*np.cos(T[k]),y,z+r*np.sin(T[k]))
            u0,u1=2*i/n,2*(i+1)/n
            m.quad("et",P(i,y0,r0),P(i+1,y0,r0),P(i+1,y1,r1),P(i,y1,r1),[(u0,y0),(u1,y0),(u1,y1),(u0,y1)],g=1)

def lowball(m,mat,x,y,z,r,sy=1.0):
    T=np.linspace(0,2*np.pi,9)
    m.loft(mat,[[(x+r*np.sin(p)*np.cos(t),y-r*sy*np.cos(p),z+r*np.sin(p)*np.sin(t)) for t in T] for p in (.02,.8,1.57,2.34,3.12)])
def loaf(m,mat,x,y,z,a,b,c):
    T=np.linspace(0,2*np.pi,11)
    m.loft(mat,[[(x+a*np.cos(p),y+b*np.sin(p)*np.sin(t),z+c*np.sin(p)*np.cos(t)) for t in T] for p in np.linspace(.03,np.pi-.03,7)])
def ring_(m,mat,c,R,r):
    T=np.linspace(0,2*np.pi,15); U=np.linspace(0,2*np.pi,7)
    m.loft(mat,[[(c[0]+(R+r*np.cos(u))*np.cos(t),c[1]+r*np.sin(u),c[2]+(R+r*np.cos(u))*np.sin(t)) for u in U] for t in T])

def shop_interior(m,kind,x0,x1):
    """her dukkan icin gercek 3B vitrin"""
    w=x1-x0; cx=(x0+x1)/2
    wall={"manav":"siva_yesil","kasap":"fayans","firin":"ahsap_cephe","simit":"ahsap_cephe","cay":"siva_krem","berber":"siva_mavi"}.get(kind,"siva_krem")
    face(m,wall,x0,x1,.35,2.55,.015,1.6)
    m.box("koyu",cx,.18,.32,w,.36,.62)
    def shelf(y,d=.3): m.box("ahsap",cx,y,d/2+.02,w-.1,.035,d)
    if kind=="manav":
        cols=["mv_domates","mv_portakal","mv_biber","mv_limon","mv_patlican","mv_elma"]
        for row,(y,z) in enumerate(((.52,.44),(.92,.3),(1.32,.17))):
            n=max(3,int(w/.62))
            for i in range(n):
                x=x0+(i+.5)*w/n; mt=cols[(i+row*2)%6]
                m.box("ahsap",x,y-.06,z,w/n-.05,.1,.3)
                for a in range(6):
                    for b in range(3):
                        lowball(m,mt,x-w/n*.36+a*w/n*.145+rng.uniform(-.012,.012),y+.02+(2-b)*.028+rng.uniform(0,.012),z-.09+b*.085,.045)
                m.box("beyaz",x,y-.03,z+.17,.14,.09,.012)
        for x in np.arange(x0+.35,x1-.2,.55):
            for k in range(5): m.beam("mv_limon",(x+(k-2)*.04,2.2,.3),(x+(k-2)*.075,1.95,.36),.026,7,.012)
    elif kind=="kasap":
        m.beam("krom",(x0,2.3,.3),(x1,2.3,.3),.022,8)
        for x in np.arange(x0+.3,x1-.15,.42):
            m.beam("krom",(x,2.3,.3),(x,2.12,.3),.008,5)
            if int(x*10)%3:
                loaf(m,"et_cig",x,1.72,.3,.13,.1,.09); loaf(m,"et_cig",x,1.95,.3,.07,.17,.06); loaf(m,"yag",x+.02,1.75,.37,.05,.06,.02)
            else:
                for k in range(4): ring_(m,"et_cig",(x+(k%2)*.02,2.06-k*.13,.3),.05,.035)
        m.box("krom",cx,.7,.4,w-.05,.3,.4); m.box("beyaz",cx,.87,.4,w-.1,.03,.4)
        for x in np.arange(x0+.2,x1-.1,.3):
            for k in range(3): loaf(m,"et_cig",x+rng.uniform(-.03,.03),.93,.27+k*.12,.11,.04,.05)
    elif kind in("firin","simit"):
        for i,y in enumerate((.78,1.24,1.7)):
            shelf(y,.42)
            for x in np.arange(x0+.22,x1-.15,.34 if kind=="firin" else .3):
                if kind=="firin" or i==2: loaf(m,"ekmek",x,y+.08,.25+rng.uniform(-.03,.03),.14,.07,.085)
                else:
                    for k in range(4): ring_(m,"ekmek",(x,y+.045+k*.052,.26),.085,.027)
        for x in np.arange(x0+.3,x1-.2,.4): loaf(m,"ekmek",x,2.05,.2,.16,.09,.1)
    elif kind in("bakkal","eczane"):
        for y in (.5,.95,1.4,1.85):
            shelf(y)
            x=x0+.12
            while x<x1-.16:
                bw=rng.uniform(.07,.16); hh=rng.uniform(.14,.34)
                mt=["mv_domates","mv_portakal","mv_biber","mv_limon","boya_mavi","beyaz","mv_patlican"][rng.integers(7)] if kind=="bakkal" else ["beyaz","boya_scooter","boya_mavi","beyaz"][rng.integers(4)]
                if rng.random()<.45: m.beam(mt,(x+bw/2,y+.02,.17),(x+bw/2,y+.02+hh,.17),bw*.42,10); m.beam("krom",(x+bw/2,y+.02+hh,.17),(x+bw/2,y+.06+hh,.17),bw*.18,8)
                else: m.box(mt,x+bw/2,y+.02+hh/2,.17,bw,hh,.18); m.box("beyaz",x+bw/2,y+.02+hh*.55,.262,bw*.8,hh*.3,.004)
                x+=bw+.025
    elif kind=="berber":
        for x in np.arange(x0+.6,x1-.4,1.1):
            m.box("ahsap",x,1.65,.04,.7,.95,.03); face(m,"ayna",x-.3,x+.3,1.22,2.08,.062)
            m.beam("krom",(x,.36,.36),(x,.78,.36),.05,10); m.box("deri",x,.82,.36,.46,.12,.34); m.box("deri",x,1.14,.2,.44,.56,.1); m.box("deri",x,1.48,.2,.22,.14,.08)
        shelf(1.08,.22)
        for x in np.arange(x0+.15,x1-.1,.17): m.beam(["boya_mavi","mv_domates","beyaz"][rng.integers(3)],(x,1.1,.12),(x,1.1+rng.uniform(.1,.2),.12),.035,8)
    elif kind=="cay":
        for x in np.arange(x0+.55,x1-.3,1.0):
            m.beam("demir",(x,.36,.36),(x,.82,.36),.03,6); m.beam("kirmizi_isik",(x,.82,.36),(x,.86,.36),.26,18)
            for dx in (-.09,.09):
                m.beam("cay",(x+dx,.875,.38),(x+dx,.975,.38),.028,10,.036); m.beam("beyaz",(x+dx,.86,.38),(x+dx,.875,.38),.055,12)
        shelf(1.45,.34); m.beam("krom",(cx,1.47,.18),(cx,1.95,.18),.17,16); m.beam("krom",(cx,1.95,.18),(cx,2.12,.18),.09,12,.05)
        for x in np.arange(x0+.2,x1-.15,.2):
            if abs(x-cx)>.3: m.beam("cay",(x,1.47,.18),(x,1.58,.18),.03,8,.038)
    else:
        m.beam("demir",(x0+.1,2.2,.3),(x1-.1,2.2,.3),.014,6)
        for i,x in enumerate(np.arange(x0+.3,x1-.2,.36)):
            mt=["kumas_cicek","kumas_kirmizi","kumas_kot","kumas_hardal","kumas_zeytin"][i%5]
            loaf(m,mt,x,1.62,.3,.15,.34,.08); m.beam(mt,(x-.13,1.93,.3),(x-.22,1.45,.3),.045,8,.03); m.beam(mt,(x+.13,1.93,.3),(x+.22,1.45,.3),.045,8,.03)
    for k in range(max(2,int(w/.8))): m.box("lamba",x0+w*(k+.5)/max(2,int(w/.8)),2.5,.42,.3,.03,.1)
    face(m,"cam_vitrin",x0,x1,.36,2.55,.62)
    for f in (0,.34,.67,1): m.box("krom",x0+w*f,1.45,.62,.04,2.2,.04)
    for y in (.36,2.54): m.box("krom",cx,y,.62,w,.05,.05)
    for x in (x0,x1): m.box("koyu",x,1.45,.32,.05,2.2,.62)

def modern(wall,floors,width=9.5,depth=7,shop=("kasap","tente_kirmizi"),raw=False,balc=False):
    """yeni cepheler: genis perdeli pencereli / ham tugla / ahsap kapli"""
    m=Mesh(); G=3.5; F=3.0; H=G+floors*F; h=width/2
    face(m,wall,-h,h,0,H,0,3.2)
    side="tugla" if wall in("serit","tugla","ahsap_cephe") else wall
    for x,d in ((h,1),(-h,-1)):
        m.quad(side,(x,0,0 if d>0 else -depth),(x,0,-depth if d>0 else 0),(x,H,-depth if d>0 else 0),(x,H,0 if d>0 else -depth),[(0,0),(depth/3.2,0),(depth/3.2,H/3.2),(0,H/3.2)])
    face(m,side,-h,h,0,H,-depth,3.2)
    if shop:
        shopfront(m,shop[0],-h,h-2.0,shop[1])
        face(m,"kapi_apartman",h-1.55,h-.35,0,2.6,.02); m.box("siva_krem",h-.95,2.78,.32,1.8,.16,.66,uvs=3)
        for k in range(3): m.box("bordur_b",h-.95,.04+k*.0,.34+k*.0,1.6,.08,.5)
    for f in range(floors):
        y=G+f*F
        m.box("briket" if raw else "beyaz",0,y+.02,.07,width+.06,.14,.14,uvs=3 if raw else None)
        n=3 if width>9 else 2
        for i in range(n):
            x=-h+width/n*(i+.5); ww=width/n-.7
            if raw:
                m.box("siyah",x,y+1.55,.0,1.25,1.5,.04); m.box("briket",x,y+.76,.06,1.45,.09,.12); m.box("briket",x,y+2.34,.06,1.45,.09,.12)
            elif wall=="serit":
                face(m,"pencere_genis",x-ww/2,x+ww/2,y+.55,y+2.45,.02)
                for dx in (-ww/2,ww/2): m.box("koyu",x+dx,y+1.5,.05,.07,1.96,.08)
                m.box("krom",x,y+1.3,.16,ww,.04,.04)
            else:
                window(m,x,y+.8,0,1.0,1.55,"perde")
                for dx in (-.68,.68): m.box("ahsap",x+dx,y+1.58,.05,.24,1.55,.06)
    m.box("beyaz" if not raw else "briket",0,H+.1,-depth/2,width+.3,.2,depth+.3)
    solar(m,-1.5,H+.5,-1.6)
    return m
