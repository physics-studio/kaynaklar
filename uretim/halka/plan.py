import math,json
G=10; R=8; base=0.9
src=open('sahne.py').read()
exec(src.split("# ---- path (x,z) + depth y")[1].split("base=0.9")[0])
pts=[(x,y,z) for x,z,y in P]
S=[0]
for i in range(1,len(pts)): S.append(S[-1]+math.dist(pts[i],pts[i-1]))
def at(s):
    s=max(0,min(S[-1]-1e-4,s)); lo,hi=0,len(S)-1
    while hi-lo>1:
        m=(lo+hi)//2
        if S[m]<=s: lo=m
        else: hi=m
    f=(s-S[lo])/(S[hi]-S[lo]); a,b=pts[lo],pts[hi]
    p=[a[k]+(b[k]-a[k])*f for k in range(3)]
    def tan(i):
        u,v=pts[max(0,i-1)],pts[min(len(pts)-1,i+1)]; d=[v[k]-u[k] for k in range(3)]; n=math.hypot(*d); return [c/n for c in d]
    t0,t1=tan(lo),tan(hi); t=[t0[k]+(t1[k]-t0[k])*f for k in range(3)]; n=math.hypot(*t)
    return p,[c/n for c in t],lo
# araç kesiti (ağırlık merkezine göre, sahnedeki ölçek 1.35)
CM=1.2
SHAPE=[(x*1.35,(z+0.06/1.35)*1.35-CM-0.06) for x,z in [(-1.55,0.42),(1.35,0.42),(1.85,0.68),(1.75,0.95),(1.0,1.2),(-1.05,1.55),(-1.5,1.6),(-1.65,0.8),(-1.35,0.04),(-0.75,0.04),(0.75,0.04),(1.35,0.04),(-0.48,2.05),(0.42,2.05)]]
GZ=0.02-base   # beton zemin
def sim(h0,dummy):
    s=next(S[i] for i in range(len(pts)) if pts[i][2]<=h0+1e-9); v=0; t=0; dt=0.0005; out=[]; nxt=0
    det=None; cost=2*(R-h0)/(3*R)
    while s<S[-1]-0.5:
        p,T,i=at(s)
        th=math.atan2(p[0],R-p[2])%(2*math.pi)
        in_loop=p[2]>0.5 and abs(math.hypot(p[0],p[2]-R)-R)<0.05
        if h0<19.99 and in_loop and p[2]>R and math.cos(th)<=cost: det=(t,p,T,v,i); break
        if t>=nxt: out.append({"t":t,"p":p,"T":T,"v":v,"fly":0,"top":p[2],"m":dummy}); nxt+=1/300
        v+= -G*T[2]*dt; s+=max(v,0.02)*dt; t+=dt
    if not det: return out
    t0,p,T,v,i=det
    th=math.atan2(T[2],T[0]); N=(-math.sin(th),math.cos(th))
    x=p[0]+N[0]*CM; z=p[2]+N[1]*CM; y=p[1]
    vy=v*(pts[i+1][1]-pts[i][1])/(S[i+1]-S[i])
    vx=v*math.cos(th); vz=v*math.sin(th); om=v/R
    k=0.0; h=1/3000; I=2.1; hit=None; nxt=0
    while k<6:
        if k>=nxt-1e-9:
            n=(-math.sin(th),math.cos(th))
            q=[x-n[0]*CM,y,z-n[1]*CM]
            out.append({"t":t0+k,"p":q,"T":[math.cos(th),0,math.sin(th)],"v":math.hypot(vx,vz),"fly":k+1e-6,"top":max(0,q[2]),"m":dummy,"hit":0 if hit is None else 1,"com":[x,y,z]}); nxt+=1/300
        vz-=G*h; x+=vx*h; z+=vz*h; th+=om*h; y+=vy*h
        c,sn=math.cos(th),math.sin(th)
        low=0
        for lx,lz in SHAPE:
            rx=lx*c-lz*sn; rz=lx*sn+lz*c; pen=GZ-(z+rz); low=max(low,pen)
            if pen>0:
                if hit is None: hit=k
                un=vz+om*rx
                if un<0:
                    e=0.2 if un<-1.5 else 0
                    J=-(1+e)*un/(1+rx*rx/I); vz+=J; om+=rx*J/I
                    ut=vx-om*rz
                    Jt=max(-0.6*J,min(0.6*J,-ut/(1+rz*rz/I))); vx+=Jt; om+=-rz*Jt/I
        z+=low*0.5
        if hit is not None: vy*=0.995; om*=0.9998
        if hit is not None and k>hit+2.2: break
        k+=h
    return out
FPS=30; frames=[]; poses={}
sims={16:sim(16,1),20:sim(20,0)}
def key(h,idx):
    k=f"{h}_{idx}"; poses[k]=sims[h][idx]; return k
def hold(h,idx,ov,sec):
    for _ in range(int(sec*FPS)): frames.append((key(h,idx),ov))
def run(h,ov,i0,i1,rate):
    t=sims[h][i0]["t"]; i=i0
    while i<i1:
        frames.append((key(h,i),ov)); t+=rate/FPS
        while i<i1 and sims[h][i]["t"]<t: i+=1
def near(h,cond): return next(i for i,o in enumerate(sims[h]) if cond(o))
o=sims[16]; d=near(16,lambda q:q["fly"]>0); sl=near(16,lambda q:q["t"]>=o[d]["t"]-0.35)
imp=near(16,lambda q:q.get("hit")==1)
hold(16,0,"hook",2.0)
run(16,"a16",0,sl,1.0); run(16,"a16",sl,d,0.4); run(16,"a16f",d,imp,0.55); run(16,"a16f",imp,len(o)-1,0.8); hold(16,len(o)-1,"a16f",0.5)
o=sims[20]; top=near(20,lambda q:q["p"][2]>=15.995 and -1<q["p"][0]<=0.05)
sl=near(20,lambda q:q["t"]>=o[top]["t"]-0.45)
hold(20,0,"a20",0.7); run(20,"a20",0,sl,1.0); run(20,"a20",sl,top,0.4)
hold(20,top,"coz",4.5)
aft=near(20,lambda q:q["t"]>=o[top]["t"]+0.45)
run(20,"son",top,aft,0.4); run(20,"son",aft,len(o)-1,1.0); hold(20,len(o)-1,"son",0.4)
json.dump({"frames":frames,"poses":poses},open("plan.json","w"))
print(len(frames)/FPS,"s",len(poses),"poses")
last=sims[16][-1]; print("çarpma anı",sims[16][imp]["fly"],sims[16][imp]["com"],"son",last["com"],last["T"],last["v"])
# raylara değme kontrolü (uçuş boyunca en küçük boşluk)
rails=[]
for i,p in enumerate(pts):
    T=at(S[i])[1]; n=(-T[2],T[0])
    for sy,dn,r in ((-0.65,0,0.13),(0.65,0,0.13),(0,-0.55,0.24)): rails.append((p[0]+n[0]*dn,p[1]+sy,p[2]+n[1]*dn,r,i))
worst=9
for q in sims[16]:
    if q["fly"]<0.7: continue
    th=math.atan2(q["T"][2],q["T"][0]); c,sn=math.cos(th),math.sin(th); cx,cy,cz=q["com"]
    for rx_,ry,rz_,r,i in rails:
        dx,dz=rx_-cx,rz_-cz
        lx=dx*c+dz*sn; lz=-dx*sn+dz*c
        g=math.hypot(max(abs(lx)-2.25,0),max(abs(ry-cy)-1.05,0),max(-1.2-lz,lz-1.0,0))-r
        if g<worst: worst=g; w=(round(q["fly"],2),i,round(g,2))
print("en yakın boşluk",w)
