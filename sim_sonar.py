"""Gemi sonari. Kullanim: python sim_sonar.py [t cikti.png]
Model: ses hizi 1500 m/s, donusturucu altinda 150 m derinlik, huzme +-15 derece; olculen mesafe huzme icindeki ilk yanki (en yakin nokta).
Yanki: taban duz oldugu icin ayna kaynaktan (2d derinlikte) yayilan dalga. Gemi 5 m/s."""
import math, subprocess, sys, wave, struct
from PIL import Image
from sim_ornek_ipi2 import C,W,H,FPS,T,S,INK,GRAY,RED,BLUE,O,BG,LOGO,q,font
V,D,U,PPM=1500.0,150.0,5.0,4.4
AGIR=15                       # ses icin agir cekim kati; seyir 12 kat hizli
P1,P2=(0.5,3.5),(7.0,10.0)    # iki agir cekim araligi (video s)
# (video ani, geminin yeri m): sabit hizli parcalar
NOKTA=[(0,0),(0.5,30),(3.5,31),(7.0,241),(10.0,242),(12.0,362)]
XS=241.5                      # batigin guvertesi (geminin ikinci atisi)
YS=560; YT=YS+4*PPM; YD=YT+D*PPM
SX=540; A0=math.radians(15)
KAYA=[(-96,3.5,5),(-41,2,3),(88,4,6),(97,2,3),(131,3,4),(168,5,7),(176,2.5,3),(300,4,5),(331,2.5,4),(384,3,5),(430,4,6)]
def _yum(u): u=min(max(u,0),1); return u*u*(3-2*u)
def zemin(x):
    """engebeli dip (m derinlik); ilk atisin ve batigin altinda duz tortul"""
    w=min(_yum((abs(x-30)-40)/30),_yum((abs(x-XS+4)-42)/30))
    r=2.6*math.sin(x/23+1.3)+1.3*math.sin(x/8.7)+.6*math.sin(x/3.1+2)+.3*math.sin(x/1.4)
    for k,h,g in KAYA:
        if abs(x-k)<g: r+=h*math.sqrt(1-((x-k)/g)**2)
    return D-r*w
def derinlik(x):
    r=x-XS
    if -10<=r<=8: return D-22.5     # batigin ust yapisi
    if -30<=r<=22: return D-10      # batik govde
    return zemin(x)
_kayit={}
def olcum(x):
    k=round(x*2)
    if k not in _kayit: _kayit[k]=ilk_yanki(k/2)
    return _kayit[k]
def ilk_yanki(xg):
    """huzme icindeki en yakin nokta: (mesafe, yatay fark, derinlik)"""
    en=(1e9,0,0)
    for k in range(-90,91):
        dx=k*.5; d=derinlik(xg+dx)
        if abs(math.atan2(dx,d))<=A0+1e-9 and math.hypot(dx,d)<en[0]-1e-6: en=(math.hypot(dx,d),dx,d)
    return en
def gemi_x(t):
    for (t0,x0),(t1,x1) in zip(NOKTA,NOKTA[1:]):
        if t<=t1: return x0+(x1-x0)*(t-t0)/(t1-t0)
    return NOKTA[-1][1]
def v(x,n=0): return f'{x:.{n}f}'.replace('.',',')
def batik(c,xg):
    P=lambda r,h:(SX+(XS+r-xg)*PPM, YD-h*PPM)
    if not -300<P(0,0)[0]<1400: return
    PAS=(124,98,80); KOYU=(70,54,44)
    c.poly([P(-27,-1),P(-30,10),P(22,10),P(18,4),P(14,-1)],PAS,KOYU,2.5)
    c.poly([P(-10,10),P(-10,22.5),P(8,22.5),P(8,10)],(146,120,98),KOYU,2.5)
    for k in range(4): c.circ(*P(-7+k*4,17),4,(84,70,60),KOYU,1)
    for k in range(9): c.circ(*P(-24+k*5,5),3.5,(84,70,60),KOYU,1)
    c.line([P(11,10),P(19,17)],KOYU,4)                      # devrik direk
    c.line([P(-4,3),P(1,8),P(-1,9)],KOYU,2.5)               # yirtik
    for r in (-29,-22,16,21): c.circ(*P(r,0),9,(184,162,126),(130,108,78),1.5)
def gemi(c):
    L=60*PPM; x0=SX-L/2; y=YS
    c.poly([(x0,y-18),(x0+L,y-20),(x0+L-30,y+18),(x0+18,y+18)],(184,50,58),INK,2)
    c.poly([(x0+1,y-18),(x0+L,y-20),(x0+L-9,y-5),(x0+5,y-4)],(64,66,74),INK,2)
    c.poly([(x0+30,y-18),(x0+30,y-48),(x0+110,y-48),(x0+110,y-19)],(246,243,236),INK,2)
    c.poly([(x0+42,y-48),(x0+42,y-68),(x0+90,y-68),(x0+90,y-48)],(246,243,236),INK,2)
    for i in range(4): c.poly([(x0+48+i*10,y-63),(x0+55+i*10,y-63),(x0+55+i*10,y-55),(x0+48+i*10,y-55)],(150,190,215),None)
    for i in range(6): c.circ(x0+40+i*12,y-33,3.5,(150,190,215),INK,1)
    c.poly([(x0+52,y-68),(x0+68,y-68),(x0+66,y-86),(x0+54,y-86)],(169,67,15),INK,2)
    c.line([(x0+180,y-20),(x0+180,y-84)],INK,3); c.line([(x0+162,y-70),(x0+198,y-70)],INK,2)
    c.circ(SX,YT,6,(250,200,60),INK,1.5)
EK=(8,40,28); EC=(130,255,160); EG=(36,96,66)
def cihaz(c,t,xg):
    c.d.rounded_rectangle(q([(36,1362),(1044,1718)]),28*S,fill=(214,208,196),outline=INK,width=3*S)
    x0,y0,x1,y1=62,1382,872,1698
    c.d.rounded_rectangle(q([(x0,y0),(x1,y1)]),12*S,fill=EK,outline=INK,width=3*S)
    Y=lambda d:y0+14+(d-100)/70*(y1-y0-24)
    for d in (110,130,150):
        c.line([(x0+8,Y(d)),(x1-70,Y(d))],EG,1.5); c.text(x1-36,Y(d),f'{d}',24,(120,200,140))
    olcek=2.6; sag=x1-78
    for p in range(x0+8,sag,3):
        x=xg-(sag-p)/olcek; d=olcum(x)[0]; i=int(math.floor(x*2))
        for k,(ust_,alt_,col) in enumerate(((0,4,EC),(4,11,(70,200,110)),(11,22,(38,136,82)),(22,38,(22,90,58)))):
            yy=Y(d)+ust_+((i*7+k*5)%5-2)
            c.d.rectangle(q([(p,yy),(p+3,min(yy+alt_-ust_+1,y1-6))]),fill=col)
        for k in range(2):                       # su icindeki parazit
            h=(i*7919+k*3571)%997
            if h<260: c.d.rectangle(q([(p,y0+50+h*.7),(p+2,y0+52+h*.7)]),fill=(52,130,86))
    c.line([(sag+2,y0+8),(sag+2,y1-8)],(120,200,140),2)
    c.text(x0+22,y0+30,'SONAR',26,(120,200,140),'l','bold')
    c.text(x0+22,y0+74,f'{v(olcum(xg)[0],1)} m',46,EC,'l','bold')
    if t>=P2[0]+AGIR*.17:
        p=sag-(xg-XS)*olcek
        if x0+60<p<sag+10: c.text(min(p,sag-60),Y(127.5)-34,'BATIK',34,(255,230,120),'m','bold')
    c.text(958,1408,'50 kHz',24,INK)
    for yk,ad,an in ((1480,'kazanç',-.6),(1588,'menzil',.9)):
        c.circ(958,yk,34,(90,90,96),INK,2); c.line([(958,yk),(958+27*math.sin(an),yk-27*math.cos(an))],(245,245,245),4); c.text(958,yk+52,ad,22,INK)
    c.circ(958,1682,9,(90,220,120),INK,1.5)
def kare(t):
    c=C()
    c.text(540,150,'Gemi batık arıyor: batığın',56)
    c.text(540,222,'üstünde yankı erken mi döner, geç mi?',50)
    c.text(540,288,'deniz suyunda ses hızı yaklaşık 1500 m/s',27,GRAY)
    c.img.paste(LOGO,(60*S,322*S))
    xg=gemi_x(t)
    c.d.polygon(q([(-12,YS),(1092,YS),(1092,1275),(-12,1275)]),fill=(198,222,232))
    wx=lambda p:xg+(p-SX)/PPM
    ust=[(p,YT+zemin(wx(p))*PPM) for p in range(-12,1096,4)]
    alt=lambda ek,gen:[(p,y+ek+gen*math.sin((wx(p))/31)) for p,y in ust]
    for ek,gen,col in ((0,0,(208,188,152)),(20,4,(186,164,128)),(40,6,(160,139,108))):
        c.d.polygon(q(alt(ek,gen)+[(1096,1290),(-12,1290)]),fill=col)
    c.line(ust,(104,84,58),3)
    for i in range(-70,260):
        x=i*2.3+((i*37)%11)*.17; p=SX+(x-xg)*PPM
        if -8<p<1088:
            y=YT+zemin(x)*PPM+5+(i*29)%48
            if y<1270: c.circ(p,y,1.2+(i*13)%4*.7,(132,112,84) if i%3 else (226,210,178),None)
    for k,h,g in KAYA:
        p=SX+(k-xg)*PPM
        if -60<p<1140:
            ust_k=[(SX+(k+g*u-xg)*PPM, YT+zemin(k+g*u)*PPM-1) for u in (-1,-.8,-.5,-.15,.2,.55,.8,1)]
            tab=[(SX+(k+g*u-xg)*PPM, YT+zemin(k+g*u)*PPM+h*PPM*math.sqrt(max(0,1-u*u))*.9+5) for u in (1,.5,0,-.5,-1)]
            c.poly(ust_k+tab,(126,116,104),(74,66,58),2)
            c.line([ust_k[2],((ust_k[3][0]+ust_k[4][0])/2,(ust_k[3][1]+tab[2][1])/2),tab[1]],(74,66,58),1.5)
    c.d.rectangle(q([(-12,1275),(1092,1292)]),fill=BG)
    batik(c,xg)
    c.line([(p,YS+2.2*math.sin((p+xg*PPM)/23)) for p in range(0,1081,6)],(60,110,150),3)
    gemi(c)
    for sg in (-1,1):
        for k in range(0,30,2):
            X=lambda f:(SX+sg*f*D*PPM*math.tan(A0),YT+f*D*PPM)
            c.line([X(k/30),X((k+1)/30)],(120,150,170),1.5)
    agir=next((p for p in (P1,P2) if p[0]<=t<p[1]),None)
    if agir:
        ts=(t-agir[0])/AGIR
        isin=[]
        for k in range(121):
            a=-A0+2*A0*k/120; ta=math.tan(a); z=115.0
            while z<165 and derinlik(xg+z*ta)>z: z+=.25
            isin.append((a,z))
        for dR,w in ((0,7),(34,4),(68,2.5)):
            R=V*ts*PPM-dR
            if R<=4: continue
            gid,don=[[]],[[]]; son=None
            for a,h in isin:
                L=h*PPM/math.cos(a); x=SX+R*math.sin(a)
                if son is not None and abs(h-son)>2: gid.append([]); don.append([])
                son=h
                if R<=L: gid[-1].append((x,YT+R*math.cos(a)))
                else:
                    y=YT+2*h*PPM-R*math.cos(a)
                    if y>=YT: don[-1].append((x,y))
            f=min(.5,R/(2*D*PPM)*.6)
            for grup,col in ((gid,(30,80,170)),(don,RED)):
                col=tuple(int(a_*(1-f)+b_*f) for a_,b_ in zip(col,(198,222,232)))
                for p in grup:
                    if len(p)>1: c.line(p,col,w)
        c.text(870,YS+60,f'ağır çekim ({AGIR} kat)',26,GRAY)
    else: c.text(870,YS+60,'12 kat hızlı seyir',26,GRAY)
    # olcum: agir cekimde yanki gelince, seyirde surekli
    d,dx,dz=ilk_yanki(xg); ts=None
    if agir: ts=(t-agir[0])/AGIR
    geldi= agir is None or ts>=2*d/V
    if geldi and t>=P1[1]:
        bx,by=SX+dx*PPM,YT+dz*PPM
        c.arrow((SX,YT+10),(bx,by-3),INK,3); c.arrow((bx,by-3),(SX,YT+10),INK,3)
        my_=YT+270
        c.d.rounded_rectangle(q([(SX+28,my_-26),(SX+170,my_+26)]),8*S,fill=BG)
        c.text(SX+99,my_,f'{v(d)} m',38,INK,'m','bold')
    # alt panel: sure ve kayit
    if agir: c.runs(1325,[('ilk yankı geldi:  t = ' if geldi else 'geçen süre  t = ',INK),(f'{v(min(ts,2*d/V),3)} s',RED if geldi else BLUE)],46)
    elif t>=P1[1]: c.runs(1325,[('yankı süresi  ',INK),(f'{v(2*d/V,3)} s',BLUE),('  →  derinlik  ',INK),(f'{v(d)} m',RED)],40)
    else: c.text(540,1325,'sonar açık, batık aranıyor',40)
    cihaz(c,t,xg)
    if t>=P2[0]+AGIR*.17:
        c.text(540,1768,'Erken döner! Sesin yolu kısa:',42,O,'m','bold')
        c.text(540,1832,'1500 × 0,17 ÷ 2 = yaklaşık 128 m (dip 150 m)',42,O,'m','bold')
    return c.img.resize((W,H),Image.LANCZOS)
def ses(yol):
    sr=48000; a=[0.0]*int(sr*T)
    for t0,g in ((P1[0],.45),(P1[1],.22),(P2[0],.45),(P2[0]+AGIR*.17,.3)):
        for i in range(int(sr*.55)):
            a[int(t0*sr)+i]+=g*math.sin(2*math.pi*1180*i/sr)*math.exp(-i/sr*9)*min(i/200,1)
    w=wave.open(yol,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(b''.join(struct.pack('<h',int(32000*x)) for x in a)); w.close()
if __name__=='__main__':
    if len(sys.argv)>1: kare(float(sys.argv[1])).save(sys.argv[2]); sys.exit()
    ses('/home/claude/ornek/ping.wav')
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','muzik/technologist.mp3','-i','/home/claude/ornek/ping.wav',
     '-filter_complex',f'[1:a]volume=0.35,atrim=0:{T}[m];[m][2:a]amix=inputs=2:duration=shortest:normalize=0,afade=t=out:st={T-1.2}:d=1.2[s]','-map','0:v','-map','[s]',
     '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-profile:v','main','-level','4.0','-g','30','-c:a','aac','-ar','48000','-b:a','160k','-t',str(T),'-movflags','+faststart','videolar/sonar_kanca.mp4'],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): ff.stdin.write(kare(i/FPS).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
