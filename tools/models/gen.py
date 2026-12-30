"""Prosedurel mahalle: tohumdan (seed) sehir uretir."""
import numpy as np
import cars,city
from mesh import Mesh

WALLS=["siva_krem","siva_somon","siva_sari","siva_gri","siva_mavi","siva_yesil","tugla"]
SHOPS=["berber","kasap","manav","bakkal","firin","cay","terzi","eczane","simit"]
AWN=["tente_kirmizi","tente_yesil","tente_mavi","tente_turuncu"]

class City:
    def __init__(s,seed=42):
        s.rng=np.random.default_rng(seed); city.rng=np.random.default_rng(seed+1); s.meshes=[]
        r=s.rng
        s.blds=[]
        for i in range(14):
            w=float(r.choice([7.5,9,10])); fl=int(r.integers(2,6)); wall=WALLS[i%len(WALLS)]
            n=1 if w<8 else 2
            shops=tuple((str(r.choice(SHOPS)),str(r.choice(AWN))) if r.random()<.8 else (str(r.choice(SHOPS)),None,True) for _ in range(n))
            if r.random()<.3: shops=shops[:1]+(None,)
            m=city.apartment(wall,fl,w,7,shops,roof=r.random()<.65)
            if r.random()<.75:
                H=3.5+fl*3+.2
                for k in range(int(r.integers(1,3))): city.solar(m,float(r.uniform(-w/2+1.2,w/2-1.2)),H+(.55),float(-r.uniform(1,2)))
            s.blds.append((w,m))
        s.cars=[cars.sedan("boya_beyaz","jant","plaka0"),cars.sedan("boya_lacivert","jant_altin","plaka1",True),cars.coupe(),cars.suv(),
                cars.sedan("boya_bordo","jant","plaka2"),cars.sedan("boya_gri","jant_siyah","plaka3")]
        s.trees=[city.tree(1.0),city.tree(1.2),city.tree(.85)]
        s.lamp=city.lamp()
    def put(s,o,x=0,z=0,rot=0,y=0):
        m=Mesh(); m.add(o,(x,y,z),rot); s.meshes.append(m)
    def add(s,m): s.meshes.append(m)

    def row(s,x0,x1,z,rot):
        """x0..x1 araligina bina dizer"""
        x=x0; last=-1
        while x1-x>7.4:
            while True:
                i=int(s.rng.integers(len(s.blds)))
                if i!=last and s.blds[i][0]<=x1-x: break
                if x1-x<9: i=next(k for k,b in enumerate(s.blds) if b[0]<=x1-x); break
            w,m=s.blds[i]; last=i
            s.put(m,x+w/2,z,rot); x+=w+.05

    def block(s,x0,x1,z0,z1,kind):
        add=s.add; r=s.rng
        add(city.ground("kaldirim",x0,x1,z0,z1,.15,2.2))
        add(city.curb(x0,x1,z1)); add(city.curb(x0,x1,z0))
        for x,a,b in ((x0,z0,z1),(x1,z0,z1)):
            c=city.curb(-(b-a)/2,(b-a)/2,0); s.put(c,x,(a+b)/2,90)
        i0,i1,j0,j1=x0+3,x1-3,z0+3,z1-3
        if kind=="konut":
            s.row(i0,i1,j1,0); s.row(i0,i1,j0,180)
        elif kind=="otopark":
            add(city.ground("asfalt",i0,i1,j0,j1,.17,5))
            for x in np.arange(i0+2,i1-1.5,3.3):
                add(city.mark(x,j0+3.4,.13,5.2,y=.19)); add(city.mark(x,j1-3.4,.13,5.2,y=.19))
            for x in np.arange(i0+3.65,i1-2,3.3):
                for z,rot in ((j0+3.4,0),(j1-3.4,180)):
                    if r.random()<.65: s.put(s.cars[r.integers(len(s.cars))],x,z,rot,.17)
        elif kind=="vitrin":
            add(city.ground("asfalt",i0,i1,j0,j1,.17,5))
            for x in np.arange(-9.9,11,3.3):
                add(city.mark(x-1.65,j0+3.4,.13,5.2,y=.19))
        elif kind=="park":
            add(city.ground("cimen",i0,i1,j0,j1,.18,3)); add(city.ground("kaldirim",i0,i1,(j0+j1)/2-1,(j0+j1)/2+1,.19,2.2))
            for _ in range(22):
                x,z=r.uniform(i0+1,i1-1),r.uniform(j0+1,j1-1)
                if abs(z-(j0+j1)/2)>2: s.put(s.trees[r.integers(3)],x,z,r.uniform(0,360),.1)
            for x in np.linspace(i0+4,i1-4,4): s.put(city.bench(),x,(j0+j1)/2-1.4,0,.17)
        elif kind=="sanayi":
            add(city.ground("asfalt",i0,i1,j0,j1,.16,5))
            x=i0; k=0
            while i1-x>11:
                s.put(city.warehouse(["sac_gri","sac_kirmizi"][k%2],11,4.4,8,["tabela_tamir","tabela_elektrik"][k%2]),x+5.5,j0+8,0,.16); x+=12; k+=1
            s.put(city.gate(8),(i0+i1)/2,j1,0,.16)
            for x in np.arange(i0+3,i1-2,4.5):
                if r.random()<.6: s.put(s.cars[r.integers(len(s.cars))],x,j1-6,float(r.uniform(150,210)),.16)
        for x in np.arange(x0+5,x1-3,11.0):
            for z,rot in ((z1-.45,0),(z0+.45,180)):
                s.put(s.lamp,x,z,rot,.15)
                if kind=="konut" and r.random()<.55 and not (rot==0 and -30<z<1 and -25<x<30): s.put(s.trees[2],x+5,z+(-.55 if rot==0 else .55),r.uniform(0,360),.1)

    def build(s,nx=(-2,3),nz=(-2,2),bw=52,bd=24,road=8):
        """ana cadde z=0..8; bloklar izgara halinde"""
        add=s.add
        add(city.ground("asfalt",nx[0]*(bw+road)-60,nx[1]*(bw+road)+60,nz[0]*(bd+road)-40,nz[1]*(bd+road)+50,0,5))
        fixed={(0,-1):"konut",(0,0):"vitrin",(1,0):"sanayi",(-1,0):"konut",(1,-1):"konut",(-1,-1):"konut",(2,-1):"park",(0,1):"konut",(0,-2):"konut",(1,1):"konut",(-1,1):"konut"}
        for i in range(*nx):
            for j in range(*nz):
                x0=i*(bw+road)-bw/2+4; z0=j*(bd+road)+8 if j>=0 else j*(bd+road)+8
                kind=fixed.get((i,j)) or str(s.rng.choice(["konut","konut","konut","park","otopark","sanayi"]))
                z0=j*(bd+road)+road
                s.block(x0,x0+bw,z0,z0+bd,kind)
                for x in np.arange(x0,x0+bw,3.2): add(city.mark(x,z0+bd+road/2,1.6,.14))
                for z in np.arange(z0,z0+bd,3.2): add(city.mark(x0-road/2,z,.14,1.6))
                for k in range(6): add(city.mark(x0+2.2,z0-road+1+k*1.2,3.0,.6))
        s.hills()
        return s

    def hills(s,R=300):
        m=Mesh(); T=np.linspace(0,2*np.pi,97)
        h=np.array([14+10*np.sin(t*3+1)+7*np.sin(t*7)+5*np.sin(t*13+2) for t in T])
        for i in range(96):
            p=lambda k,rr,y:(rr*np.cos(T[k]),y,rr*np.sin(T[k]))
            m.quad("tepe",p(i,R,-1),p(i+1,R,-1),p(i+1,R+60,h[i+1]),p(i,R+60,h[i]),[(i,0),(i+1,0),(i+1,3),(i,3)])
        m.quad("toprak",(-R-60,-.05,R+60),(R+60,-.05,R+60),(R+60,-.05,-R-60),(-R-60,-.05,-R-60),[(0,0),(90,0),(90,90),(0,90)])
        s.add(m)

def usta_street(c):
    """ana caddede Usta Doner dukkani (kuzey blok, on yuz +Z, z=-3)"""
    city.rng=np.random.default_rng(5)
    return c
