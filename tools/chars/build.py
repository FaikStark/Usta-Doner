"""Karakter resimlerinden kabartma 3B model uretir: python3 build.py
Parcalar: govde, iki kol, iki ust bacak, iki alt bacak (kod ile canlandirilir)."""
import os,struct,glob
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd

HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(HERE,"../../Assets/Resources/Char")
# hem: bacaklarin basladigi yukseklik %, arm: (y%, merkeze uzaklik %) kol kesim cizgisi
# face: (merkez y%, yaricap x%, y%), hair: (dx%, y%) sac ornegi, back: [(y0,y1,yari en%, ornek dx%, ornek y%)]
C={
 "Ayse":        dict(h=1.66,hem=53,arm=[(20,9.5),(30,8),(42,8.5),(52,11),(62,12)],face=(12,6,7),hair=(5,4),back=[(21,36,4,8,30)]),
 "BakkalHasan": dict(h=1.68,hem=55,arm=[(19,12),(29,11.5),(40,13),(52,14),(62,14)],face=(12,6.5,7),hair=(3,2.5),back=[(19,50,8,9,34)]),
 "BerberCemal": dict(h=1.74,hem=59,arm=[(21,10),(30,8),(42,8),(52,10.5),(62,12)],face=(13,6,7),hair=(2,3),back=[(24,52,7,4,48)]),
 "CayciYasar":  dict(h=1.72,hem=70,arm=[(21,10),(30,8),(42,9),(52,11.5),(62,12.5)],face=(12,5.5,6.5),hair=(1,2.5),back=[(24,41,7,5,27)]),
 "Efe":         dict(h=1.32,hem=56,arm=[(27,10),(35,8.5),(43,9.5),(52,12),(62,13)],face=(17,8.5,8),hair=(2,4),back=[(31,52,8,10,42)]),
 "Elif":        dict(h=1.64,hem=76,arm=[(22,11),(32,9.5),(44,11),(54,13.5),(92,14.5)],face=(11,5,6.5),hair=(1,2.5),back=[]),
 "Emre":        dict(h=1.74,hem=55,arm=[(22,10),(31,9),(42,9.5),(52,11),(62,12)],face=(13,5.5,6.5),hair=(1,3),back=[(21,50,6,6,36)]),
 "KemalUsta":   dict(h=1.76,hem=75,arm=[(24,11),(34,10),(45,12),(55,13),(64,14)],face=(16,6,7),hair=(1,4),back=[(24,57,10,9,33)]),
 "KuryeTolga":  dict(h=1.74,hem=56,arm=[(22,11),(32,9.5),(44,11),(54,12.5),(64,13)],face=(15,5,6),hair=(0,3),back=[]),
 "ManavGulsum": dict(h=1.63,hem=72,arm=[(22,10),(32,9),(42,10),(52,12.5),(62,13.5)],face=(12.5,5.5,6.5),hair=(2,4),back=[(27,66,7,8,27)]),
 "Murat":       dict(h=1.74,hem=57,arm=[(21,11),(31,10),(43,11),(52,12.5),(62,13)],face=(13,5,6),hair=(1,3),back=[(27,54,4,6,40)]),
 "NerminTeyze": dict(h=1.58,hem=83,arm=[(23,10),(32,10),(42,12),(52,13.5),(62,14)],face=(13,5.5,6),hair=(3,3),back=[(22,50,5,8,40)]),
 "RizaAmca":    dict(h=1.69,hem=56,arm=[(21,11),(31,10),(41,11),(52,12),(62,13)],face=(12,5.5,6),hair=(0,2.5),back=[(22,50,4,6,38)]),
 "Selin":       dict(h=1.68,hem=54,arm=[(22,8),(31,6.5),(40,7),(52,10.5),(62,12)],face=(12,5,6),hair=(3,3),back=[]),
 "Zeynep":      dict(h=1.66,hem=65,arm=[(22,9),(32,8),(42,9),(52,12),(62,13)],face=(12,5.5,6.5),hair=(3,3),back=[(27,48,6,9,44)]),
}
PARTS=["govde","kolSag","kolSol","bacakSag","bacakSol","baldirSag","baldirSol"]

def load(name,H,W):
    im=Image.open(os.path.join(HERE,name+".png")).convert("RGBA")
    a=np.array(im); a[a[...,3]<24]=0; im=Image.fromarray(a); im=im.crop(im.getbbox())
    h=H-4; w=round(im.width*h/im.height)
    rgb=im.convert("RGBa").resize((w,h),Image.LANCZOS).convert("RGBA")
    if name!="KemalUsta": 
        al=rgb.getchannel("A"); rgb=rgb.convert("RGB").filter(ImageFilter.UnsharpMask(1.6,70,2)).convert("RGBA"); rgb.putalpha(al)
    cv=Image.new("RGBA",(W,H),(0,0,0,0))
    # govde ekseni: ayaklar ve basin ortasi
    al=np.array(rgb)[...,3]>128; top=np.where(al[:int(h*.12)].any(0))[0]; cx=(top[0]+top[-1])/2
    ox=int(round(W/2-cx)); cv.paste(rgb,(ox,2))
    return np.array(cv)

def patch(img,sx,sy,r):
    p=img[sy-r:sy+r,sx-r:sx+r,:3]
    p=np.concatenate([p,p[:,::-1]],1); return np.concatenate([p,p[::-1]],0)

def backside(img,cfg,u,cx):
    b=img.copy(); H,W=b.shape[:2]; yy,xx=np.mgrid[0:H,0:W]; op=img[...,3]>128
    rng=np.random.default_rng(1)
    def fill(mask,sx,sy,r,sig=(1.6,.7),amp=1.0):
        p=img[sy-r:sy+r,sx-r:sx+r]; pm=p[...,3]>128
        col=np.median(p[...,:3][pm],axis=0); dev=min(22,float(p[...,:3][pm].std(0).mean()))
        n=nd.gaussian_filter(rng.standard_normal((H,W)),sig); n/=n.std()
        ys=np.where(mask.any(1))[0]
        if not len(ys): return
        shade=(1.08-.16*np.clip((yy-ys[0])/max(1,ys[-1]-ys[0]),0,1))
        t=np.clip(col[None,None,:]*shade[...,None]+(n*dev*.55*amp)[...,None],0,255)
        soft=np.clip(nd.gaussian_filter(mask.astype(float),u*.7)*1.6-.3,0,1)[...,None]
        b[...,:3]=(b[...,:3]*(1-soft)+t*soft).astype(np.uint8)
    for y0,y1,hw,sdx,sy in cfg["back"]:
        fill(op&(yy>y0*u)&(yy<y1*u)&(abs(xx-cx)<hw*u),int(cx+sdx*u),int(sy*u),max(3,int(1.6*u)),(1.0,1.0),.5)
    fy,rx,ry=cfg["face"]
    hdx,hy=cfg["hair"]
    face=op&(((xx-cx)/(rx*u))**2+((yy-fy*u)/(ry*u*1.12))**2<1)
    fill(face,int(cx+hdx*u),int((hy)*u),max(3,int(1.5*u)),(u*.5,u*.12),1.6)
    return b

def segment(op,cfg,u,cx):
    H,W=op.shape; lab=np.zeros((H,W),int)
    ys=[p[0] for p in cfg["arm"]]; ds=[p[1] for p in cfg["arm"]]
    for y in range(H):
        yp=y/u
        if yp<ys[0]: continue
        t=np.interp(yp,ys,ds)*u
        for side,part in ((-1,1),(1,2)):   # resimde sol = karakterin sagi
            lo,hi=int(cx+side*(t-2.2*u)),int(cx+side*(t+3*u))
            xs=range(lo,hi,side)
            gap=[x for x in xs if 0<=x<W and not op[y,x]]
            cut=min(gap,key=lambda x:abs(x-(cx+side*t))) if gap else cx+side*t
            limit=ys[-1] if yp>ys[-1] else 100
            if yp>ys[-1] and not gap: continue
            x=np.arange(W); m=(x-cut)*side>0
            lab[y,m&op[y]]=part
    hem=cfg["hem"]*u
    for y in range(int(hem),H):
        for side,part,shin in ((-1,3,5),(1,4,6)):
            x=np.arange(W); m=((x-cx)*side>=0)&op[y]&(lab[y]==0)
            lab[y,m]=shin if (cfg["hem"]<68 and y>73*u) else part
    return lab

def depth(mask,factor):
    H,W=mask.shape; z=np.zeros((H,W))
    for y in range(H):
        xs=np.where(mask[y])[0]
        if not len(xs): continue
        for run in np.split(xs,np.where(np.diff(xs)>1)[0]+1):
            c=(run[0]+run[-1])/2; h=(run[-1]-run[0])/2+1
            z[y,run]=np.sqrt(np.maximum(h*h-(run-c)**2,0))
    z=nd.gaussian_filter(z,(3,1.5))*factor
    edge=nd.distance_transform_edt(mask)
    return z*np.clip(edge/5,0,1)**.5*mask

def build(name,cfg):
    big=name=="KemalUsta"
    H=1024 if big else 512; W=H//2
    img=load(name,H,W); op=img[...,3]>110
    u=(H-4)/100.0; cx=W/2
    lab=segment(op,cfg,u,cx)
    scale=cfg["h"]/(H-4)                       # piksel -> metre
    # kaplama: on + arka yan yana, kenar renkleri disari tasirilir
    back=backside(img,cfg,u,cx)
    idx=nd.distance_transform_edt(img[...,3]<128,return_distances=False,return_indices=True)
    atlas=np.zeros((H,W*2,4),np.uint8)
    for k,t in enumerate((img,back)):
        rgb=t[...,:3][tuple(idx)]
        atlas[:,k*W:(k+1)*W,:3]=rgb; atlas[:,k*W:(k+1)*W,3]=img[...,3]
    Image.fromarray(atlas).save(f"{OUT}/{name}.png")
    step=8 if big else 4
    nx,ny=W//step,H//step
    cell=np.zeros((ny,nx),int)-1
    for j in range(ny):
        for i in range(nx):
            o=op[j*step:(j+1)*step,i*step:(i+1)*step]
            al=img[j*step:(j+1)*step,i*step:(i+1)*step,3]
            if not (al>40).any(): continue
            v=lab[j*step:(j+1)*step,i*step:(i+1)*step][o]
            if not len(v): v=lab[max(0,j*step-4):(j+1)*step+4,max(0,i*step-4):(i+1)*step+4].ravel()
            cell[j,i]=np.bincount(v).argmax()
    def wp(px,py,z=0): return np.array((-(px-cx)*scale,(H-2-py)*scale,z*scale))
    hem=cfg["hem"]
    piv={"govde":wp(cx,hem*u),
         "kolSag":wp(cx-8*u,(cfg["arm"][0][0]+2.5)*u),"kolSol":wp(cx+8*u,(cfg["arm"][0][0]+2.5)*u),
         "bacakSag":wp(cx-5*u,hem*u),"bacakSol":wp(cx+5*u,hem*u),
         "baldirSag":wp(cx-6*u,74*u),"baldirSol":wp(cx+6*u,74*u)}
    out=bytearray(); parts=[]
    pix=np.where(op,lab,-1)
    zg={0:depth(pix==0,.62),1:depth(pix==1,.95),2:depth(pix==2,.95),3:depth(np.isin(pix,(3,5)),.85),4:depth(np.isin(pix,(4,6)),.85)}
    neck=int((cfg["face"][0]+cfg["face"][2])*u); zg[0][:neck]=depth(pix==0,.9)[:neck]
    for pid,pname in enumerate(PARTS):
        cells=cell==pid
        # eklemlerde bosluk gorunmesin diye ust parca alt parcanin kokunu da tasir
        jj,ii=np.mgrid[0:ny,0:nx]; cyv=(jj+.5)*step; cxv=(ii+.5)*step
        def near(child,pv,r): 
            p=piv[pv]; px=cx-p[0]/scale; py=H-2-p[1]/scale
            return (cell==child)&((cxv-px)**2+(cyv-py)**2<(r*u)**2)
        if pname=="govde":
            cells=cells|near(1,"kolSag",3.2)|near(2,"kolSol",3.2)|((np.isin(cell,(3,4)))&(cyv<(hem+2.5)*u))
        if pname=="bacakSag": cells=cells|((cell==5)&(cyv<78*u))
        if pname=="bacakSol": cells=cells|((cell==6)&(cyv<78*u))
        if not cells.any(): continue
        pm=np.kron(cells,np.ones((step,step),bool))&op
        group={0:0,1:1,2:2,3:3,5:3,4:4,6:4}[pid]
        z=zg[group]
        zmax=nd.maximum_filter(z,step)
        def zv(px,py):
            px=min(W-1,px); py=min(H-1,py)
            a=op[max(0,py-1):py+1,max(0,px-1):px+1]
            v=float(z[max(0,py-2):py+3,max(0,px-2):px+3].max())
            return float(z[py,px]) if a.all() else v*.25
        V,N,UV,T=[],[],[],[]
        for side in (1,-1):
            index={}
            def vid(i,j):
                if (i,j) not in index:
                    px,py=i*step,j*step; d=zv(px,py)
                    p=wp(px,py,side*(d+0.6))-piv[pname]
                    gx=(zv(min(W-1,px+step),py)-zv(max(0,px-step),py))/(2*step)
                    gy=(zv(px,min(H-1,py+step))-zv(px,max(0,py-step)))/(2*step)
                    n=np.array((-gx,gy,side*1.0)); n/=np.linalg.norm(n)
                    u_=px/(2*W)+(0 if side>0 else .5)
                    index[(i,j)]=len(V); V.append(p); N.append(n); UV.append((u_,1-py/H))
                return index[(i,j)]
            for j,i in zip(*np.where(cells)):
                a,b,c,d=vid(i,j),vid(i+1,j),vid(i+1,j+1),vid(i,j+1)
                T+= [a,b,c,a,c,d] if side>0 else [a,c,b,a,d,c]
        parts.append((pname,piv[pname],np.array(V,"<f4"),np.array(N,"<f4"),np.array(UV,"<f4"),np.array(T,"<u2")))
    out+=struct.pack("<fi",cfg["h"],len(parts))
    for pname,p,V,N,UV,T in parts:
        out+=struct.pack("<B",len(pname))+pname.encode()+struct.pack("<3f",*p)+struct.pack("<i",len(V))
        out+=V.tobytes()+N.tobytes()+UV.tobytes()+struct.pack("<i",len(T))+T.tobytes()
    open(f"{OUT}/{name}.bytes","wb").write(out)
    print(name,sum(len(p[5]) for p in parts)//3,"ucgen",[p[0] for p in parts].__len__(),"parca")
    return atlas,parts

# --- denetim cizimi (ressam algoritmasi) ---
def preview(atlas,parts,yaw,pose=0,S=330):
    from PIL import ImageDraw
    im=Image.new("RGBA",(S,S*2),(110,140,120,255)); d=ImageDraw.Draw(im)
    c,s=np.cos(yaw),np.sin(yaw); tris=[]
    H,W=atlas.shape[:2]
    for pname,p,V,N,UV,T in parts:
        ang=0
        if pose: ang={"kolSag":.5,"kolSol":-.5,"bacakSag":-.45,"bacakSol":.45,"baldirSag":-.3,"baldirSol":.7}.get(pname,0)
        R=np.array([[1,0,0],[0,np.cos(ang),-np.sin(ang)],[0,np.sin(ang),np.cos(ang)]])
        P=V@R.T+p
        X=P[:,0]*c+P[:,2]*s; Z=-P[:,0]*s+P[:,2]*c
        sx=S/2-X*S/1.3; sy=S*2-20-P[:,1]*S/1.0
        for t in T.reshape(-1,3):
            uv=UV[t].mean(0); col=atlas[min(H-1,int((1-uv[1])*H)),min(W-1,int(uv[0]*W))]
            if col[3]<110: continue
            tris.append((Z[t].mean(),[(sx[i],sy[i]) for i in t],tuple(col[:3])))
    for z,pts,col in sorted(tris,key=lambda t:t[0]): d.polygon(pts,fill=col)
    return im

if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True)
    sheets=[Image.new("RGB",(330*5,660*3)) for _ in range(3)]
    for k,(name,cfg) in enumerate(sorted(C.items())):
        atlas,parts=build(name,cfg)
        for sh,(yaw,pose) in zip(sheets,((0,0),(.75,1),(3.14,0))):
            sh.paste(preview(atlas,parts,yaw,pose),((k%5)*330,(k//5)*660))
    for i,sh in enumerate(sheets): sh.save(f"/tmp/chars{i}.jpg")
