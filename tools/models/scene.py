"""Ornek mahalle sahnesi. Cadde X ekseni boyunca; kuzeyde dukkanlar (z<0), guneyde otopark."""
import sys,numpy as np
import cars,city,render
from mesh import Mesh
def put(obj,x=0,z=0,rot=0,y=0):
    o=Mesh(); o.add(obj,(x,y,z),rot); S.append(o)
S=[]
# zemin: cadde z 0..7, kaldirim z -3.4..0, otopark z 7.4..20
S+= [city.ground("asfalt",-40,40,0,7,0,5), city.ground("kaldirim",-40,40,-3.6,0,.15,2.2),
     city.ground("kaldirim",-40,40,7,9,.15,2.2), city.ground("asfalt",-12,14,9,22,.05,6), city.ground("toprak",-40,-12,9,30,.04,6),
     city.ground("cimen",14,40,9,30,.04,3), city.ground("toprak",-12,14,22,30,.04,6), city.ground("toprak",-40,40,-40,-3.6,.02,8)]
put(city.curb(-40,40,.0)); put(city.curb(-40,-7,7.0)); put(city.curb(9,40,7.0))
for x in np.arange(-39,40,3.0): S.append(city.mark(x,3.5,1.6,.14))
for k in range(6): S.append(city.mark(-9.5,.8+k*1.08,2.6,.55))
for x in np.arange(-7.5,9.6,3.3): S.append(city.mark(x,13.6,.14,5.6,y=.065)); 
for x in np.arange(-5.85,8,3.3): put(Mesh() if False else city.ground("koyu",-.7,.7,-.12,.12,.16),x,16.3)
# binalar
put(city.apartment("siva_sari",3,8,7,(("berber","tente_mavi"),("terzi","tente_turuncu"))),-19.2,-3.6)
put(city.apartment("siva_mavi",4,9,7,(("manav","tente_yesil"),("bakkal","tente_turuncu"))),-10.5,-3.6)
put(city.apartment("siva_krem",4,9.6,7,(("doner","tente_kirmizi"),)),-1.0,-3.6)
put(city.apartment("siva_somon",3,9,7,(("kasap","tente_kirmizi"),("firin","tente_turuncu"))),8.5,-3.6)
put(city.apartment("siva_gri",4,8.6,7,(("eczane",None),None)),17.6,-3.6)
put(city.apartment("siva_yesil",3,9,7,(("simit","tente_mavi"),("cay","tente_kirmizi"))),26.7,-3.6)
put(city.apartment("tugla",3,8,7,(("bakkal",None,True),None)),-28,-3.6)
# cadde sonlari ve arka siluet
S.append(city.ground("toprak",-140,140,-140,140,-.03,8))
for side in (1,-1):
    S.append(city.ground("asfalt",*sorted((40*side,120*side)),0,7,0,5)); S.append(city.ground("kaldirim",*sorted((40*side,120*side)),-3.6,0,.15,2.2))
    for i,w in enumerate(("siva_somon","siva_krem","siva_mavi","siva_sari")):
        put(city.apartment(w,3+i%3,9,7,(("bakkal",None,True),None),goods_=False),side*(41+i*9.4),-3.6)
    put(city.apartment("siva_gri",4,12,7,(("firin",None,True),None),goods_=False),side*78,8,-90*side)
    for x in (34,46,58): put(city.tree(1.2),side*x,10.5)
# guney taraf
put(city.warehouse("sac_gri",12,4.6,8,"tabela_tamir"),-22,15,90)
put(city.warehouse("sac_kirmizi",12,4.6,8,"tabela_elektrik"),24,16,-90)
put(city.apartment("siva_krem",4,10,7,(("cay","tente_kirmizi"),None)),-8,29,180)
put(city.apartment("siva_somon",4,10,7,(("firin","tente_yesil"),None)),4,30,180)
put(city.gate(8),-15.5,12,90)
for x,w,h,sh in ((-20,"siva_mavi",3,"bakkal"),(15,"siva_sari",4,"manav"),(26,"siva_gri",3,"berber"),(37,"siva_yesil",4,"terzi")):
    put(city.apartment(w,h,10,7,((sh,"tente_mavi"),None)),x,31,180)
for x in (-23,-14.2,4.8,12.8,22): put(city.tree(1.0),x,-1.0)
for x,z,s in ((-10.5,21,1.1),(-4,22.5,1.25),(3,22,1.0),(10,21.5,1.2),(17,11,1.1),(19,19,1.3),(-15,24,1.2)): put(city.tree(s),x,z)
for x in (-24,4.2,13.2,31): put(city.lamp(),x,-.45)
for x in (-13,13): put(city.lamp(),x,8.2,180)
put(city.bench(),13.5,-2.6)
# araclar
put(cars.coupe(),-5.85,13.6,180,.05); put(cars.sedan("boya_beyaz"),-2.55,13.6,180,.05)
put(cars.sedan("boya_lacivert","jant_altin","plaka1",True),.75,13.6,180,.05); put(cars.suv(),4.05,13.5,180,.05)
put(cars.scooter(),4.6,-1.0,55,.15); put(cars.sedan("boya_bordo","jant","plaka2"),15,1.75,90)
VIEWS={"sokak":((-15.5,3.4,6.8),(1,2.9,-3.6),66),"doner":((-3.4,2.2,5.2),(-.2,2.5,-3.6),62),
       "otopark":((9.5,3.0,6.6),(-2,1.1,14),62),"surus":((-16,2.5,5.2),(0,1.6,2.6),62),"kus":((-27,19,30),(0,0,4),58),"goz":((-2,1.65,-.7),(8,2.1,-2.6),72)}
if __name__=="__main__":
    print("ucgen",sum(len(m.tris) for m in S))
    for n in (sys.argv[1:] or VIEWS):
        e,l,f=VIEWS[n]; render.render(S,e,l,f,(1920,900),2,40,out=f"/tmp/{n}.jpg"); print(n,flush=True)
