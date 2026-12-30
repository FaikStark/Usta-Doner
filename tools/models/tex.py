"""Tum kaplamalar kodla uretilir (ozgun, telifsiz). MATS: ad -> (PIL resmi, parlaklik, yansima, mod)"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
rng=np.random.default_rng(7)
MATS={}
FB="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
def font(n): return ImageFont.truetype(FB,n)
def mat(name,img,spec=.05,refl=0.0,mode="solid"): MATS[name]=(img.convert("RGBA"),spec,refl,mode); return name
def flat(name,c,spec=.05,refl=0.0,alpha=255,mode="solid"):
    return mat(name,Image.new("RGBA",(8,8),tuple(c)+(alpha,)),spec,refl,mode)
def noise(w,h,scale):
    a=rng.random((max(2,h//scale),max(2,w//scale)))
    return np.array(Image.fromarray((a*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),float)/255-.5
def grain(base,w,h,amps=((1,14),(4,10),(32,14))):
    a=np.ones((h,w,3))*np.array(base,float)
    for sc,am in amps: a+=noise(w,h,sc)[...,None]*am*2
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert("RGBA")
def cracks(im,n,c):
    d=ImageDraw.Draw(im); W,H=im.size
    for _ in range(n):
        p=rng.random(2)*[W,H]; ang=rng.random()*6.28; pts=[tuple(p)]
        for k in range(14):
            ang+=rng.normal(0,.5); p=p+np.array([np.cos(ang),np.sin(ang)])*9; pts.append(tuple(p))
        d.line(pts,fill=c,width=1)
    return im
def text(d,box,s,fill,size,stroke=0,sfill=None):
    x0,y0,x1,y1=box
    while size>8 and d.textlength(s,font=font(size))>(x1-x0): size-=2
    d.text(((x0+x1)/2,(y0+y1)/2),s,font=font(size),fill=fill,anchor="mm",stroke_width=stroke,stroke_fill=sfill)

# --- zemin ---
mat("asfalt",cracks(grain((66,66,70),512,512),26,(40,40,44,255)),.04)
mat("toprak",grain((150,126,100),512,512,((1,16),(8,14),(64,18))),0)
mat("cimen",grain((84,120,52),256,256,((1,26),(6,18))),0)
def paving():
    im=grain((168,160,150),256,256,((1,12),(16,8))); d=ImageDraw.Draw(im)
    for j in range(8):
        for i in range(-1,5):
            x=i*64+(j%2)*32
            if j in (3,4): d.rectangle([x+2,j*32+2,x+62,j*32+30],fill=(168,92,80,255))
            d.rectangle([x,j*32,x+64,j*32+32],outline=(104,98,92,255),width=2)
    return im
mat("kaldirim",paving(),.03)
flat("bordur_k",(182,48,40)); flat("bordur_b",(226,222,212)); flat("cizgi",(226,224,214))
flat("sari",(236,178,34)); flat("koyu",(36,37,41),.15); flat("siyah",(14,14,16),.1); flat("metal",(150,154,160),.5,.2)
flat("krom",(205,210,216),.9,.45); flat("beyaz",(232,230,224),.2); flat("ahsap",(132,88,52),.08); flat("govde",(98,74,54))
flat("kirmizi_isik",(200,28,24),.8,.15); flat("sari_isik",(246,160,30),.8,.1); flat("far",(226,236,244),.9,.5)
flat("saksi",(176,88,54)); flat("klima",(222,222,216),.2); flat("demir",(52,54,58),.3)
flat("lastik",(22,22,24),.08); flat("jant",(176,180,186),.8,.4); flat("jant_altin",(190,156,74),.8,.4); flat("jant_siyah",(38,38,42),.7,.25)
flat("ic",(48,46,48),.05); flat("koltuk",(78,68,62),.04)
flat("cam_arac",(34,52,66),.9,.4,alpha=170,mode="blend")
for n,c in [("boya_beyaz",(236,236,230)),("boya_lacivert",(22,36,150)),("boya_mavi",(30,104,170)),("boya_bordo",(128,24,34)),("boya_scooter",(150,200,184)),("boya_gri",(92,98,106))]:
    flat(n,c,.8,.22)

# --- sivali cepheler ---
for n,c in [("siva_krem",(206,188,150)),("siva_somon",(192,116,90)),("siva_sari",(214,172,96)),("siva_gri",(166,164,158)),("siva_mavi",(136,166,176)),("siva_yesil",(154,170,128))]:
    im=grain(c,512,512,((1,8),(6,5),(64,12),(160,10)))
    st=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(st)
    for _ in range(46):
        x=rng.integers(0,512); y=rng.integers(0,420); d.line([(x,y),(x+rng.integers(-3,4),y+rng.integers(30,140))],fill=(60,45,30,34),width=int(rng.integers(3,11)))
    im=Image.alpha_composite(im,st.filter(ImageFilter.GaussianBlur(3)))
    mat(n,cracks(im,4,tuple(int(v*.72) for v in c)+(255,)),.02)
def brick():
    im=grain((150,82,60),256,256,((1,18),(8,14))); d=ImageDraw.Draw(im)
    for j in range(16):
        d.line([(0,j*16),(256,j*16)],fill=(190,176,160,255),width=2)
        for i in range(9): d.line([(i*32+(j%2)*16,j*16),(i*32+(j%2)*16,j*16+16)],fill=(190,176,160,255),width=2)
    return im
mat("tugla",brick())
def tiles():
    im=grain((164,74,50),256,256,((1,12),(8,16))); d=ImageDraw.Draw(im)
    for j in range(10):
        d.rectangle([0,j*26+21,256,j*26+26],fill=(104,44,32,255))
        for i in range(14): d.line([(i*20+(j%2)*10,j*26),(i*20+(j%2)*10,j*26+21)],fill=(122,52,38,255),width=3)
    return im
mat("kiremit",tiles())
def corrug(c):
    x=np.linspace(0,16*np.pi,256); sh=(np.sin(x)*18)[None,:,None]
    a=np.array(c,float)+sh+noise(256,256,1)[...,None]*14+noise(256,256,40)[...,None]*30
    return Image.fromarray(np.clip(a*np.ones((256,256,3)),0,255).astype(np.uint8))
mat("sac_gri",corrug((88,96,106)),.2); mat("sac_kirmizi",corrug((150,52,44)),.15)

# --- pencereler ve kapilar ---
def window(kind):
    W,H=192,224; im=Image.new("RGBA",(W,H),(228,224,214,255)); d=ImageDraw.Draw(im)
    top,bot=np.array([120,150,176]),np.array([40,52,66])
    for y in range(12,H-12): d.line([(12,y),(W-12,y)],fill=tuple((top+(bot-top)*y/H).astype(int))+(255,))
    if kind=="perde":
        for x0,x1 in [(12,62),(130,180)]:
            for x in range(x0,x1,8): d.rectangle([x,14,x+7,H-14],fill=(214,204,186,255) if (x//8)%2 else (196,184,164,255))
    if kind=="panjur":
        for y in range(14,128,10): d.rectangle([14,y,W-14,y+8],fill=(196,196,190,255)); d.line([(14,y+8),(W-14,y+8)],fill=(128,128,122,255),width=2)
    if kind=="isik":
        d.rectangle([12,12,W-12,H-12],fill=(226,184,104,255)); d.rectangle([20,150,90,H-12],fill=(122,80,50,255)); d.ellipse([110,40,150,70],fill=(255,240,190,255))
    d.polygon([(20,H-60),(90,14),(120,14),(20,H-20)],fill=(200,222,240,255) if kind=="cam" else None)
    d.rectangle([W//2-5,12,W//2+5,H-12],fill=(228,224,214,255)); d.rectangle([0,0,W-1,H-1],outline=(150,144,134,255),width=4)
    return im
for k in ["cam","perde","panjur","isik"]: mat("pencere_"+k,window(k),.6,.12)
def door(c):
    im=Image.new("RGBA",(192,320),c+(255,)); d=ImageDraw.Draw(im)
    for x in (16,102):
        d.rectangle([x,20,x+74,200],fill=(64,84,100,255),outline=(30,30,34,255),width=5)
        d.rectangle([x,220,x+74,300],outline=(30,30,34,255),width=4)
    d.ellipse([84,190,94,200],fill=(220,190,100,255)); d.ellipse([98,190,108,200],fill=(220,190,100,255))
    return im
mat("kapi_apartman",door((96,62,44)),.3); mat("kapi_dukkan",door((60,62,68)),.4,.1)
def shutter():
    im=grain((140,144,150),256,256,((1,10),(40,18))); d=ImageDraw.Draw(im)
    for y in range(0,256,14): d.rectangle([0,y,256,y+3],fill=(88,92,98,255))
    return im
mat("kepenk",shutter(),.3,.08)

# --- vitrinler: her dukkan icin icerik cizilir ---
def vitrin(kind):
    W,H=768,320; wall={"doner":(226,196,148),"kasap":(214,224,226),"manav":(190,200,150),"bakkal":(206,186,150),"firin":(196,150,104),"berber":(178,196,206),"cay":(150,112,84),"terzi":(200,180,186),"eczane":(222,232,230),"simit":(216,178,128)}[kind]
    im=grain(wall,W,H,((1,8),(20,8))); d=ImageDraw.Draw(im)
    def shelf(y): d.rectangle([20,y,W-20,y+9],fill=(110,74,46,255))
    def counter(c): d.rectangle([0,232,W,H],fill=c+(255,)); d.rectangle([0,232,W,246],fill=(236,232,222,255))
    def ell(x,y,rx,ry,c,o=None): d.ellipse([x-rx,y-ry,x+rx,y+ry],fill=c,outline=o)
    def person(x,y,shirt):
        d.rounded_rectangle([x-34,y,x+34,y+90],16,fill=shirt); ell(x,y-26,26,30,(206,150,112)); d.rectangle([x-24,y-60,x+24,y-42],fill=(244,244,240)); d.rectangle([x-18,y-16,x+18,y-8],fill=(52,36,28))
    if kind=="doner":
        for x in (150,330):
            d.rectangle([x-50,34,x+50,236],fill=(78,80,86)); 
            for k in range(8): d.rectangle([x-44,44+k*23,x+44,60+k*23],fill=(232,96,30))
            d.line([(x,20),(x,250)],fill=(190,196,200),width=8)
            d.polygon([(x-46,50),(x+46,50),(x+26,220),(x-26,220)],fill=(142,76,34))
            for k in range(90):
                yy=rng.integers(56,212); hw=44-(yy-50)*.12; xx=x+rng.uniform(-hw,hw-14); d.rounded_rectangle([xx,yy,xx+rng.integers(10,22),yy+7],3,fill=[(176,96,40),(110,54,26),(196,122,56)][rng.integers(3)])
            ell(x,42,18,14,(206,60,36))
        person(520,130,(236,236,232)); counter((150,40,34))
        for x in range(440,740,56): ell(x,262,22,9,(236,232,222)); ell(x,256,14,8,(160,90,40))
        d.rectangle([600,40,740,170],fill=(40,42,46)); 
        for i,s in enumerate(["DÜRÜM","PORSİYON","AYRAN"]): text(d,(606,50+i*38,734,82+i*38),s,(250,210,90),26)
    elif kind=="kasap":
        d.rectangle([20,30,W-20,42],fill=(170,176,182))
        for x in range(60,W-40,82):
            d.line([(x,42),(x,70)],fill=(120,124,130),width=4)
            d.polygon([(x-18,66),(x+18,66),(x+30,140),(x+10,196),(x-22,178),(x-28,110)],fill=(150,36,36))
            for k in range(5): d.line([(x-20+k*8,80),(x-28+k*11,176)],fill=(232,208,196),width=3)
        counter((216,220,224))
        for x in range(60,W,70): ell(x,268,30,14,(172,44,44)); ell(x+6,266,10,5,(230,200,190))
    elif kind=="manav":
        cols=[(212,40,34),(240,150,30),(120,170,44),(250,206,50),(120,44,110),(186,30,30)]
        for row,y in enumerate((110,190,272)):
            for i in range(6):
                x=30+i*122; d.polygon([(x,y-18),(x+112,y-18),(x+102,y+38),(x+10,y+38)],fill=(146,102,60))
                c=cols[(i+row*2)%6]
                for k in range(26):
                    px,py=x+rng.integers(14,98),y-rng.integers(4,40)+abs(rng.integers(-6,18)); ell(px,py,11,11,c,(60,40,20)); ell(px-3,py-4,3,3,(255,236,200))
    elif kind in ("bakkal","eczane"):
        for y in (90,160,230):
            shelf(y); x=34
            while x<W-60:
                w=int(rng.integers(18,46)); h=int(rng.integers(30,60)); c=tuple(int(v) for v in rng.integers(40,230,3)) if kind=="bakkal" else [(240,244,244),(120,190,170),(90,150,200),(236,240,200)][rng.integers(4)]
                d.rounded_rectangle([x,y-h,x+w,y],4,fill=c,outline=(60,60,60)); d.rectangle([x+3,y-h+12,x+w-3,y-h+22],fill=(248,246,236)); x+=w+int(rng.integers(4,10))
        counter((110,80,56) if kind=="bakkal" else (60,140,110))
    elif kind in ("firin","simit"):
        for y in (100,176):
            shelf(y)
            for x in range(70,W-60,92):
                if kind=="firin": ell(x,y-24,40,24,(196,130,54),(110,66,26)); [d.line([(x-22+k*18,y-38),(x-8+k*18,y-14)],fill=(238,196,120),width=5) for k in range(3)]
                else:
                    for k in range(3): ell(x,y-14-k*17,36,13,(168,96,36),(100,56,20)); ell(x,y-14-k*17,14,4,(96,64,36))
        counter((126,82,48)); 
        for x in range(80,W,130): ell(x,274,50,18,(206,148,70),(120,70,30))
    elif kind=="berber":
        for x in (150,390,630):
            d.rounded_rectangle([x-66,28,x+66,188],14,fill=(150,190,214),outline=(96,70,46),width=8); d.line([(x-40,160),(x+20,44)],fill=(226,244,250),width=10)
            d.rounded_rectangle([x-48,176,x+48,280],20,fill=(140,34,34)); d.rectangle([x-10,280,x+10,308],fill=(180,184,190)); d.rectangle([x-40,306,x+40,316],fill=(150,154,160))
        person(270,130,(70,90,130))
    elif kind=="cay":
        for x in (170,420,660):
            ell(x,230,90,22,(150,40,40)); d.rectangle([x-8,235,x+8,H],fill=(70,50,36))
            for dx in (-36,24):
                d.polygon([(x+dx,180),(x+dx+26,180),(x+dx+20,196),(x+dx+24,222),(x+dx+2,222),(x+dx+6,196)],fill=(176,52,22),outline=(240,236,220))
        d.rounded_rectangle([40,60,150,190],20,fill=(200,204,210)); d.rounded_rectangle([64,20,126,62],14,fill=(216,220,224))
        for x in (260,520): d.rectangle([x,50,x+110,130],fill=(70,100,80),outline=(200,160,90),width=8)
    elif kind=="terzi":
        for i,x in enumerate(range(90,W-40,120)):
            c=[(60,70,120),(150,40,60),(40,100,90),(180,150,80),(90,90,96),(190,110,130)][i%6]
            d.line([(x,30),(x,60)],fill=(90,90,90),width=3); d.polygon([(x-22,60),(x+22,60),(x+48,96),(x+30,106),(x+36,240),(x-36,240),(x-30,106),(x-48,96)],fill=c); d.line([(x,62),(x,236)],fill=(240,236,226),width=2)
        counter((130,96,70))
    # cerceve ve yansima
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); o=ImageDraw.Draw(ov)
    for x in (90,520): o.polygon([(x,H),(x+170,0),(x+230,0),(x+60,H)],fill=(230,242,255,38))
    im=Image.alpha_composite(im,ov); d=ImageDraw.Draw(im)
    for x in (0,W//3,2*W//3,W-9): d.rectangle([x,0,x+9,H],fill=(52,54,60,255))
    d.rectangle([0,0,W-1,H-1],outline=(52,54,60,255),width=12)
    return im
def sign(name,s,bg,fg,w=1024,h=160,sub=None):
    im=grain(bg,w,h,((1,6),(60,10))); d=ImageDraw.Draw(im)
    d.rectangle([8,8,w-9,h-9],outline=fg,width=5)
    text(d,(40,6,w-40,h-(44 if sub else 4)),s,fg,100 if sub else 110,4,tuple(int(v*.4) for v in bg))
    if sub: text(d,(40,h-52,w-40,h-10),sub,(255,244,214),34)
    mat(name,im,.15)
SHOPS={"doner":("USTA DÖNER",(168,32,26),(255,206,52),"ET - TAVUK - HATAY USULÜ"),
 "berber":("BERBER NURİ",(24,66,120),(255,255,255),"SAÇ - SAKAL"),
 "kasap":("MAHALLE KASABI",(150,26,30),(255,248,230),"GÜNLÜK KESİM"),
 "manav":("BEREKET MANAV",(44,104,48),(255,236,120),"TAZE SEBZE MEYVE"),
 "bakkal":("KARDEŞLER BAKKAL",(206,120,24),(52,30,20),None),
 "firin":("TAŞ FIRIN",(104,60,34),(255,214,140),"SICAK EKMEK"),
 "cay":("ÇAY OCAĞI",(122,30,34),(255,240,214),None),
 "terzi":("TERZİ HASAN",(88,50,100),(255,232,240),None),
 "eczane":("ECZANE",(214,230,226),(196,28,36),None),
 "simit":("SİMİTÇİ DEDE",(190,140,40),(70,34,16),None)}
for k,(s,bg,fg,sub) in SHOPS.items():
    sign("tabela_"+k,s,bg,fg,sub=sub); mat("vitrin_"+k,vitrin(k),.6,.1)
sign("tabela_sanayi","MAHALLE SANAYİ SİTESİ",(20,78,70),(240,244,236),1536,160)
sign("tabela_tamir","OTO TAMİR",(34,44,60),(250,250,250),512,128); sign("tabela_elektrik","OTO ELEKTRİK",(34,44,60),(250,210,60),512,128)
for n,c in [("tente_kirmizi",(186,36,32)),("tente_yesil",(40,120,66)),("tente_mavi",(32,86,160)),("tente_turuncu",(222,120,28))]:
    im=grain((236,228,208),256,64,((1,6),)); d=ImageDraw.Draw(im)
    for i in range(0,256,64): d.rectangle([i,0,i+31,64],fill=c+(255,))
    mat(n,im,.03)
def plate(s):
    im=Image.new("RGBA",(260,60),(244,244,240,255)); d=ImageDraw.Draw(im); d.rectangle([0,0,30,60],fill=(30,70,170,255)); d.text((15,46),"TR",font=font(17),fill=(255,255,255),anchor="mm")
    text(d,(34,0,256,60),s,(20,20,22),38); d.rectangle([0,0,259,59],outline=(20,20,22,255),width=3); return im
for i,s in enumerate(["34 UD 001","06 MH 1923","31 HT 031","34 DNR 34"]): mat(f"plaka{i}",plate(s),.3)
def leaves():
    im=Image.new("RGBA",(256,256),(0,0,0,0)); d=ImageDraw.Draw(im)
    for _ in range(330):
        r=rng.random()**.5*112; a=rng.random()*6.28; x,y=128+r*np.cos(a),128+r*np.sin(a); t=rng.random()*3.14; L=rng.uniform(11,19)
        u=np.array([np.cos(t),np.sin(t)]); v=np.array([-u[1],u[0]])*.48; p=np.array([x,y])
        g=int(rng.integers(86,158)); d.polygon([tuple(p+u*L),tuple(p+v*L),tuple(p-u*L),tuple(p-v*L)],fill=(int(g*.52),g,int(g*.28),255))
    return im
mat("yaprak",leaves(),.03,0,"cut")
mat("kutu",(lambda im:(text(ImageDraw.Draw(im),(8,20,248,130),"USTA",(255,206,52),72),text(ImageDraw.Draw(im),(8,130,248,230),"DÖNER",(255,255,255),62),im)[2])(grain((168,32,26),256,256,((1,5),))),.3)

# --- PBR surumu eklemeleri ---
flat("lamba",(255,226,170)); flat("kor",(255,120,30)); flat("neon",(255,190,80))
mat("tepe",grain((108,112,82),256,256,((1,20),(8,22),(48,26))),0)
def _paint():
    for n,c in [("boya_beyaz",(226,228,228)),("boya_lacivert",(20,38,168)),("boya_mavi",(18,112,190)),("boya_bordo",(140,16,30)),("boya_gri",(130,138,148)),("boya_scooter",(120,190,170))]:
        flat(n,c)
_paint()
flat("cam_arac",(26,44,60),alpha=170,mode="blend")
def _grime():
    for n in ["siva_krem","siva_somon","siva_sari","siva_gri","siva_mavi","siva_yesil"]:
        a=np.array(MATS[n][0].convert("RGB"),float)
        for sc,am in ((96,.14),(24,.06)):
            a*=1-np.clip(noise(512,512,sc)*2,0,1)[...,None]*am
        patch=(noise(512,512,48)+noise(512,512,9)*.35)>.55
        a[patch]=a[patch]*.7+np.array((170,160,148))*.3
        mat(n,Image.fromarray(np.clip(a,0,255).astype(np.uint8)),.02)
_grime()
_m=grain((150,76,32),256,256,((1,26),(5,30),(20,34))); _d=ImageDraw.Draw(_m)
for _y in range(0,256,14): _d.line([(0,_y),(256,_y+int(rng.integers(-5,6)))],fill=(78,34,14,255),width=3)
mat("et",_m)
flat("cam_vitrin",(180,205,220),alpha=18,mode="blend")
flat("ten",(205,152,112)); flat("sac_kil",(44,30,22)); flat("tezgah",(150,30,26))
im=Image.new("RGBA",(256,320),(34,36,40,255)); _d=ImageDraw.Draw(im); text(_d,(10,10,246,60),"MENÜ",(255,206,52),42)
for _i,(_a,_b) in enumerate([("TAVUK","120"),("HATAY","180"),("KIYMA","210"),("AYRAN","25"),("ŞALGAM","35"),("KOLA","45")]):
    _d.text((20,80+_i*38),_a,font=font(24),fill=(240,236,226)); _d.text((236,80+_i*38),_b+" ₺",font=font(24),fill=(255,206,52),anchor="ra")
mat("menu",im)
im=grain((232,230,222),256,256,((1,6),)); _d=ImageDraw.Draw(im)
for _k in range(0,256,32): _d.line([(_k,0),(_k,256)],fill=(176,176,170,255),width=2); _d.line([(0,_k),(256,_k)],fill=(176,176,170,255),width=2)
mat("fayans",im)

# --- insan dokulari ---
def _skin(n,c):
    mat(n,grain(c,256,256,((1,4),(5,4),(24,6))),.1)
_skin("ten",(214,156,120)); _skin("ten_koyu",(186,126,90))
def _fab(n,c,pattern=None):
    im=grain(c,256,256,((1,7),(3,5),(30,6))); d=ImageDraw.Draw(im)
    if pattern: pattern(d,im)
    mat(n,im,.03)
def _cicek(d,im):
    for _ in range(46):
        x,y=rng.integers(0,256,2); s=int(rng.integers(8,14)); col=(246,240,226) if rng.random()<.7 else (240,170,190)
        for ox in (-256,0,256):
            for oy in (-256,0,256):
                for k in range(5):
                    a=k*1.2566; px,py=x+ox+np.cos(a)*s*.75,y+oy+np.sin(a)*s*.75; d.ellipse([px-s*.55,py-s*.55,px+s*.55,py+s*.55],fill=col)
                d.ellipse([x+ox-s*.4,y+oy-s*.4,x+ox+s*.4,y+oy+s*.4],fill=(240,170,40))
def _kot(d,im):
    for k in range(-256,256,4): d.line([(k,0),(k+256,256)],fill=(98,132,178,255),width=1)
    for x in (64,192): d.line([(x,0),(x,256)],fill=(214,164,80,255),width=2)
def _spor(d,im):
    for x in (40,52,168,180): d.rectangle([x,0,x+5,256],fill=(240,242,244,255))
_fab("kumas_beyaz",(236,236,232)); _fab("kumas_koyu",(36,40,52)); _fab("kumas_kirmizi",(162,34,30)); _fab("kumas_zeytin",(96,98,52))
_fab("kumas_hardal",(196,142,38)); _fab("kumas_kahve",(92,66,48)); _fab("kumas_cicek",(46,66,118),_cicek); _fab("kumas_kot",(70,104,152),_kot)
_fab("kumas_mavi_spor",(24,92,176),_spor)
for n,c in [("sac_siyah",(30,24,24)),("sac_kahve",(70,42,26)),("sac_bakir",(160,62,24)),("sac_gri",(128,122,118))]:
    im=grain(c,256,256,((1,10),(3,9))); d=ImageDraw.Draw(im)
    for _ in range(700):
        x,y=rng.integers(0,256,2); d.line([(x,y),(x+int(rng.integers(-4,5)),y+int(rng.integers(8,22)))],fill=tuple(min(255,int(v*1.7)+14) for v in c)+(120,))
    mat(n,im,.2)
flat("goz_ak",(236,236,232)); flat("iris",(96,56,28)); flat("goz_isik",(255,255,255)); flat("gozluk",(46,26,30))
flat("dudak",(168,92,82)); flat("dudak_kirmizi",(168,40,44))

# --- yeni cephe dokulari ---
def _brick2():
    im=grain((168,152,136),512,512,((1,18),(6,10))); d=ImageDraw.Draw(im)
    for j in range(20):
        y=j*25.6; off=(j%2)*32
        for i in range(-1,9):
            x=i*64+off; base=np.array([(166,70,44),(184,88,52),(150,60,40),(196,104,62),(172,80,48)][rng.integers(5)])+rng.integers(-10,11)
            d.rounded_rectangle([x+3,y+3,x+61,y+22],2,fill=tuple(int(v) for v in base)+(255,))
            d.line([(x+5,y+9),(x+59,y+9)],fill=tuple(int(v*.82) for v in base)+(255,),width=2); d.line([(x+5,y+16),(x+59,y+16)],fill=tuple(int(v*.82) for v in base)+(255,),width=2)
    a=np.array(im,float); a[...,:3]*=(1+noise(512,512,4)*.18+noise(512,512,80)*.2)[...,None]
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
mat("tugla",_brick2())
def _briket():
    im=grain((142,140,134),512,512,((1,26),(4,14),(48,18))); d=ImageDraw.Draw(im)
    for j in range(9):
        d.line([(0,j*57),(512,j*57)],fill=(176,170,158,255),width=5)
        for i in range(6): d.line([(i*102+(j%2)*51,j*57),(i*102+(j%2)*51,j*57+57)],fill=(176,170,158,255),width=5)
    return im
mat("briket",_briket())
def _ahsap_cephe():
    im=grain((132,82,52),512,512,((1,16),(5,10),(40,16))); d=ImageDraw.Draw(im)
    for j in range(24):
        y=j*21.4; d.line([(0,y),(512,y)],fill=(66,40,26,255),width=4); d.line([(0,y+4),(512,y+4)],fill=(176,122,82,255),width=1)
        for _ in range(3): x=rng.integers(0,512); d.line([(x,y),(x,y+21)],fill=(70,42,28,255),width=2)
    return im
mat("ahsap_cephe",_ahsap_cephe())
def _serit():
    im=grain((214,206,190),512,512,((1,7),(10,5),(90,8))); d=ImageDraw.Draw(im)
    for y in range(0,512,64): d.rectangle([0,y,512,y+22],fill=(150,148,142,255)); d.line([(0,y+23),(512,y+23)],fill=(96,92,86,255),width=2)
    return im
mat("serit",_serit())
def _genis():
    im=window("perde").resize((384,224)); d=ImageDraw.Draw(im)
    for x in (128,256): d.rectangle([x-4,10,x+4,214],fill=(62,62,66,255))
    d.rectangle([0,0,383,223],outline=(62,62,66,255),width=10)
    for x in range(12,376,14): d.line([(x,148),(x,214)],fill=(70,72,78,255),width=3)
    d.line([(10,148),(374,148)],fill=(70,72,78,255),width=5)
    return im
mat("pencere_genis",_genis(),.6,.12)
for n,c in [("mv_domates",(204,36,28)),("mv_portakal",(236,128,20)),("mv_biber",(72,140,34)),("mv_limon",(238,196,32)),("mv_patlican",(74,30,90)),("mv_elma",(170,30,40)),
            ("et_cig",(146,32,34)),("yag",(232,212,190)),("ekmek",(186,116,44)),("cay",(170,56,14)),("deri",(108,24,24))]:
    mat(n,grain(c,64,64,((1,14),(6,16),(16,12))),.2)
mat("ayna",grain((150,180,196),64,64,((16,20),)),.9)
flat("kas",(34,24,20)); flat("kas_gri",(120,114,108))
