"""Karakter sirasi ve yakin plan."""
import sys,time,numpy as np
from PIL import Image
import people,render,city,env
from mesh import Mesh
S=[]; chars={}
g=city.ground("kaldirim",-6,6,-2,6,0,2.2); S.append(g)
b=city.modern("tugla",2,9.5,3,("manav","tente_yesil")); o=Mesh(); o.add(b,(-4.8,0,-2.6),0); S.append(o)
b=city.modern("serit",2,9.5,3,("kasap","tente_kirmizi")); o=Mesh(); o.add(b,(4.8,0,-2.6),0); S.append(o)
for i,(n,f) in enumerate(people.CAST.items()):
    t=time.time(); c=f(); chars[n]=c; print(n,len(c.tris),round(time.time()-t,1),flush=True)
    o=Mesh(); o.add(c,((-1.6,-.8,0,.8,1.6)[[2,1,0,3,4][i]],0,.0 if i!=0 else .15),[0,8,-6,-12,10][i] if n!="selin" else -35); S.append(o)
sc=render.Scene(S)
def shot(name,eye,look,fov,size,focus):
    sc.make_shadow(np.array(look)*[1,0,1],7)
    img,d,cam=render.base(sc,eye,look,fov,size,2,mirror_z=-1.98)
    Image.fromarray(render.lens(img,d,focus,streak=.5)).save(f"/tmp/out/{name}.jpg",quality=94); print(name,flush=True)
shot("karakterler",(.3,1.35,4.2),(0,.93,0),52,(1920,1000),4.1)
shot("yakin",(-.25,1.45,1.55),(-.1,1.34,0),50,(1600,900),1.55)
