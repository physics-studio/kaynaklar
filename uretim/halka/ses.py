import json,numpy as np,wave
p=json.load(open("plan.json")); SR=44100; FPS=30; N=json.load(open("son.json"))["toplam"]; n=int(N/FPS*SR)
rng=np.random.default_rng(3)
t=np.arange(n)/SR
sp=np.zeros(N); prev=None
for i,(k,ov) in enumerate(p["frames"]):
    o=p["poses"][k]
    sp[i]=0 if (k==prev or o["fly"]) else o["v"]
    prev=k
s=np.interp(t,np.arange(N)/FPS,sp); s=np.convolve(s,np.ones(2205)/2205,"same")
def lp(x,a):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(f/a)**2),len(x))
noise=rng.standard_normal(n)
rum=lp(noise,220); rum/=np.abs(rum).max()
hiss=lp(noise,1800)-lp(noise,500); hiss/=np.abs(hiss).max()
clack=np.sin(2*np.pi*np.cumsum(s/0.85)/SR); clack=(clack>0.97)*hiss
a=rum*(s/20)*0.55+hiss*(s/20)**2*0.18+clack*(s/20)*0.25
def hit(at,f,dur,g):
    i=int(at*SR); m=int(dur*SR); x=np.arange(m)/SR
    w=g*np.sin(2*np.pi*f*x)*np.exp(-x*6/dur); a[i:i+m]+=w[:max(0,min(m,n-i))]
imp=next(i for i,(k,ov) in enumerate(p["frames"]) if p["poses"][k].get("hit"))
hit(imp/FPS,70,0.7,0.6); hit(imp/FPS,140,0.35,0.35); m=int(0.5*SR); i0=int(imp/FPS*SR); a[i0:i0+m]+=0.4*hiss[:m]*np.exp(-np.arange(m)/SR*9)
K=json.load(open("son.json"))["kapanis"]/FPS+0.3
hit(K+0.75,520,0.5,0.16); hit(K+1.4,660,0.6,0.12); hit(K+2.2,880,1.2,0.12)
prev=None
for i,(k,ov) in enumerate(p["frames"]):
    if ov!=prev:
        if ov.endswith("f"): hit(i/FPS,110,0.6,0.35)
        if ov=="coz": hit(i/FPS,660,0.9,0.14); hit(i/FPS+0.12,990,0.9,0.11)
        if ov.startswith("a"): hit(i/FPS,900,0.08,0.18)
    prev=ov
a=np.clip(a*0.8,-0.9,0.9)
w=wave.open("ses.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes()); w.close()
