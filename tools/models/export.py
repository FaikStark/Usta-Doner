"""Mahalle ve araclari ikili .bytes + PNG olarak Resources'a yazar (Unity koordinati: x ters)."""
import os,struct,numpy as np
import cars,city
from mesh import Mesh
from tex import MATS
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../Assets/Resources")
W,T=R+"/World",R+"/Tex/tr"; os.makedirs(W,exist_ok=True); os.makedirs(T,exist_ok=True)
used=set()

def write(name,m,chunk=None):
    N=m.normals(); groups={}
    for i,(mat,p,uv,g) in enumerate(m.tris):
        c=int(np.floor(-p[:,0].mean()/chunk)) if chunk else 0
        groups.setdefault((mat,c),[]).append(i)
    out=bytearray(struct.pack("<i",len(groups))); used.update(k[0] for k in groups)
    for (mat,c),ids in groups.items():
        index={}; V=[]; idx=[]
        for i in ids:
            _,p,uv,g=m.tris[i]
            for k in (0,2,1):           # x ters cevrildigi icin sarim da ters
                v=(-p[k,0],p[k,1],p[k,2],-N[i,k,0],N[i,k,1],N[i,k,2],uv[k,0],uv[k,1])
                key=tuple(np.round(v,3))
                if key not in index: index[key]=len(V); V.append(v)
                idx.append(index[key])
        V=np.array(V,"<f4")
        out+=struct.pack("<B",len(mat))+mat.encode()+struct.pack("<i",len(V))+V.tobytes()
        out+=struct.pack("<i",len(idx))+np.array(idx,"<i4").tobytes()
    open(f"{W}/{name}.bytes","wb").write(out)
    print(name,len(m.tris),"ucgen",len(groups),"grup")

# ---- mahalle (dukkan merkezde; Unity x = -buradaki x) ----
city.rng=np.random.default_rng(11)
w=Mesh()
def put(o,x=0,z=0,rot=0,y=0): w.add(o,(x,y,z),rot)
def row(specs,x0,step,z,rot):
    """x0'dan baslayip step yonunde (+1/-1) bina dizer"""
    x=x0
    for wall,fl,wd,shops in specs:
        cx=x+step*wd/2; m=city.apartment(wall,fl,wd,7,shops,roof=fl<4)
        put(m,cx,z,rot); x+=step*(wd+.05)
T1="tente_kirmizi";T2="tente_yesil";T3="tente_mavi";T4="tente_turuncu"
# dukkanin iki yani (yola bakar: 180)
row([("siva_somon",3,8,(("berber",T3),)),("siva_mavi",4,9,(("manav",T2),("bakkal",T4))),("siva_sari",3,9,(("cay",T1),("simit",T3)))],-7.5,-1,-1.0,180)
row([("siva_gri",4,8,(("kasap",T1),)),("siva_yesil",3,9,(("firin",T4),("terzi",T2))),("siva_krem",4,9,(("eczane",None),None))],7.5,1,-1.0,180)
# yolun karsisi (dukkana bakar)
row([("siva_mavi",3,9,(("terzi",T4),None)),("siva_krem",5,9,(("bakkal",T2),("cay",T1))),("tugla",3,8,(("manav",T2),)),
     ("siva_somon",4,9,(("firin",T4),("kasap",T1))),("siva_sari",4,9.5,(("berber",T3),None)),("siva_gri",3,9,(("simit",T3),("eczane",None)))],-27,1,-18.0,0)
# arka sira (siluet)
row([("siva_gri",4,10,(None,None)),("siva_sari",5,9,(None,None)),("siva_mavi",4,10,(None,None)),("siva_somon",5,9,(None,None))],-19,1,14.0,180)
# zemin: dukkan alani (x -7.2..7.2, z -5..5.2) layout.txt'den gelir
for x0,x1,z0,z1 in ((-52,-7.2,-5,22),(7.2,52,-5,22),(-7.2,7.2,5.3,22)):
    put(city.ground("kaldirim",x0,x1,z0,z1,-.02,2.2))
put(city.ground("kaldirim",-52,52,-9,-5,-.02,2.2)); put(city.ground("asfalt",-52,52,-15,-9,-.1,5))
put(city.ground("kaldirim",-52,52,-19,-15,-.02,2.2)); put(city.ground("toprak",-52,52,-34,-19,-.04,5))
for z in (-9,-15):
    for x in range(-50,51,10): put(city.curb(-5,5,0),x,z,0,-.14)
for x in range(-50,51,4): put(city.mark(x,-12,2,.16,y=-.08))
for k in range(6): put(city.mark(0,-9.7-k*.95,3,.5,y=-.075))
for x in (-42,-30,-18,-9,9,18,30,42): put(city.lamp(),x,-8.6,0,0); put(city.lamp(),x+4,-15.6,180,0)
trees=[city.tree(1.0),city.tree(1.2),city.tree(.85)]
for i,(x,z) in enumerate(((-36,-3),(-41,6),(36,-3),(41,6),(-47,-16),(47,-16),(35,-17),(-35,-17),(-10,9),(10,9),(-32,4),(32,4),(-45,-3),(45,-3))):
    put(trees[i%3],x,z,i*47)
for x in (-22,13): put(city.bench(),x,-7.9,180)
write("mahalle",w,chunk=18)
for k,f in cars.ALL.items(): write(k,f())
write("sis",city.spit())
for n in sorted(used|{"cam_vitrin"}):
    img,*_=MATS[n][0],
    s=max(img.size); 
    p=lambda v: min(512,max(4,2**int(round(np.log2(v)))))
    img.resize((p(img.width),p(img.height)),Image.LANCZOS).save(f"{T}/{n}.png")
