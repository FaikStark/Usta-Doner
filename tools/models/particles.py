"""Parcacik simulasyonu: duman, buhar, kivilcim, dusen yaprak, toz."""
import numpy as np,cv2

class Emitter:
    def __init__(s,pos,rate,life,vel,spread,size,color,alpha,kind="smoke",buoy=0,drag=.6,box=(0,0,0)):
        s.__dict__.update(locals()); s.acc=0

class System:
    def __init__(s,seed=1):
        s.r=np.random.default_rng(seed); s.E=[]; s.t=0
        s.p=np.zeros((0,3)); s.v=np.zeros((0,3)); s.age=np.zeros(0); s.life=np.zeros(0); s.e=np.zeros(0,int); s.ph=np.zeros(0)
        y,x=np.mgrid[0:64,0:64]/63*2-1; n=cv2.resize(s.r.random((9,9)).astype(np.float32),(64,64),interpolation=cv2.INTER_CUBIC)
        s.puff=np.clip(np.exp(-(x*x+y*y)*3.2)*(.55+n*.9)-.03,0,1).astype(np.float32)
    def add(s,e): s.E.append(e)
    def step(s,dt):
        s.t+=dt
        for i,e in enumerate(s.E):
            e.acc+=e.rate*dt; n=int(e.acc); e.acc-=n
            if not n: continue
            s.p=np.vstack([s.p,np.array(e.pos)+(s.r.random((n,3))-.5)*np.array(e.box)])
            s.v=np.vstack([s.v,np.array(e.vel)+s.r.normal(0,e.spread,(n,3))])
            s.age=np.r_[s.age,np.zeros(n)]; s.life=np.r_[s.life,e.life*s.r.uniform(.7,1.3,n)]; s.e=np.r_[s.e,np.full(n,i)]; s.ph=np.r_[s.ph,s.r.random(n)*6.28]
        if not len(s.age): return
        p=s.p; t=s.t
        # ruzgar + basit girdap alani
        turb=np.stack([np.sin(p[:,1]*2.1+t*1.3+p[:,2])+np.sin(p[:,2]*3.3-t),np.sin(p[:,0]*1.7+t*.9)*.4,np.cos(p[:,0]*2.6-t*1.1+p[:,1])],1)
        for i,e in enumerate(s.E):
            m=s.e==i
            if not m.any(): continue
            if e.kind=="leaf":
                s.v[m]+=(np.array([.5,-.5,.12])+turb[m]*.55+np.c_[np.sin(t*4+s.ph[m]),np.zeros(m.sum()),np.cos(t*3+s.ph[m])]*.5-s.v[m]*.9)*dt
            elif e.kind=="spark":
                s.v[m]+=(np.array([0,.6,0])+turb[m]*1.5-s.v[m]*1.2)*dt
            else:
                s.v[m]+=(np.array([.16,e.buoy,.05])+turb[m]*.22-s.v[m]*e.drag)*dt
        s.p+=s.v*dt; s.age+=dt
        lf=np.array([e.kind=="leaf" for e in s.E])[s.e]
        ground=lf&(s.p[:,1]<.2); s.p[ground,1]=.2; s.v[ground]*=.5
        k=s.age<s.life
        for a in ("p","v","age","life","e","ph"): setattr(s,a,getattr(s,a)[k])
    def warmup(s,sec):
        for _ in range(int(sec*24)): s.step(1/24)
    def draw(s,img,depth,cam):
        out=img.copy(); H,W=depth.shape; eye,R,k=cam
        V=(s.p-eye)@R.T
        for i in np.argsort(-V[:,2]):
            x,y,z=V[i]
            if z<.3: continue
            e=s.E[s.e[i]]; f=s.age[i]/s.life[i]
            sx=W/2+x/z*k; sy=H/2-y/z*k
            grow=e.size*(1+2.6*f) if e.kind=="smoke" else e.size
            rad=max(grow*k/z,.8)
            if sx<-rad or sy<-rad or sx>W+rad or sy>H+rad or rad>W/4: continue
            a=e.alpha*min(1,f*7)*(1-f)**1.2 if e.kind in("smoke","spark") else e.alpha*min(1,(1-f)*5)
            d=max(int(rad*2),2)
            if e.kind=="leaf":
                st=np.zeros((d*4,d*4),np.uint8); ang=np.degrees(s.ph[i]+s.t*2.5)
                a_=np.radians(ang); u=np.array([np.cos(a_),np.sin(a_)])*d*1.9; v=np.array([-u[1],u[0]])*(.14+.3*abs(np.sin(s.t*3+s.ph[i]))); c_=np.array([d*2,d*2])
                cv2.fillPoly(st,[np.int32([c_+u,c_+u*.2+v,c_-u*.6+v*.6,c_-u,c_-u*.6-v*.6,c_+u*.2-v])],255)
                spr=cv2.resize(st,(d,d),interpolation=cv2.INTER_AREA).astype(np.float32)/255
            else:
                spr=cv2.resize(s.puff,(d,d),interpolation=cv2.INTER_AREA)
                if e.kind=="spark": spr=spr**2*1.6
            x0,y0=int(sx-d/2),int(sy-d/2); xa,ya=max(x0,0),max(y0,0); xb,yb=min(x0+d,W),min(y0+d,H)
            if xa>=xb or ya>=yb: continue
            al=spr[ya-y0:yb-y0,xa-x0:xb-x0]*a
            al=al*np.clip((depth[ya:yb,xa:xb]-z)/.35+.3,0,1)*(depth[ya:yb,xa:xb]>z-.15)
            col=np.array(e.color,np.float32)
            if e.kind=="leaf": col=col*(.7+.5*abs(np.sin(s.t*2+s.ph[i])))
            reg=out[ya:yb,xa:xb]
            if e.kind in("spark","dust"): reg+=al[...,None]*col
            else: reg+=al[...,None]*(col-reg)
        return out

def doner_setup(DX,seed=3):
    S=System(seed)
    x=DX+3.2; z=-2.15
    S.add(Emitter((x,2.4,z),22,3.6,(0,.55,.12),.09,.14,(.62,.6,.58),.42,"smoke",.25,.55,(.6,.05,.3)))
    S.add(Emitter((x,1.25,z+.22),26,.9,(0,.7,.2),.22,.012,(4,1.5,.3),.8,"spark",box=(.5,.5,.1)))
    S.add(Emitter((DX+.1,.95,-1.4),7,2.0,(0,.28,0),.03,.035,(.85,.85,.85),.3,"smoke",.1,.8,(.1,0,.1)))
    S.add(Emitter((DX+4,6.5,.5),7,9,(.3,-.4,0),.25,.05,(.2,.17,.025),1.0,"leaf",box=(16,3,6)))
    S.add(Emitter((DX+3,2.4,1.0),30,5,(.05,.02,0),.04,.008,(.55,.4,.22),.7,"dust",box=(10,4,6)))
    S.add(Emitter((-24,17.5,-8),9,6,(.2,.9,0),.12,.3,(.5,.5,.52),.4,"smoke",.2,.4,(.3,0,.3)))
    return S
