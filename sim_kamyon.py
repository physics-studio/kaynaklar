"""Iki kamyon: kopru mu vadi mi? Kullanim: python sim_kamyon.py [t cikti.png]
Model: surtunme yok, motor kapali; L=160 m, vadi derinligi 6 m, giris hizi 36 km/sa, 40 t, g=10."""
import math, subprocess, sys
from PIL import Image, ImageDraw
from sim_ornek_ipi2 import C,W,H,FPS,T,S,INK,GRAY,RED,BLUE,O,BG,LOGO,q,font
L,D,V0,Mk,G=160.0,6.0,10.0,40000,10.0
HIZLI,BAS=2.0,.8
def derin(x): return D*(1-math.cos(2*math.pi*x/L))/2 if 0<x<L else 0.0
def egim(x): return D*math.pi/L*math.sin(2*math.pi*x/L) if 0<x<L else 0.0
def hiz(x): return math.sqrt(V0*V0+2*G*derin(x))
dt=.002
def yol(vadi):
    x,tau,P=0.0,0.0,[0.0]
    while tau<30:
        x+= (hiz(x)/math.hypot(1,egim(x)) if vadi else V0)*dt; tau+=dt; P.append(x)
    return P
KOPRU,VADI=yol(False),yol(True)
def varis(P): return next(i for i,x in enumerate(P) if x>=L)*dt
TK,TV=varis(KOPRU),varis(VADI)
def konum(P,t):
    tau=(t-BAS)*HIZLI
    if tau<0: return V0*tau  # baslangic oncesi birlikte yaklasirlar
    return P[min(int(tau/dt),len(P)-1)]
PPM=22.0                 # sahne olcegi: 22 px = 1 m (yatay ve dusey ayni)
YK,YV=700,885            # kopru ve vadi yolu (iki serit, ust uste gorunsun diye kaydirilmis)
AKS=(1.9,3.25,4.6,12.9,15.6)   # kamyonun arkasindan itibaren aks yerleri (m)
def tir(renk,koyu,don):
    """16,5 m x 4 m cekici + dorse, yandan"""
    U=PPM*S; W2,H2=18.5,6.0
    im=Image.new('RGBA',(int(W2*U),int(H2*U)),(0,0,0,0)); d=ImageDraw.Draw(im)
    pt=lambda x,h:((x+1)*U,(5.0-h)*U)     # x: arkadan m, h: yerden m
    def R(x0,h0,x1,h1,f,o=INK,r=.08,w=1.6): d.rounded_rectangle([pt(x0,h1),pt(x1,h0)],r*U,fill=f,outline=o,width=int(w*S) if o else 0)
    def P(L,f,o=INK,w=1.6):
        d.polygon([pt(*p) for p in L],fill=f)
        if o: d.line([pt(*p) for p in L+[L[0]]],fill=o,width=int(w*S),joint='curve')
    # sasi, depo, koruma bari
    R(.2,1.0,13.4,1.28,(72,72,78)); R(11.6,.82,16.3,1.15,(62,62,68))
    R(5.8,.62,10.6,.78,(150,150,156))
    for x in (6.2,8.2,10.2): R(x,.75,x+.1,1.05,(120,120,126),None)
    R(13.7,.55,14.7,1.1,(196,198,204),r=.25)
    # dorse
    R(0,1.25,13.6,4.0,renk,r=.12,w=2)
    R(.12,3.72,13.48,3.88,koyu,None); R(.12,1.38,13.48,1.54,koyu,None)
    for i in range(1,11): d.line([pt(i*1.24,1.56),pt(i*1.24,3.7)],fill=koyu,width=int(1.2*S))
    R(1.6,2.35,12.0,3.05,(250,247,240),None,.1)
    d.text(pt(6.8,2.7),'Physics Studio',font=font(int(PPM*.55),'bold'),fill=INK,anchor='mm')
    R(-.06,1.55,.1,2.0,(222,60,50)); R(0,.5,.2,1.2,(60,60,66),None)
    # cekici kabin
    P([(14.15,1.15),(14.15,3.75),(14.4,3.95),(15.75,3.95),(16.15,3.6),(16.45,2.5),(16.5,1.0),(16.2,.7),(15.0,.7),(14.9,1.15)],renk,INK,2)
    P([(15.25,2.55),(15.25,3.5),(15.95,3.5),(16.22,2.55)],(206,228,242))
    d.line([pt(15.45,3.42),pt(15.85,2.65)],fill=(255,255,255),width=int(1.4*S))
    d.line([pt(15.1,1.2),pt(15.1,3.6)],fill=koyu,width=int(1.4*S)); R(15.25,2.2,15.55,2.32,koyu,None)
    R(16.33,2.55,16.62,3.15,(50,50,54)); R(16.3,1.35,16.52,1.7,(255,226,140)); R(16.15,.7,16.55,1.05,(84,84,90))
    R(14.2,3.95,15.6,4.12,koyu,None,.05); R(13.85,1.2,14.05,4.05,(150,150,156))
    # tekerlekler
    r=.55
    for x in AKS:
        cx,cy=pt(x,r)
        def D(rr,f,o=None,w=0): d.ellipse([cx-rr*U,cy-rr*U,cx+rr*U,cy+rr*U],fill=f,outline=o,width=w)
        D(r+.08,(236,230,218,0)); D(r,(38,36,35),INK,int(1.6*S)); D(.34,(178,180,186),INK,int(S)); D(.11,(90,90,96))
        d.line([(cx,cy),(cx+.32*U*math.cos(don),cy+.32*U*math.sin(don))],fill=(70,70,76),width=int(3*S))
        mx_,my_=cx+.43*U*math.cos(don),cy+.43*U*math.sin(don)
        d.ellipse([mx_-.08*U,my_-.08*U,mx_+.08*U,my_+.08*U],fill=(245,245,245))
    for x0,x1 in ((1.2,5.3),(12.2,13.6),(14.95,16.25)):
        d.arc([pt(x0,1.45)[0],pt(x0,1.45)[1],pt(x1,.3)[0],pt(x1,.3)[1]],195,345,fill=(52,50,50),width=int(2.2*S))
    return im
def kamyon(c,x,cam,yolu,renk,koyu):
    """x: kamyonun orta noktasi (m). Arka ve on aks yola oturur."""
    sx=lambda xx:540+(xx-cam)*PPM
    xr,xf=x-8.25+AKS[1],x-8.25+AKS[4]
    ax,ay,bx,by=sx(xr),yolu(xr),sx(xf),yolu(xf); a=math.atan2(by-ay,bx-ax)
    im=tir(renk,koyu,x/.55)
    U=PPM*S; merkez=((AKS[1]+AKS[4])/2+1)*U, 5.0*U
    im=im.rotate(-math.degrees(a),resample=Image.BICUBIC,center=merkez)
    c.img.paste(im,(int((ax+bx)/2*S-merkez[0]),int(((ay+by)/2)*S-merkez[1])),im)
    return sx(x)
def v2(v): return f'{v:.1f}'.replace('.',',')
def kare(t):
    c=C(); tau=max(0,(t-BAS)*HIZLI)
    xk=konum(KOPRU,t); xv=konum(VADI,t)
    vv=hiz(xv); vk=V0
    c.text(540,150,'Biri köprüden, biri vadiden:',56)
    c.text(540,222,'hangi kamyon önce varır?',56)
    c.text(540,288,'motorlar boşta, sürtünme yok, ikisi de 36 km/sa ile giriyor  ·  2 kat hızlı',27,GRAY)
    c.img.paste(LOGO,(60*S,322*S))
    cam=(xk+xv)/2
    sx=lambda x:540+(x-cam)*PPM
    wx=lambda p:cam+(p-540)/PPM
    yv=lambda x:YV+derin(x)*PPM
    ky=lambda x:YK-4
    # uzak tepeler ve agaclar (yavas kayar)
    c.d.polygon(q([(0,1070)]+[(p,700-46*math.sin((p+cam*4)/190)-18*math.sin((p+cam*4)/83)) for p in range(0,1081,20)]+[(1080,1070)]),fill=(231,234,214))
    pts=[(p,yv(wx(p))) for p in range(-20,1101,12)]
    c.d.polygon(q([(p,y-30) for p,y in pts]+[(1100,1070),(-20,1070)]),fill=(228,213,184))
    for i in range(-8,48):
        x0=i*7+3; p=sx(x0)
        if -40<p<1120:
            h=46+(i*37)%34; g=yv(x0)-20
            c.line([(p,g),(p,g-h*.5)],(120,92,66),6); c.circ(p,g-h*.7,h*.36,(150,176,128),(96,122,84),2)
    for x in range(-40,321,20):
        p=sx(x)
        if -40<p<1120:
            g=yv(x)-14
            c.poly([(p-11,YK+22),(p+11,YK+22),(p+14,g),(p-14,g)],(196,193,186),(118,114,108),2)
            c.poly([(p-22,g-6),(p+22,g-6),(p+22,g+4),(p-22,g+4)],(166,162,154),(118,114,108),2)
    c.line([(p,y+10) for p,y in pts],(78,74,72),20); c.line(pts,(150,142,130),3)
    for i in range(-10,60):
        x0=i*5
        if -30<sx(x0)<1110: c.line([(sx(x0+k*.6),yv(x0+k*.6)+11) for k in range(5)],(245,238,220),2.5)
    # kopru ayaklari, tabliye, korkuluk
    c.poly([(-20,YK),(1100,YK),(1100,YK+22),(-20,YK+22)],(166,162,154),None); c.line([(-20,YK),(1100,YK)],(78,74,72),8)
    for i in range(-10,100):
        p=sx(i*2.5)
        if -10<p<1090: c.line([(p,YK+22),(p,YK+36)],(118,114,108),2)
    c.line([(-20,YK+36),(1100,YK+36)],(118,114,108),2.5)
    for y,yazi in ((YK+58,'KÖPRÜ'),(1052,"VADİ YOLU")):
        c.d.rounded_rectangle(q([(30,y-17),(54+len(yazi)*22,y+17)]),6*S,fill=BG); c.text(44,y,yazi,26,INK,'l','bold')
    # bitis
    fx=sx(L)
    if -60<fx<1120:
        c.line([(fx,520),(fx,yv(L)-22)],INK,5)
        for i in range(4):
            for j in range(3):
                c.d.rectangle(q([(fx+i*16,520+j*16),(fx+16+i*16,536+j*16)]),fill=INK if (i+j)%2==0 else (255,255,255))
    px=kamyon(c,xk,cam,ky,(184,50,58),(140,34,44))
    qx=kamyon(c,xv,cam,yv,(56,90,178),(38,64,136))
    for lx,ly,v,col in ((px,YK-120,vk,RED),(qx,yv(xv)-120,vv,BLUE)):
        lx=max(90,min(990,lx))
        c.d.rounded_rectangle(q([(lx-78,ly-21),(lx+78,ly+21)]),8*S,fill=BG); c.text(lx,ly,f'{v*3.6:.0f} km/sa',32,col)
    # kus bakisi konum seridi
    mx=lambda x:420+(x+10)/270*600
    c.text(420,420,'tüm yol (160 m)',23,GRAY,'l')
    c.line([(mx(-10),455),(mx(260),455)],(120,116,110),3); c.line([(mx(-10),490),(mx(0),490)]+[(mx(i),490+derin(i)*4) for i in range(0,161,4)]+[(mx(260),490)],(120,116,110),3)
    c.line([(mx(L),440),(mx(L),505)],INK,3)
    c.circ(mx(xk),455,9,RED,None); c.circ(mx(xv),490+derin(xv)*4,9,BLUE,None)
    # enerji (vadi kamyonu)
    yuk=Mk*G*(D-derin(xv))/1e6; har=.5*Mk*vv*vv/1e6
    c.text(540,1100,'vadi kamyonunun enerjisi',27,GRAY)
    ALT=(150,112,50)
    c.runs(1148,[(f'yükseklik {v2(yuk)}',ALT),('  +  ',INK),(f'hareket {v2(har)}',BLUE),(f'  =  {v2(yuk+har)} MJ',INK)],44)
    # hiz - zaman
    X2=lambda s:110+s/18*480; Y2=lambda v:1560-v*5
    c.text(70,1220,'hız (km/sa)',28,GRAY,'l')
    c.arrow((X2(0),Y2(0)),(X2(18)+25,Y2(0)),INK,2.5); c.arrow((X2(0),Y2(0)),(X2(0),1245),INK,2.5)
    for v in (20,40,60): c.text(X2(0)-12,Y2(v),str(v),23,GRAY,'r'); c.line([(X2(0)-5,Y2(v)),(X2(0),Y2(v))],INK,2)
    for s in (0,5,10,15): c.text(X2(s),Y2(0)+22,str(s),23,GRAY)
    c.text(X2(9),Y2(0)+54,'gerçek zaman (s)',25,GRAY)
    n=int(min(tau,18)*20)
    if n>1:
        for P,col,f in ((KOPRU,RED,lambda x:V0),(VADI,BLUE,hiz)):
            c.line([(X2(i/20),Y2(f(P[int(i/20/dt)])*3.6)) for i in range(n+1)],col,4)
            c.circ(X2(n/20),Y2(f(P[int(n/20/dt)])*3.6),8,col,None)
    # enerji cubuklari
    for bx,v,col,ad in ((720,yuk,ALT,'yükseklik'),(880,har,BLUE,'hareket')):
        c.d.rectangle(q([(bx,1260),(bx+90,1560)]),fill=(236,230,218))
        c.d.rectangle(q([(bx,1560-v*62),(bx+90,1560)]),fill=col)
        c.line([(bx,1560),(bx+90,1560)],INK,2.5); c.text(bx+45,1590,ad,27,GRAY)
    # sonuc
    if tau>=TV: c.text(300,1690,f'vadi: {v2(TV)} s',44,BLUE,'m','bold')
    if tau>=TK: c.text(780,1690,f'köprü: {v2(TK)} s',44,RED,'m','bold')
    if tau>=TK:
        c.text(540,1775,'Vadi yolu kazanır! Yol daha uzun,',40,O,'m','bold')
        c.text(540,1835,'ama o kamyon yol boyunca daha hızlı.',40,O,'m','bold')
    return c.img.resize((W,H),Image.LANCZOS)
if __name__=='__main__':
    if len(sys.argv)>1: kare(float(sys.argv[1])).save(sys.argv[2]); sys.exit()
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','muzik/technologist.mp3',
     '-filter:a',f'volume=0.8,afade=t=out:st={T-1.2}:d=1.2','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-profile:v','main','-level','4.0','-g','30','-c:a','aac','-ar','48000','-b:a','160k','-t',str(T),'-movflags','+faststart','videolar/kamyon_kanca.mp4'],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): ff.stdin.write(kare(i/FPS).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
