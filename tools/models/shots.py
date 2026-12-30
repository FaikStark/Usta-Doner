"""Sahne + cekimler. python3 shots.py otopark sokak doner sehir video"""
import sys,time,subprocess,numpy as np,cv2
from PIL import Image
import gen,city,cars,render,particles
from mesh import Mesh

c=gen.City(42)
# ana caddenin kuzey blogu elle yerlestirilir (Usta Doner), gerisi prosedurel
orig=c.row
def row(x0,x1,z,rot):
    if rot==0 and abs(z-(-3))<.1 and x0<0<x1:
        city.rng=np.random.default_rng(11); x=x0+.3
        for w,wall,fl,shops in ((9,"siva_mavi",4,(("manav","tente_yesil"),("bakkal","tente_turuncu"))),(9.6,"siva_krem",4,(("doner","tente_kirmizi"),)),
                (9,"siva_somon",3,(("kasap","tente_kirmizi"),("firin","tente_turuncu"))),(8.6,"siva_gri",5,(("eczane",None),None)),(9,"siva_sari",3,(("berber","tente_mavi"),("cay","tente_kirmizi")))):
            m=city.apartment(wall,fl,w,7,shops); city.solar(m,w/2-1.6,4.25+fl*3,-1.5)
            c.put(m,x+w/2,z,0,0); c.marks[wall]=x+w/2; x+=w+.05
    else: orig(x0,x1,z,rot)
c.marks={}; c.row=row
c.build()
DX=c.marks["siva_krem"]                       # doner dukkani merkezi
c.put(city.spit(),DX+3.2,-2.2,0,.15)
# on plan araclari (otopark blogu z 8..32)
for x,car,rot in ((-6.6,c.cars[3],168),(-3.3,c.cars[1],180),(0,c.cars[0],180),(3.3,c.cars[2],180),(9.9,c.cars[4],180)): c.put(car,x,14.6,rot,.17)
for x,z,i in ((DX-12,-1.0,0),(DX+10.5,-1.0,1),(-12,25,1),(-6,27,0),(2,26,1),(9,27,0)): c.put(c.trees[i],x,z,x*30,.15)
c.put(cars.scooter(),DX+5.6,-.9,70,.15)
c.put(c.cars[4],DX+15,2.1,90); c.put(c.cars[5],DX-16,5.9,-90)

VIEWS={"sokak":((DX-12,2.7,5.2),(DX+3,2.7,-3),66,12.0),
       "doner":((DX+4.6,1.9,3.3),(DX+.2,2.0,-3),60,7.6),
       "otopark":((6.6,1.55,8.7),(-2.2,.85,15.2),58,10.0),
       "sehir":((-52,34,52),(2,0,-4),52,None)}

def shot(sc,name,size=(1920,804),ss=2):
    eye,look,fov,focus=VIEWS[name]
    sc.make_shadow(np.array(look)*[1,0,1],70 if name=="sehir" else 30)
    img,depth,cam=render.base(sc,eye,look,fov,size,ss)
    return img,depth,cam,focus

if __name__=="__main__":
    t=time.time(); sc=render.Scene(c.meshes); print("ucgen",len(sc.P),time.time()-t,flush=True)
    for n in sys.argv[1:]:
        t=time.time()
        if n=="video":
            img,depth,cam,focus=shot(sc,"doner",(1280,536),2)
            ps=particles.doner_setup(DX); ps.warmup(6.0)
            p=subprocess.Popen("ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1280x536 -r 24 -i - -c:v libx264 -crf 19 -pix_fmt yuv420p -movflags +faststart /tmp/out/particles.mp4".split(),stdin=subprocess.PIPE)
            for f in range(120):
                ps.step(1/24); fr=ps.draw(img,depth,cam)
                p.stdin.write(render.lens(fr,depth,focus,seed=f).tobytes())
            p.stdin.close(); p.wait()
        else:
            img,depth,cam,focus=shot(sc,n)
            if n!="sehir":
                ps=particles.doner_setup(DX); ps.warmup(6.0); img=ps.draw(img,depth,cam)
            Image.fromarray(render.lens(img,depth,focus)).save(f"/tmp/out/{n}.jpg",quality=93)
        print(n,round(time.time()-t,1),flush=True)
