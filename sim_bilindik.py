"""8 bilindik fizik videosu (acik tema, soru kancasi). Kullanim: python sim_bilindik.py <ad> [t cikti.png]"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from sim_video import font, F_SANS, F_SANSB
W,H,FPS,T,S=1080,1920,30,12.0,2
CREAM,INK,GRAY,O=(251,246,236),(47,42,38),(128,120,108),(168,67,15)
BLUE,LBLUE,WHITE,STEEL=(52,110,160),(196,222,238),(255,253,248),(140,142,150)
class C:
    def __init__(s):
        s.img=Image.new('RGB',(W*S,H*S),CREAM); s.d=ImageDraw.Draw(s.img,'RGBA')
    def q(s,pts): return [(x*S,y*S) for x,y in pts]
    def line(s,pts,c=INK,w=5): s.d.line(s.q(pts),fill=c,width=int(w*S),joint='curve')
    def poly(s,pts,f=None,o=None,w=4):
        if f: s.d.polygon(s.q(pts),fill=f)
        if o: s.line(list(pts)+[pts[0]],o,w)
    def rect(s,b,f=None,o=None,w=4,r=0): s.d.rounded_rectangle([v*S for v in b],r*S,fill=f,outline=o,width=int(w*S))
    def circ(s,x,y,r,f=None,o=None,w=4): s.d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=f,outline=o,width=int(w*S))
    def text(s,x,y,t,sz=40,c=INK,b=False,a='m',mx=1000):
        f=font(F_SANSB if b else F_SANS,int(sz*S))
        while s.d.textlength(t,font=f)>mx*S: sz-=2; f=font(F_SANSB if b else F_SANS,int(sz*S))
        s.d.text((x*S,y*S),t,font=f,fill=c,anchor=a+'m')
    def arrow(s,x0,y0,x1,y1,c=O,w=10):
        a=math.atan2(y1-y0,x1-x0); L=math.hypot(x1-x0,y1-y0); h=min(34,L*.6)
        if L<4: return
        s.line([(x0,y0),(x1-h*.8*math.cos(a),y1-h*.8*math.sin(a))],c,w)
        s.poly([(x1,y1),(x1-h*math.cos(a-.45),y1-h*math.sin(a-.45)),(x1-h*math.cos(a+.45),y1-h*math.sin(a+.45))],c)
    def person(s,x,y,c=INK,step=0.0):
        s.circ(x,y-150,26,c); s.line([(x,y-124),(x,y-60)],c,14)
        k=math.sin(step)*30
        s.line([(x,y-60),(x-20-k,y)],c,13); s.line([(x,y-60),(x+20+k,y)],c,13)
        s.line([(x,y-112),(x-36+k*.6,y-70)],c,10); s.line([(x,y-112),(x+36-k*.6,y-70)],c,10)
def cl(v): return max(0.,min(1.,v))

# ---- 1 Ay: Newton'un topu
RE,GM=240.0,240.0*260**2   # cizim birimi
def yol(v0):
    x,y,vx,vy=0.,-(RE+40),v0,0.; P=[(x,y)]; dt=.004
    for _ in range(9000):
        r=math.hypot(x,y); a=-GM/r**3; vx+=a*x*dt; vy+=a*y*dt; x+=vx*dt; y+=vy*dt; P.append((x,y))
        if math.hypot(x,y)<RE: break
        if len(P)>200 and x<=0<P[-2][0] and y<0: break
    return P[::3]
VC=math.sqrt(GM/(RE+40)); YOL=[yol(VC*k) for k in (.55,.82,1.0)]
def ay(c,t):
    cx,cy=540,980
    c.circ(cx,cy,RE,LBLUE,BLUE,6); c.text(cx,cy,'Dünya',46,BLUE,True)
    c.poly([(cx-38,cy-RE+4),(cx,cy-RE-40),(cx+38,cy-RE+4)],INK)
    for i,(P,t0) in enumerate(zip(YOL,(0.3,2.3,4.6))):
        q=cl((t-t0)/(3.2 if i==2 else 1.8)); n=int(q*(len(P)-1))
        if n>1:
            pts=[(cx+x,cy+y) for x,y in P[:n+1]]; c.line(pts,O if i==2 else GRAY,6); c.circ(*pts[-1],16,O)
    c.text(540,1330,['Yavaş atarsan düşer.','Daha hızlı atarsan daha uzağa düşer.','Yeterince hızlıysa: düşer ama yere varamaz!'][0 if t<2.3 else 1 if t<4.6 else 2],44,INK,True)
    if t>8: c.text(540,1470,'Ay da sürekli düşüyor,',52,INK,True); c.text(540,1545,'ama yana doğru saniyede 1 km gidiyor.',48,O,True)
# ---- 2 Yagmur
def yagmur(c,t):
    water=lambda v,d: d*(0.7+0.1*6/v)
    for k,(ad,v,y,col) in enumerate((('Yürüyen',1.5,850,INK),('Koşan',5.0,1190,O))):
        tau=max(0,t-1.0)*2.0; d=min(20,v*tau); x=130+d*40
        c.line([(60,y),(1020,y)],INK,5); c.line([(930,y),(930,y-200)],GRAY,8); c.text(930,y-225,'kapı',32,GRAY)
        c.person(x,y,col,(d*3.2) if d<20 else 0)
        c.text(70,y-230,ad,44,col,True,'l')
        w=water(v,d)
        c.rect((70,y+25,800,y+65),WHITE,INK,3,8)
        if w>0: c.rect((70,y+25,70+730*w/water(1.5,20),y+65),BLUE,None,0,8)
        c.text(825,y+45,'ıslanma',34,GRAY,a='l')
    for i in range(70):
        x=(i*137)%960+60; y=520+((i*211+t*900)%780)
        if not (850<y<880 or 1190<y<1220): c.line([(x,y),(x,y+26)],(*BLUE,110),3)
    if t>8: c.text(540,1420,'Koşan daha az ıslanır!',60,O,True); c.text(540,1505,'Üstüne düşen yağmur süreye bağlıdır.',40,INK); c.text(540,1565,'(dik yağan yağmurda)',34,GRAY)
# ---- 3 Asansor: 15 m serbest dusus, g=10
def asansor(c,t):
    g=10; tf=math.sqrt(2*15/g); q=cl((t-1.5)/5.0)*tf; y=.5*g*q*q
    top=520; sc=40
    c.line([(330,480),(330,1340)],GRAY,6); c.line([(750,480),(750,1340)],GRAY,6); c.line([(300,1340),(780,1340)],INK,10)
    by=top+y*sc; c.line([(540,480),(540,min(by,900))],GRAY,3) if q==0 else None
    c.rect((360,by,720,by+220),WHITE,INK,7,10)
    jump=q>tf*.86
    c.person(540,by+212-(14 if jump else 0),O if jump else INK)
    v=g*q-(3 if jump else 0)
    c.text(915,1090,'15 m’den',28,GRAY); c.text(915,1125,'(5 kat)',28,GRAY)
    c.text(915,900,'hız',36,GRAY); c.text(915,965,f'{v*3.6:.0f}',80,O,True); c.text(915,1030,'km/sa',32,GRAY)
    if t<6.5: c.text(540,1420,'Tam yere çarparken zıplarsan?',48,INK,True)
    else:
        c.text(540,1420,'Zıplamak hızı yaklaşık 10 km/sa azaltır.',46,INK,True)
        c.text(540,1495,'62 yerine 52 km/sa ile çarparsın!',56,O,True)
    if t>9: c.text(540,1580,'Neyse ki gerçek asansörlerde güvenlik freni var.',36,GRAY)
# ---- 4 Parasutcu: dv/dt = g - k v^2
def parasut_v(tau,ac):
    v=0.; dt=.02; u=0.
    while u<tau:
        vt=55 if u<ac else 5
        k=9.8/vt**2
        v+=(9.8-k*v*v)*dt if u<ac else max(-25,9.8-k*v*v)*dt
        u+=dt
    return v
AC=16.0
V=[parasut_v(max(0,i/FPS-.8)*2.6,AC) for i in range(int(T*FPS))]
def parasut(c,t):
    i=min(int(t*FPS),len(V)-1); v=V[i]; tau=max(0,t-.8)*2.6; open_=tau>=AC
    for k in range(16):
        y=480+((k*173-sum(V[:i])/FPS*14)%860); x=80+(k*241)%920
        c.line([(x,y),(x,y+20+v)],(*GRAY,90),3)
    cx,cy=430,940
    if open_:
        c.d.pieslice([(cx-190)*S,(cy-430)*S,(cx+190)*S,(cy-130)*S],180,360,fill=O)
        for dx in (-185,-60,60,185): c.line([(cx+dx,cy-282),(cx,cy-150)],INK,3)
    c.person(cx,cy)
    R=1 if v<.1 else (v/(5 if open_ else 55))**2
    R=0 if v<.1 else R
    c.arrow(cx+220,cy-70,cx+220,cy+150,INK); c.text(cx+250,cy+110,'ağırlık',36,INK,a='l')
    Ld=min(330,220*R)
    c.arrow(cx+220,cy-90,cx+220,cy-90-Ld,O); c.text(cx+250,cy-130,'hava direnci',36,O,a='l')
    c.text(920,500,'hız',36,GRAY); c.text(920,570,f'{v*3.6:.0f}',86,O,True); c.text(920,640,'km/sa',32,GRAY)
    msg=('Hız arttıkça hava direnci büyür.' if tau<9 else 'Direnç = ağırlık: hız artık sabit!' if not open_ else 'Paraşüt açılınca direnç fırlar, hız düşer.' if v>25/3.6+1 else 'Yeni denge: yaklaşık 18 km/sa.')
    c.text(540,1440,msg,46,INK,True)
    if t>9.5: c.text(540,1530,'Sabit hız = kuvvetler dengede',48,O,True)
# ---- 5 Gemi
def gemi(c,t):
    wl=900
    c.rect((40,wl,1040,1330),LBLUE,None,0,0); c.line([(40,wl),(1040,wl)],BLUE,6)
    q=cl((t-1.2)/2.5); y=620+min(1,q*q*1.4)*0+ (1330-60-620)*q*q
    c.rect((150,y-60,270,y+60),STEEL,INK,5); c.text(210,y-100,'demir küp',36,INK,True)
    r=cl((t-4.2)/1.8); sink=190
    y2=640+(wl+110-640)*(1-(1-r)**3)+ (math.sin(t*3)*5 if r>=1 else 0)
    if t>3.8:
        hull=[(500,y2-150),(950,y2-150),(880,y2),(570,y2)]
        if r>=1: c.poly([(520,wl),(930,wl),(880,y2),(570,y2)],(*O,70))
        c.line([(500,y2-150),(570,y2),(880,y2),(950,y2-150)],STEEL,26)
        c.line([(500,y2-150),(570,y2),(880,y2),(950,y2-150)],INK,4)
        c.text(725,y2-190,'aynı demir, içi boş',36,INK,True)
        if r>=1:
            c.arrow(725,y2-100,725,y2+10-0,INK); c.arrow(725,y2+160,725,y2+40,O)
            c.text(725,y2+200,'kaldırma kuvveti',36,O,True); c.text(620,wl+50,'itilen su',34,INK); c.text(800,y2-60,'ağırlık',34,INK)
    c.text(540,1430,'Küp batıyor.' if t<4.2 else 'Gemi şekli çok daha fazla suyu iter.',48,INK,True)
    if t>7.5: c.text(540,1515,'İtilen suyun ağırlığı = geminin ağırlığı',48,O,True); c.text(540,1590,'Bu yüzden yüzer.',44,INK,True)
# ---- 6 Kasik / pipet: gorunur derinlik = gercek / 1.33
def kasik(c,t):
    wl=820; bot=1260
    c.rect((250,wl,830,bot),(*LBLUE,255))
    c.line([(230,560),(250,bot),(830,bot),(850,560)],INK,9); c.line([(250,wl),(830,wl)],BLUE,6)
    p0=(760,500); p1=(430,1200)
    xs=p0[0]+(p1[0]-p0[0])*(wl-p0[1])/(p1[1]-p0[1])
    app=(p1[0],wl+(p1[1]-wl)/1.33)
    show=cl((t-3.5)/1.0)
    real=t>6.5
    c.line([p0,(xs,wl)],O,22)
    if t<6.5: c.line([(xs,wl),app],O,22)
    else:
        c.line([(xs,wl),app],O,22); c.line([(xs,wl),p1],(*INK,90),12)
        ex,ey=170,520
        # isin: ucun (p1) yaydigi isik yuzeyde kirilir ve goze gelir
        n=1.333
        lo,hi=ex,p1[0]
        for _ in range(60):
            m=(lo+hi)/2
            s1=(p1[0]-m)/math.hypot(p1[0]-m,p1[1]-wl); s2=(m-ex)/math.hypot(m-ex,wl-ey)
            if n*s1>s2: lo=m
            else: hi=m
        q=cl((t-6.5)/1.2)
        c.line([p1,(m,wl),(ex,ey)],(*BLUE,int(255*q)),7)
        dx,dy=m-ex,wl-ey
        u=(app[1]-wl)/dy
        for k in range(0,14,2):
            c.line([(m+dx*u*k/13,wl+dy*u*k/13),(m+dx*u*(k+1)/13,wl+dy*u*(k+1)/13)],(*INK,int(255*q)),5)
        if q>=1: c.circ(*app,13,O,INK,3); c.text(app[0]+25,app[1]+10,'görünen uç',32,O,True,'l')
        c.circ(ex,ey,34,WHITE,INK,6); c.circ(ex+10,ey+8,13,INK); c.text(ex,ey-65,'göz',34,GRAY)
        c.circ(*p1,11,INK); c.text(p1[0]-20,p1[1]+30,'gerçek uç',32,INK,a='r')
    if t<3.5: c.text(540,1370,'Kaşık kırılmadı. Peki ne oldu?',48,INK,True)
    elif t<6.5: c.text(540,1370,'Sorun kaşıkta değil, ışıkta.',48,INK,True)
    else: c.text(540,1370,'Işık sudan havaya çıkarken yön değiştirir.',46,INK,True)
    if t>8.8: c.text(540,1460,'Gözün ışığı düz gelmiş sanır:',46,INK,True); c.text(540,1535,'ucu daha yukarıda görürsün.',52,O,True)
# ---- 7 Ucak: kanat havayi asagi saptirir
def kanat(cx,cy,a):
    P=[]
    for u in np.linspace(0,1,30): P.append((u,.09*math.sin(math.pi*u**.6)))
    for u in np.linspace(1,0,30): P.append((u,-.035*math.sin(math.pi*u**.6)))
    L=440; ca,sa=math.cos(a),math.sin(a)
    return [(cx+(u-.45)*L*ca+h*L*sa, cy+(u-.45)*L*sa-h*L*ca) for u,h in P]
def ucak(c,t):
    cx,cy=500,900
    def yy(y0,x):
        dy=y0-cy; w=math.exp(-(dy/230)**2)
        s=1/(1+math.exp(-(x-cx)/90))
        up=math.exp(-((x-(cx-200))/110)**2)*(-28)
        down=max(0,x-cx)*.32*s + 45*s*math.exp(-((x-cx-150)/220)**2)
        bump=math.exp(-((x-cx+20)/150)**2)*(-60 if dy<0 else 30)
        return y0+w*(up+down+bump)
    for y0 in (640,720,790,850,960,1030,1110,1190):
        pts=[(x,yy(y0,x)) for x in range(40,1041,20)]; c.line(pts,(*BLUE,90),4)
        for k in range(4):
            x=40+((t*(330 if y0<cy else 260)+k*260+y0)%1000); c.circ(x,yy(y0,x),8,BLUE)
    c.poly(kanat(cx,cy,math.radians(13)),INK)
    if t>3: 
        c.arrow(860,1040,900,1170,BLUE,14); c.rect((650,1240,1040,1305),CREAM); c.text(845,1272,'hava aşağı itilir',38,BLUE,True)
    if t>6:
        c.arrow(cx,cy-60,cx,cy-330,O,18); c.text(cx,cy-370,'kanat yukarı itilir',42,O,True)
    c.text(540,1390,'Kanadın kesitine yandan bakalım.' if t<3 else 'Kanat, havayı aşağı doğru saptırır.' if t<6 else 'Etki - tepki: hava da kanadı yukarı iter.',46,INK,True)
    if t>8.5: c.text(540,1480,'Üstte basınç azalır, altta daha yüksektir.',42,INK); c.text(540,1555,'Bu fark uçağı taşır.',56,O,True)
# ---- 8 Buz
def buz(c,t):
    wl=760
    c.rect((150,wl,930,1150),LBLUE); c.line([(130,560),(150,1150),(930,1150),(950,560)],INK,9); c.line([(150,wl),(930,wl)],BLUE,6)
    a=220; q=cl((t-.8)/1.5); hedef=wl-a*.08
    y=520+(hedef-520)*q*q + (math.exp(-(t-2.3)*2.2)*math.sin((t-2.3)*9)*60 if t>2.3 else 0)
    c.rect((430,y,430+a,y+a),(235,246,252),BLUE,6,18); c.text(540,y+110,'buz',44,BLUE,True)
    if t>3.2: c.text(895,wl-60,'%8 dışarıda',36,O,True,'r'); c.text(895,wl+200,'%92 suda',36,BLUE,True,'r')
    if t>5:
        for bx,ad,n,col in ((290,'su: 1,00 g/cm³',(6,5),BLUE),(790,'buz: 0,92 g/cm³',(5,4),O)):
            gx,gy=190/ n[0], 130/n[1]
            for i in range(n[0]):
                for j in range(n[1]):
                    jit=(math.sin(i*7+j*3+t*4)*6,math.cos(i*5+j*11+t*3)*6) if col==BLUE else (0,0)
                    off=(gx/2 if j%2 else 0) if col==O else 0
                    c.circ(bx-95+gx*(i+.5)+off+jit[0]-(gx/4 if col==O else 0),1215+gy*(j+.5)+jit[1],11,col)
            c.text(bx,1390,ad,38,col,True)
        c.text(540,1215,'(temsili)',28,GRAY)
    if t>7: c.text(540,1490,'Buzda moleküller daha seyrek dizilir.',46,INK,True)
    if t>8.8: c.text(540,1570,'Aynı hacimde daha hafif: yüzer!',52,O,True)

V_={'ay_dusmez':(ay,'Ay neden','Dünya’ya düşmüyor?'),'yagmurda_kosmak':(yagmur,'Yağmurda koşmak mı,','yürümek mi?'),
'asansor_ziplamak':(asansor,'Asansör düşerse','zıplamak kurtarır mı?'),'parasut_sabit_hiz':(parasut,'Paraşütçü neden','sürekli hızlanmaz?'),
'gemi_yuzer':(gemi,'Demir batar.','Demir gemi nasıl yüzer?'),'kasik_kirik':(kasik,'Sudaki kaşık','neden kırık görünür?'),
'ucak_ucar':(ucak,'Tonlarca ağır uçak','nasıl havada kalır?'),'buz_yuzer':(buz,'Katı olan buz','neden suda yüzer?')}
def kare(ad,t):
    f,b,a=V_[ad]; c=C(); f(c,t)
    c.text(540,200,'P H Y S I C S   S T U D I O',28,GRAY); c.text(540,295,b,66,INK,True); c.text(540,378,a,66,O,True)
    return c.img.resize((W,H),Image.LANCZOS)
if __name__=='__main__':
    ad=sys.argv[1]
    if len(sys.argv)>2: kare(ad,float(sys.argv[2])).save(sys.argv[3]); sys.exit()
    muz=['muzik/Cinemato.mp3','muzik/Newness.mp3','muzik/technologist.mp3'][list(V_).index(ad)%3]
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',muz,
     '-filter:a',f'volume=0.8,afade=t=out:st={T-1.2}:d=1.2','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-profile:v','main','-level','4.0','-g','30','-c:a','aac','-ar','48000','-b:a','160k','-t',str(T),'-movflags','+faststart',f'videolar/{ad}_kanca.mp4'],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): ff.stdin.write(kare(ad,i/FPS).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
