"""Ozgun, markasiz araclar. On taraf +Z, zemin y=0."""
import numpy as np
from mesh import Mesh

def wheel(m,x,z,r,w,side,rim="jant",spokes=8,mesh_spoke=False):
    n=44
    prof=[(-w/2,r*.70),(-w/2,r*.93),(-w*.36,r),(w*.36,r),(w/2,r*.93),(w/2,r*.70)]
    rings=[[(x+o,r+q*np.sin(t),z+q*np.cos(t)) for t in np.linspace(0,2*np.pi,n+1)] for o,q in prof]
    m.loft("lastik",rings)
    def disc(mat,o,q0,q1,o1=None):
        o1=o if o1 is None else o1
        for i in range(n):
            t0,t1=2*np.pi*i/n,2*np.pi*(i+1)/n
            P=lambda t,q,oo:(x+side*oo,r+q*np.sin(t),z+q*np.cos(t))
            a,b,c,d=P(t0,q0,o),P(t1,q0,o),P(t1,q1,o1),P(t0,q1,o1)
            if side>0: m.quad(mat,a,d,c,b)
            else: m.quad(mat,a,b,c,d)
    disc("koyu",w*.22,0,r*.70); disc(rim,w*.50,r*.60,r*.70); disc("lastik",w*.22,r*.70,r*.70,w*.5)
    for k in range(spokes):
        t=2*np.pi*k/spokes
        for dt in ((-.13,.13) if mesh_spoke else (0,)):
            a=(x+side*w*.46,r,z); b=(x+side*w*.46,r+r*.64*np.sin(t+dt),z+r*.64*np.cos(t+dt))
            m.beam(rim,a,b,r*(.035 if mesh_spoke else .07),6,r*(.02 if mesh_spoke else .045))
    m.beam(rim,(x+side*w*.3,r,z),(x+side*w*.54,r,z),r*.17,10,r*.12)

def interp(tab,z):
    a=np.array(tab,float); return float(np.interp(z,a[:,0],a[:,1]))

def car(paint,belt,bot,half,roof,wheels,r,rim="jant",front="sedan",plate="plaka0",spokes=8,mesh_spoke=False,round_=1.0):
    """belt/half: (z,deger) tablolari; roof=(z_cam_alti_on, z_tavan_on, z_tavan_arka, z_cam_alti_arka, tavan_y)"""
    m=Mesh(); zr,zf=belt[0][0],belt[-1][0]
    ra=r+.06
    def under(z):
        y=bot
        for wz in wheels:
            d=abs(z-wz)
            if d<ra: y=max(y,r+np.sqrt(ra*ra-d*d))
        return y
    zs=set(np.linspace(zr,zf,80))|{p[0] for p in belt}|{p[0] for p in half}
    for wz in wheels: zs|=set(wz+ra*np.cos(np.linspace(0,np.pi,27)))
    z_a,z_b,z_c,z_d,ry=roof
    zs|={z_a,z_d}
    zs=sorted(z for z in zs if zr<=z<=zf)
    rings=[]
    for z in zs:
        w=interp(half,z); b=interp(belt,z); u=under(z); h=b-u
        c=min(.09,h*.3)
        half_pts=[(w*.62,u),(w*.93,u),(w*.985,u+c*.4),(w,u+c),(w*1.012,u+h*.45),(w*1.0,u+h*.66),(w*(1-.018*round_),b-c),(w*(1-.045*round_),b-c*.45),(w*(1-.11*round_),b),(w*.75,b+.012),(w*.55,b+.022),(w*.25,b+.028),(0,b+.03)]
        rings.append([(x,y,z) for x,y in half_pts]+[(-x,y,z) for x,y in half_pts[::-1][1:]])
    m.loft(paint,[r_[::-1] for r_ in rings])
    # on/arka kapaklar
    for ring,fr in ((rings[-1],True),(rings[0],False)):
        c=(0,(ring[0][1]+ring[12][1])/2,ring[0][2])
        for i in range(len(ring)):
            a,b=ring[i],ring[(i+1)%len(ring)]
            m.tri(paint,[c,a,b] if fr else [c,b,a])
    # davlumbaz ici
    for wz in wheels:
        m.box("siyah",0,r*1.15,wz,2*(interp(half,wz)-.3),r*1.1,ra*1.8)
    m.box("siyah",0,bot+.05,(zr+zf)/2,min(p[1] for p in half)*1.2,.08,(zf-zr)*.82)
    # kabin ici
    hb=interp(belt,(z_a+z_d)/2); wc=interp(half,(z_a+z_d)/2)*.86
    m.box("ic",0,hb+.035,(z_a+z_d)/2,wc*1.8,.02,z_a-z_d-.1)
    m.box("koyu",0,hb+.05,z_a-.42,wc*1.6,.07,.18)
    for sx in (-.38,.38):
        for sz,hh in ((z_b-.55,.42),(z_c+.02,.36)):
            m.box("koltuk",sx*wc/.75,hb+hh/2,sz,.4,hh,.13); m.box("koltuk",sx*wc/.75,hb+hh+.07,sz-.01,.2,.12,.09)
    c=np.array((.38*wc/.75,hb+(.1 if front=="sport" else .17),z_a-.6))
    T=np.linspace(0,2*np.pi,17)
    for t0,t1 in zip(T[:-1],T[1:]): m.beam("siyah",c+[.17*np.cos(t0),.17*np.sin(t0),0],c+[.17*np.cos(t1),.17*np.sin(t1),0],.022,6)
    # camlar ve tavan: tek parca yumusak govde
    wb=lambda z:interp(half,z)*(1-.11*round_)
    mid=(z_b+z_c)/2
    def top(z):
        if z>=z_b: t=(z_a-z)/(z_a-z_b); y0=interp(belt,z); return y0+(ry-y0)*(1-(1-t)**(1.25 if front!="kutu" else 1.1))
        if z<=z_c: t=(z-z_d)/(z_c-z_d); y0=interp(belt,z); return y0+(ry-y0)*(1-(1-t)**(1.35 if front!="kutu" else 1.05))
        return ry+.045*np.sin(np.pi*(z-z_c)/(z_b-z_c))
    Z=sorted(set(np.linspace(z_d,z_a,61))|{z_b,z_c,z_b-.07,z_c+.07,mid+.05,mid-.05,z_a-.06,z_d+.06})
    NS,NC,NR=6,4,6
    def ring(z):
        b=interp(belt,z); y=max(top(z),b+.004); w=wb(z); h=y-b; wt=w*(1-.17*min(1,h/(ry-b+1e-6)))
        rc=min(.09,h*.45)
        pts=[(w+(wt-w)*t+.012*np.sin(np.pi*t),b+(h-rc)*t) for t in np.linspace(0,1,NS+1)]
        for a_ in np.linspace(0,np.pi/2,NC+1)[1:]: pts.append((wt-rc+rc*np.cos(a_),y-rc+rc*np.sin(a_)))
        for t in np.linspace(0,1,NR+1)[1:]: pts.append(((wt-rc)*(1-t),y+.022*min(1,h*3)*np.sin(t*np.pi/2)))
        return [(x,yy,z) for x,yy in pts]+[(-x,yy,z) for x,yy in pts[::-1][1:]]
    rings=[ring(z) for z in Z]
    n=len(rings[0])
    def which(i,j):
        z=(Z[i]+Z[i+1])/2; jj=min(j,n-2-j)
        if jj<NS:
            if z>z_a-.05 or z<z_d+.06 or abs(z-mid)<.05 or jj==NS-1: return "siyah" if abs(z-mid)<.05 else paint
            return "cam_arac"
        if jj<NS+NC: return paint
        return paint if z_c+.02<z<z_b-.02 else "cam_arac"
    m.loft(paint,rings,mats=which)
    for sg in (1,-1):
        bz=mid+.02
        # ayna, kapi kolu, fitil
        mx=sg*(wb(z_a)+.13)
        m.beam("siyah",(sg*wb(z_a),interp(belt,z_a)+.04,z_a-.06),(mx,interp(belt,z_a)+.08,z_a-.08),.02,6)
        m.box(paint,mx+sg*.02,interp(belt,z_a)+.11,z_a-.09,.13,.11,.08)
        for dz in (bz-.62,bz+.14):
            if zr+.3<dz<zf-.3: m.box("krom",sg*(interp(half,dz)*.985),interp(belt,dz)-.11,dz,.04,.035,.15)
        z0,z1=wheels[0]+ra+.02,wheels[1]-ra-.02
        for za,zb in zip(np.linspace(z0,z1,9)[:-1],np.linspace(z0,z1,9)[1:]):
            y=lambda z:bot+(interp(belt,z)-bot)*.45
            m.beam("siyah",(sg*(interp(half,za)+.004),y(za),za),(sg*(interp(half,zb)+.004),y(zb),zb),.022,6)
    # tekerler
    for wz in wheels:
        for sg in (1,-1): wheel(m,sg*(interp(half,wz)-.11),wz,r,.22,sg,rim,spokes,mesh_spoke)
    # on ve arka detaylar
    fw=interp(half,zf); rw=interp(half,zr); fb=interp(belt,zf); rb=interp(belt,zr)
    def decal(mat,x,y,z,w,h,front_=True,t=.035): m.box(mat,x,y,z+(t/2 if front_ else -t/2)-(.005 if front_ else -.005),w,h,t)
    if front=="klasik":
        decal("siyah",0,fb-.14,zf,fw*.8,.17)
        for k in range(3): decal("krom",0,fb-.19+k*.052,zf+.02,fw*.76,.012,t=.02)
        for sg in (1,-1): decal("krom",sg*fw*.66,fb-.14,zf,.36,.19); decal("far",sg*fw*.66,fb-.14,zf+.012,.32,.155); decal("sari_isik",sg*fw*.9,fb-.14,zf,.07,.16)
    elif front=="sport":
        for sg in (1,-1):
            decal("siyah",sg*fw*.62,fb-.1,zf,.42,.11); decal("far",sg*fw*.55,fb-.095,zf+.01,.11,.065); decal("far",sg*fw*.76,fb-.095,zf+.01,.11,.065)
            decal("siyah",sg*fw*.66,bot+.14,zf,.34,.15)
        decal("siyah",0,fb-.17,zf,fw*.52,.13); decal("siyah",0,bot+.12,zf,fw*.8,.14)
    else:
        decal("siyah",0,fb-.2,zf,fw*.84,.3)
        for k in range(5): decal("krom",0,fb-.32+k*.06,zf+.02,fw*.78,.016,t=.02)
        for sg in (1,-1):
            for q,mt in ((.14,"siyah"),(.12,"krom"),(.095,"far")):
                T=np.linspace(0,2*np.pi,19); c=(sg*fw*.7,fb-.18,zf+.035+.012*("siyah","krom","far").index(mt))
                for t0,t1 in zip(T[:-1],T[1:]): m.tri(mt,[c,(c[0]+q*np.cos(t0),c[1]+q*np.sin(t0),c[2]),(c[0]+q*np.cos(t1),c[1]+q*np.sin(t1),c[2])])
    for sg in (1,-1):
        decal("siyah",sg*rw*.64,rb-.15,zr,.46,.2,False); decal("kirmizi_isik",sg*rw*.69,rb-.15,zr-.012,.27,.16,False); decal("sari_isik",sg*rw*.46,rb-.15,zr-.012,.09,.16,False)
        m.beam("krom",(sg*rw*.55,bot+.03,zr+.15),(sg*rw*.55,bot+.03,zr-.07),.04,10)
    for z,w,fr in ((zf,fw,True),(zr,rw,False)):
        if front!="kutu": decal("siyah",0,bot+.1,z,w*1.96,.13,fr,.09)
        y=bot+.2 if front!="klasik" else bot+.13
        if not fr: y=rb-.16
        zz=z+(.11 if fr else -.06)
        a,b,c,d=(-.26,y-.06,zz),(.26,y-.06,zz),(.26,y+.06,zz),(-.26,y+.06,zz)
        if fr: m.quad(plate,a,b,c,d)
        else: m.quad(plate,(.26,y-.06,zz),(-.26,y-.06,zz),(-.26,y+.06,zz),(.26,y+.06,zz))
    m.beam("siyah",(0,ry+.03,z_c+.1),(0,ry+.3,z_c-.15),.008,5)
    return m

def sedan(paint="boya_beyaz",rim="jant",plate="plaka0",mesh=False):
    """90'lar tarzi koseli aile sedani"""
    return car(paint,[(-2.12,.90),(-2.02,.93),(-1.35,.94),(.0,.93),(.82,.93),(1.9,.79),(2.08,.74)],.30,
        [(-2.12,.76),(-1.9,.81),(1.6,.81),(2.08,.76)],(.80,.24,-.80,-1.26,1.42),(-1.27,1.33),.31,rim,"klasik",plate,10 if mesh else 7,mesh,.7)
def coupe(paint="boya_mavi"):
    return car(paint,[(-2.2,.86),(-2.0,.97),(-1.3,1.01),(-.2,.93),(.75,.90),(1.6,.80),(2.15,.64),(2.28,.55)],.23,
        [(-2.2,.76),(-1.8,.91),(-.3,.88),(1.3,.93),(1.95,.86),(2.28,.66)],(.78,.02,-.72,-1.52,1.34),(-1.40,1.45),.34,"jant_siyah","sport","plaka2",10,False,1.6)
def suv(paint="boya_beyaz"):
    m=car(paint,[(-2.12,1.22),(-1.0,1.24),(.95,1.24),(1.05,1.18),(2.05,1.11),(2.14,1.02)],.46,
        [(-2.12,.93),(2.14,.93)],(1.0,.72,-1.95,-2.05,1.93),(-1.38,1.48),.42,"jant_siyah","kutu","plaka3",9,False,.25)
    # far, izgara ustte; arka stepne, camurluk, basamak
    for sg in (1,-1):
        for wz in (-1.38,1.48):
            T=np.linspace(.05,np.pi-.05,10)
            rings=[[(sg*x,.42+q*np.sin(t),wz+q*np.cos(t)) for t in T] for x,q in ((.9,.50),(1.02,.50),(1.02,.58),(.9,.58))]
            m.loft("koyu",rings,g=0)
        m.box("koyu",sg*.95,.43,.05,.2,.07,1.7)
    for q0,q1,z,mt in ((0,.36,-2.34,"beyaz"),(.36,.43,-2.34,"lastik")):
        T=np.linspace(0,2*np.pi,25)
        for t0,t1 in zip(T[:-1],T[1:]):
            P=lambda t,q,zz=z:(q*np.cos(t)+.12,1.08+q*np.sin(t),zz)
            m.quad(mt,P(t0,q0),P(t0,q1),P(t1,q1),P(t1,q0))
            m.quad("lastik",P(t0,.43),P(t0,.43,-2.14),P(t1,.43,-2.14),P(t1,.43))
    return m

def scooter():
    m=Mesh(); P="boya_scooter"
    for z in (-.62,.68):
        r=.23; n=22
        prof=[(-.06,r*.6),(-.065,r*.92),(0,r),(.065,r*.92),(.06,r*.6)]
        m.loft("lastik",[[(o,r+q*np.sin(t),z+q*np.cos(t)) for t in np.linspace(0,2*np.pi,n+1)] for o,q in prof])
        m.beam("jant",(-.05,r,z),(.05,r,z),r*.62,18); m.beam("krom",(-.07,r,z),(.07,r,z),.04,8)
    def body(sect,mat=P):
        rings=[]
        for z,yc,w,h in sect:
            rings.append([(w*np.sign(np.cos(t))*abs(np.cos(t))**.7,yc+h*np.sign(np.sin(t))*abs(np.sin(t))**.7,z) for t in np.linspace(0,2*np.pi,21)][:-1])
        m.loft(mat,rings,closed=True)
        for ring,fr in ((rings[0],False),(rings[-1],True)):
            c=np.mean(ring,0)
            for i in range(20):
                a,b=ring[i],ring[(i+1)%20]; m.tri(mat,[c,a,b] if fr else [c,b,a])
    body([(-.98,.52,.04,.05),(-.86,.52,.19,.15),(-.62,.50,.25,.21),(-.32,.49,.23,.2),(-.1,.43,.13,.1)])
    body([(-.2,.27,.2,.04),(.42,.27,.2,.04)],"koyu")
    for i in range(6):  # on siper
        pass
    body([(.36,.34,.07,.08),(.46,.52,.24,.27),(.5,.78,.17,.2),(.53,.92,.07,.07)])
    body([(.48,.47,.03,.03),(.58,.50,.11,.05),(.72,.50,.11,.05),(.86,.42,.04,.04)])
    m.beam(P,(0,.5,.66),(0,1.02,.5),.045,10)
    body([(.40,1.05,.06,.05),(.47,1.07,.14,.09),(.56,1.06,.09,.07)])
    for sg in (1,-1):
        m.beam("krom",(sg*.1,1.07,.48),(sg*.33,1.09,.42),.018,8); m.beam("siyah",(sg*.29,1.085,.43),(sg*.38,1.095,.40),.028,8)
        m.beam("krom",(sg*.24,1.09,.45),(sg*.3,1.24,.45),.008,6); m.box("krom",sg*.31,1.26,.45,.09,.06,.025)
    m.beam("far",(0,1.07,.55),(0,1.07,.60),.065,14); m.beam("krom",(0,1.07,.54),(0,1.07,.58),.08,14)
    body([(-.66,.74,.12,.05),(-.45,.76,.15,.055),(-.12,.74,.08,.045)],"ahsap")
    m.beam("krom",(.17,.3,-.35),(.17,.28,-.92),.045,10)
    m.box("kutu",0,1.02,-.82,.5,.44,.44,uvs=None); m.box("koyu",0,1.26,-.82,.52,.05,.46); m.box("demir",0,.76,-.82,.4,.06,.42)
    m.box("kirmizi_isik",0,.55,-.99,.09,.06,.03)
    return m

ALL={"sedan_beyaz":lambda:sedan("boya_beyaz","jant","plaka0"),"sedan_lacivert":lambda:sedan("boya_lacivert","jant_altin","plaka1",True),
     "coupe_mavi":coupe,"arazi_beyaz":suv,"kurye_motoru":scooter}
