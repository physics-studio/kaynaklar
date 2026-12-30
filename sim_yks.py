"""8 YKS konusu videosu; sim_bilindik cizim altyapisini kullanir. Kullanim: python sim_yks.py <ad> [t cikti.png]"""
import math, subprocess, sys
from sim_bilindik import C, W, H, FPS, T, INK, GRAY, O, BLUE, LBLUE, WHITE, CREAM, STEEL, cl
from PIL import Image
G=10
# 1 Yatay atis - birakma
def ayni_anda(c,t):
    H_=45; tf=3.0; q=cl((t-2.0)/5.0)*tf; y=5*q*q; top,sc=620,14
    c.rect((60,top+40,200,top+52),INK); c.line([(40,top+40+H_*sc),(1040,top+40+H_*sc)],INK,8)
    for k in range(1,int(q/.5)+1):
        u=k*.5; yy=top+5*u*u*sc
        c.circ(150,yy,14,(*INK,60)); c.circ(150+u*240,yy,14,(*O,70))
        c.line([(150,yy),(150+u*240,yy)],(*GRAY,120),3)
    c.circ(150,top+y*sc,34,INK); c.circ(150+q*240 if q else 230,top+y*sc,34,O)
    c.text(150,top-55,'bırakılan',34,INK,True); c.text(330,top-55,'fırlatılan',34,O,True,'l')
    c.text(540,1400,'Hangisi önce yere düşer?' if t<7 else 'İkisi aynı anda!',56,INK if t<7 else O,True)
    if t>8.3: c.text(540,1490,'Yatay hız, düşme süresini değiştirmez.',44,INK,True); c.text(540,1570,'h = ½ g t²',58,INK,True)
# 2 Seri - paralel
def lamba(c,x,y,p):
    c.circ(x,y,52+40*p,(255,196,60,int(120*p))); c.circ(x,y,52,(255,int(250-60*p),int(235-175*p)),INK,6)
    c.line([(x-36,y-36),(x+36,y+36)],INK,4); c.line([(x-36,y+36),(x+36,y-36)],INK,4)
def pil(c,x,y):
    c.rect((x-45,y-18,x+45,y+18),CREAM); c.line([(x-14,y-42),(x-14,y+42)],INK,7); c.line([(x+14,y-22),(x+14,y+22)],INK,12)
def seri(c,t):
    on=cl((t-2.5)/.6)
    c.text(540,500,'SERİ',44,INK,True)
    c.line([(200,600),(880,600),(880,790),(200,790),(200,600)],INK,7); pil(c,540,790)
    for x in (400,680): lamba(c,x,600,.25*on)
    c.text(540,900,'PARALEL',44,O,True)
    c.line([(200,1020),(880,1020),(880,1290),(200,1290),(200,1020)],INK,7); c.line([(200,1150),(880,1150)],INK,7); pil(c,540,1290)
    for y in (1020,1150): lamba(c,540,y,1.0*on)
    c.text(540,1400,'Aynı pil, aynı lambalar. Hangisi parlak?' if t<6 else 'Paraleldekiler çok daha parlak!',48,INK if t<6 else O,True)
    if t>7.5: c.text(540,1485,'Seride gerilim ikiye bölünür: V/2',44,INK,True); c.text(540,1550,'Her lambanın gücü dörtte bire iner.',44,INK,True); c.text(540,1615,'P = V² / R',52,O,True)
# 3 Delikli sise: menzil = 2*sqrt(h*(H-h))
def delik(c,t):
    Hp=640; zemin=1200; x0=330
    c.rect((120,zemin-Hp-30,x0,zemin),None,INK,7,6); c.rect((126,zemin-Hp,x0-6,zemin-4),LBLUE)
    c.line([(60,zemin),(1040,zemin)],INK,8)
    for i,(f,ad,col) in enumerate(((.75,'A',BLUE),(.5,'B',O),(.25,'C',INK))):
        y=zemin-Hp*f; h=Hp*(1-f); c.circ(x0,y,12,INK); c.text(x0-35,y,ad,44,col,True)
        q=cl((t-3.0)/1.5)
        if q>0:
            tf=math.sqrt(2*(Hp*f)/1000); v=math.sqrt(2*1000*h)
            P=[(x0+v*tf*k/40*q, y+.5*1000*(tf*k/40*q)**2) for k in range(41)]
            c.line(P,col,9)
            for k in range(5):
                u=((t*1.3+k/5)%1)*tf*q; c.circ(x0+v*u,y+500*u*u,9,col)
            if q>=1 and ad!='C': c.text(x0+v*tf+(-60 if ad=='A' else 30),zemin+45,'A ve C' if ad=='A' else ad,40,col,True)
    c.text(540,1340,'Hangi delikten çıkan su en uzağa gider?' if t<5 else 'Ortadaki: B!',50,INK if t<5 else O,True)
    if t>6.5: c.text(540,1430,'Alttaki hızlı çıkar ama havada az kalır.',42,INK,True); c.text(540,1490,'Üstteki uzun süre kalır ama yavaştır.',42,INK,True)
    if t>8.5: c.text(540,1580,'v = √(2gh)',58,INK,True)
# 4 Tahterevalli
def tahterevalli(c,t):
    cx,cy=540,1050
    d=1.0 if t<4 else 1.0+cl((t-4)/2.0)          # hafif cocuk disari kayar
    net=30*d-60*1.0                              # tork farki (kg.m)
    a=math.radians(12)*max(-1,min(1,net/30))
    if t<1.5: a=-math.radians(12)*cl(t/1.5)
    ca,sa=math.cos(a),math.sin(a)
    def p(u,v=0): return (cx+u*ca+v*sa, cy+u*sa-v*ca)
    c.poly([(cx,cy),(cx-70,cy+130),(cx+70,cy+130)],INK); c.line([(100,cy+134),(980,cy+134)],INK,6)
    c.line([p(-440),p(440)],O,22)
    for u,m,s,col in ((-200,'60 kg',130,INK),(200*d,'30 kg',95,BLUE)):
        q=p(u,12+s/2); c.rect((q[0]-s/2,q[1]-s/2,q[0]+s/2,q[1]+s/2),col,None,0,14); c.text(q[0],q[1],m,34,WHITE,True)
    c.text(cx-100,cy+185,'1 m',40,INK,True); c.text(cx+100*d,cy+185,f'{d:.1f} m'.replace('.',','),40,BLUE,True)
    c.text(540,1340,'30 kg, 60 kg’ı dengeleyebilir mi?' if t<6 else 'Evet! Destekten 2 kat uzağa oturursa.',50,INK if t<6 else O,True)
    if t>7.5: c.text(540,1440,'Önemli olan sadece ağırlık değil:',44,INK,True); c.text(540,1520,'tork = kuvvet × uzaklık',56,INK,True)
    if t>9: c.text(540,1600,'60 × 1 = 30 × 2',56,O,True)
# 5 Buz patencisi: L = I.w sabit, I yariya -> w iki kat
PHI=[0.0]
for i in range(1,int(T*FPS)):
    k=cl((i/FPS-4.0)/1.5); PHI.append(PHI[-1]+2*math.pi*0.6*(1+k)/FPS)
def paten(c,t):
    k=cl((t-4.0)/1.5); phi=PHI[min(int(t*FPS),len(PHI)-1)]; cx,cy=540,900
    c.d.ellipse([(cx-300)*2,(cy+290)*2,(cx+300)*2,(cy+370)*2],outline=BLUE,width=10)
    R=270-175*k; ex=R*math.cos(phi); ey=.2*R*math.sin(phi)
    def el(s): 
        c.line([(cx,cy-90),(cx+s*ex*.55,cy-70+s*ey*.5),(cx+s*ex,cy-90+s*ey)],INK,22); c.circ(cx+s*ex,cy-90+s*ey,22,O)
    arka = 1 if ey<0 else -1
    el(arka)
    c.circ(cx,cy-190,58,INK); c.line([(cx,cy-130),(cx,cy+90)],INK,56)
    c.line([(cx,cy+80),(cx-30,cy+320)],INK,30); c.line([(cx,cy+80),(cx+35,cy+320)],INK,30)
    el(-arka)
    c.text(540,1330,'dönme hızı',34,GRAY); c.text(540,1400,f'{0.6*(1+k):.1f} tur/s'.replace('.',','),76,O,True)
    c.text(540,500,'Kollar açık' if k<.5 else 'Kollar kapalı',44,INK,True)
    if t>6.5: c.text(540,1500,'Kütle dönme eksenine yaklaştı.',46,INK,True)
    if t>8: c.text(540,1575,'Açısal momentum korunur: L = I·ω',48,INK,True)
# 6 Sarkac kutlesi
def sarkac(c,t):
    def tek(x,L,r,col,m):
        w=math.sqrt(9.8/(L/300)); a=math.radians(18)*math.cos(w*max(0,t-1.0))
        bx,by=x+L*math.sin(a),560+L*math.cos(a)
        c.line([(x,560),(bx,by)],INK,5); c.circ(bx,by,r,col); c.text(bx,by,m,32,WHITE,True)
    c.line([(80,556),(1000,556)],INK,10)
    if t<6:
        tek(290,480,46,INK,'1 kg'); tek(790,480,80,O,'5 kg')
        c.text(540,1340,'Ağır olan daha mı hızlı salınır?' if t<3.8 else 'Hayır! İkisi birlikte salınıyor.',50,INK if t<3.8 else O,True)
    else:
        tek(290,300,60,INK,'1 kg'); tek(790,620,60,O,'1 kg')
        c.text(540,1340,'Süreyi ne değiştirir? İpin boyu!',50,O,True)
    if t>8: c.text(540,1450,'T = 2π √(L / g)',66,INK,True); c.text(540,1540,'Formülde kütle yok.',44,INK,True); c.text(540,1600,'(küçük açılar için)',32,GRAY)
# 7 Metal - tahta
def metal(c,t):
    for x0,ad,col,hiz,n in ((80,'metal',STEEL,1.0,9),(570,'tahta',(196,150,100),.18,2)):
        c.rect((x0,900,x0+430,1150),col,INK,6,16); c.text(x0+215,1195,ad,46,INK,True)
        c.rect((x0+140,560,x0+290,840),(232,184,150),INK,5,60); c.rect((x0+150,760,x0+280,900),(232,184,150),INK,5,55)
        if t>3:
            for k in range(n):
                q=((t-3)*hiz*1.2+k/n)%1; x=x0+215+(k-(n-1)/2)*38
                c.arrow(x,850+q*200,x,900+q*200,O,8)
    c.text(540,500,'İkisi de oda sıcaklığında: 20 °C',44,INK,True)
    c.text(540,1330,'Metal neden daha soğuk hissedilir?' if t<5 else 'Metal elinden ısıyı hızlı çeker.',50,INK if t<5 else O,True)
    if t>7: c.text(540,1430,'Dokunma, sıcaklığı değil',48,INK,True); c.text(540,1500,'ısının akış hızını hisseder.',48,INK,True)
    if t>9: c.text(540,1590,'Metalin ısı iletkenliği çok daha büyük.',40,GRAY)
# 8 Asansorde tarti: N = m(g+a)
def tarti(c,t):
    if t<2.5: a,kg,ad,y=0,60,'duruyor',900
    elif t<5.5: a,kg,ad,y=2,72,'yukarı hızlanıyor ↑',900-60*(t-2.5)**2/3
    elif t<8.5: a,kg,ad,y=-2,48,'aşağı hızlanıyor ↓',760+60*(t-5.5)**2/3
    else: a,kg,ad,y=0,60,'',900
    c.rect((300,y-330,780,y+260),WHITE,INK,7,12); c.person(540,y+170); c.rect((440,y+170,640,y+215),O,INK,4,8)
    c.text(540,y-270,ad,40,INK,True)
    c.text(910,850,'tartı',36,GRAY); c.text(910,925,str(kg),90,O,True); c.text(910,995,'kg',36,GRAY)
    if a: c.arrow(180,y+(90 if a>0 else -90),180,y-(90 if a>0 else -90),O,18); c.text(180,y+140,'ivme',36,O,True)
    c.text(540,1340,'Asansörde kilon değişir mi?' if t<2.5 else 'Kütlen aynı, tartının okuduğu değişir.',48,INK,True)
    if t>8.5: c.text(540,1440,'N = m (g + a)',66,INK,True); c.text(540,1530,'yukarı ivmede fazla, aşağı ivmede az',42,O,True); c.text(540,1595,'(a = 2 m/s², g = 10 m/s²)',32,GRAY)

V={'ayni_anda_duser':(ayni_anda,'Biri bırakıldı, biri fırlatıldı.','Hangisi önce düşer?'),'seri_paralel':(seri,'Lambalar seri mi','paralel mi parlak?'),
'delikli_sise':(delik,'Delikli şişe:','hangi su uzağa gider?'),'tahterevalli_tork':(tahterevalli,'Tahterevallide','hafif olan yenebilir mi?'),
'patenci_donme':(paten,'Patenci kollarını çekince','neden hızlanır?'),'sarkac_kutle':(sarkac,'Ağır sarkaç','daha mı hızlı salınır?'),
'metal_soguk':(metal,'Aynı sıcaklıkta metal','neden daha soğuk?'),'asansorde_tarti':(tarti,'Asansörde tartıya','çıkarsan ne olur?')}
def kare(ad,t):
    f,b,a=V[ad]; c=C(); f(c,t)
    c.text(540,185,'P H Y S I C S   S T U D I O  ·  Y K S',28,GRAY); c.text(540,285,b,62,INK,True); c.text(540,370,a,64,O,True)
    return c.img.resize((W,H),Image.LANCZOS)
if __name__=='__main__':
    ad=sys.argv[1]
    if len(sys.argv)>2: kare(ad,float(sys.argv[2])).save(sys.argv[3]); sys.exit()
    muz=['muzik/Cinemato.mp3','muzik/Newness.mp3','muzik/technologist.mp3'][list(V).index(ad)%3]
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',muz,
     '-filter:a',f'volume=0.8,afade=t=out:st={T-1.2}:d=1.2','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-profile:v','main','-level','4.0','-g','30','-c:a','aac','-ar','48000','-b:a','160k','-t',str(T),'-movflags','+faststart',f'videolar/{ad}_kanca.mp4'],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): ff.stdin.write(kare(ad,i/FPS).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
