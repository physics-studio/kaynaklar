"""Ornek (teknik cizim tarzi): camasir ipi. Kullanim: python sim_ornek_ipi2.py [t cikti.png]"""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,T,S=1080,1920,30,12.0,2
BG,INK,GRAY=(251,246,236),(35,32,30),(120,116,110)
RED,BLUE,O=(180,40,55),(45,80,180),(169,67,15)
SKIN,HAIR,SHIRT,SHORT,TOWEL,TEDGE=(232,184,146),(46,34,30),(178,78,66),(58,58,66),(170,205,184),(74,120,98)
F='/usr/share/texmf/fonts/opentype/public/lm/lmroman10-%s.otf'
_f={}
def font(sz,st='regular'):
    k=(sz,st)
    if k not in _f: _f[k]=ImageFont.truetype(F%st,sz*S)
    return _f[k]
def q(p): return [(x*S,y*S) for x,y in p]
class C:
    def __init__(s): s.img=Image.new('RGB',(W*S,H*S),BG); s.d=ImageDraw.Draw(s.img,'RGBA')
    def line(s,p,c=INK,w=3): s.d.line(q(p),fill=c,width=int(w*S),joint='curve')
    def poly(s,p,f,o=INK,w=2.5):
        s.d.polygon(q(p),fill=f)
        if o: s.line(list(p)+[p[0]],o,w)
    def circ(s,x,y,r,f=None,o=INK,w=2.5): s.d.ellipse(q([(x-r,y-r),(x+r,y+r)]),fill=f,outline=o,width=int(w*S))
    def limb(s,p,w,f):  # kalin, koyu kenarli uzuv
        for col,ww in ((INK,w+5),(f,w)):
            s.line(p,col,ww)
            for x,y in p: s.circ(x,y,ww/2,col,None,0)
    def text(s,x,y,t,sz=34,c=INK,a='m',st='regular'): s.d.text((x*S,y*S),t,font=font(sz,st),fill=c,anchor=a+'m')
    def runs(s,y,parts,sz):
        f=font(sz); x=(W*S-sum(s.d.textlength(t,font=f) for t,_ in parts))/2
        for t,c in parts: s.d.text((x,y*S),t,font=f,fill=c,anchor='lm'); x+=s.d.textlength(t,font=f)
    def arrow(s,a,b,c,w=4.5):
        an=math.atan2(b[1]-a[1],b[0]-a[0]); h=min(20,math.dist(a,b)*.55)
        s.line([a,(b[0]-h*.8*math.cos(an),b[1]-h*.8*math.sin(an))],c,w)
        s.poly([b]+[(b[0]-h*math.cos(an+d),b[1]-h*math.sin(an+d)) for d in (-.38,.38)],c,None)
_l=Image.open('../logo/PSI_Studio_logo_yatay.png').convert('RGB')
from PIL import ImageChops
_l=_l.crop(ImageChops.difference(_l,Image.new('RGB',_l.size,_l.getpixel((0,0)))).getbbox())
LOGO=_l.resize((round(_l.width*84*S/_l.height),84*S),Image.LANCZOS)
def spline(P,n=10):
    out=[]; m=len(P)
    for i in range(m):
        p0,p1,p2,p3=(P[(i+k-1)%m] for k in range(4))
        for j in range(n):
            t=j/n
            out.append(tuple(.5*(2*p1[a]+(p2[a]-p0[a])*t+(2*p0[a]-5*p1[a]+4*p2[a]-p3[a])*t*t+(3*p1[a]-p0[a]-3*p2[a]+p3[a])*t**3) for a in (0,1)))
    return out
def grup(c,parcalar,f):
    """ayni renkteki parcalar tek govde gibi: once tum kenarlar, sonra tum dolgular"""
    for col,e in ((INK,2.8),(f,0)):
        for P,R in parcalar:
            for (p,r),(p2,r2) in zip(zip(P,R),zip(P[1:],R[1:])):
                a=math.atan2(p2[1]-p[1],p2[0]-p[0]); b=math.acos(max(-1,min(1,(r-r2)/math.dist(p,p2))))
                pt=lambda o,rr,an:(o[0]+(rr+e)*math.cos(an),o[1]+(rr+e)*math.sin(an))
                c.d.polygon(q([pt(p,r,a+b),pt(p2,r2,a+b),pt(p2,r2,a-b),pt(p,r,a-b)]),fill=col)
            for (x,y),r in zip(P,R): c.circ(x,y,r+e,col,None,0)
def yumruk(c,x,y):
    c.poly(spline([(x-13,y-12),(x+4,y-16),(x+17,y-8),(x+18,y+8),(x+5,y+16),(x-12,y+12),(x-17,y)]),SKIN)
    for k in (-6,2,10): c.line([(x-15,y+k-2),(x-2,y+k)],INK,1.8)
def kisi(c,g,hx,hy):
    V=lambda x,y,gx=0,gy=0:(x+gx*g,y+gy*g)
    koyu=(204,156,122)
    sh=V(262,888,-2,42); bel=V(278,950,6,34); hip=V(286,990,10,24)
    hc=V(246,822,-4,44)
    onDiz=V(252,1070,-16,8); onBil=(240,1146)
    arDiz=V(318,1068,-2,10); arBil=(342,1146)
    def ayak(x,f):
        c.poly(spline([(x-42,1159),(x-34,1147),(x-14,1143),(x-8,1134),(x+12,1134),(x+17,1152),(x+15,1167),(x-12,1169),(x-40,1168)],6),f)
        c.line([(x-39,1161),(x+14,1161)],(240,236,228),4)
    def kol(om,dirsek,el,ten,ust):
        grup(c,[([om,dirsek,el],[15,11,8])],ten)
        grup(c,[([om,((om[0]*.45+dirsek[0]*.55),(om[1]*.45+dirsek[1]*.55))],[19,15])],ust)
    # arka kol (ust el) ve bacaklar
    kol((sh[0]-4,sh[1]-2),V(204,900,-6,40),(hx+8,hy+2),koyu,(148,60,50))
    grup(c,[([hip,arDiz,arBil],[24,15,9])],koyu); ayak(arBil[0],(58,78,104))
    grup(c,[([hip,onDiz,onBil],[24,16,9])],SKIN); ayak(onBil[0],(74,98,130))
    ara=lambda d,t:(hip[0]+(d[0]-hip[0])*t,hip[1]+(d[1]-hip[1])*t)
    # boyun ve govde
    grup(c,[([(hc[0]+8,hc[1]+22),(sh[0],sh[1]-6)],[12,13])],SKIN)
    grup(c,[([sh,((sh[0]+bel[0])/2+4,(sh[1]+bel[1])/2),(bel[0],bel[1]+4)],[27,27,22])],SHIRT)
    # bas
    P=lambda L_:[(hc[0]+x,hc[1]+y) for x,y in L_]
    c.poly(spline(P([(26,-22),(50,-16),(64,8),(62,36),(48,56),(50,30),(42,10),(28,2)])),HAIR)
    c.poly(spline(P([(-6,-36),(20,-30),(30,-6),(24,18),(10,30),(-10,35),(-24,31),(-28,22),(-31,16),(-30,11),(-41,6),(-31,-6),(-31,-20),(-22,-32)])),SKIN)
    c.poly(spline(P([(-31,-18),(-26,-37),(-2,-47),(24,-42),(39,-24),(39,0),(30,20),(19,18),(16,0),(6,-14),(-6,-23),(-20,-20)])),HAIR)
    c.circ(hc[0]+38,hc[1]-12,6,(226,184,80))
    c.circ(hc[0]+9,hc[1]+4,7,SKIN,INK,2)
    c.circ(hc[0]-20,hc[1]-2,3.4,INK,None)
    c.line(P([(-28,-10),(-20,-12),(-13,-9)]),HAIR,3.5)
    c.line(P([(-29,21),(-22,22),(-17,20)]),(140,66,60),3)
    c.circ(hc[0]-6,hc[1]+13,6,(214,128,112,90),None,0)
    # on kol
    kol((sh[0]+4,sh[1]+4),V(218,934,-2,44),(hx+8,hy+50),SKIN,SHIRT)
    grup(c,[([((bel[0]+hip[0]*2)/3,(bel[1]+hip[1]*2)/3),hip],[22,27]),([hip,ara(arDiz,.72)],[28,19]),([hip,ara(onDiz,.72)],[28,19])],SHORT)
def ease(v): v=max(0,min(1,v)); return v*v*(3-2*v)
def aci(t): return 30-25*ease((t-.4)/4.6)+25*ease((t-8)/3.2)
def kare(t):
    c=C(); deg=aci(t); th=math.radians(deg); F_=10/math.sin(th); g=(30-deg)/25
    c.text(540,150,'Çamaşır ipini gerdikçe ipteki kuvvet',56)
    c.text(540,222,'azalır mı, 6 kat mı artar?',56)
    c.text(540,292,'ıslak havlu 2 kg,  g = 10 N/kg,  ipin ağırlığı önemsiz',28,GRAY)
    # marka (resmi logo)
    c.img.paste(LOGO,(60*S,322*S))
    # duvarlar ve zemin
    for x0,x1 in ((55,90),(1025,1060)):
        c.poly([(x0,450),(x1,450),(x1,1170),(x0,1170)],(226,222,214),None)
        for y in range(455,1150,18): c.line([(x0,y+16),(x1,y-2)],(*GRAY,150),1.5)
    c.line([(90,450),(90,1170)]); c.line([(1025,450),(1025,1170)]); c.line([(40,1170),(1060,1170)],INK,4)
    L,R,y0=(150,610),(990,610),610
    sag=325*math.tan(th); p1,p2=(475,y0+sag),(665,y0+sag)
    for a,b in (((90,y0),L),((1025,y0),R)): c.line([a,b],INK,7)
    # kisi (ipi asagi ceker)
    d=70*g; hx,hy=152,800+d
    kisi(c,g,hx,hy)
    # ip
    c.line([L,p1,p2,R],INK,7); c.line([L,p1,p2,R],(214,200,170),3)
    c.line([L,(150,hy+48+40+d*.3)],INK,7); c.line([L,(150,hy+48+40+d*.3)],(214,200,170),3)
    for dy in (48,0): yumruk(c,hx,hy+dy)
    for x,y in (L,R): c.circ(x,y,17,(190,190,196)); c.circ(x,y,5,INK)
    # havlu, mandallar, kova
    y=p1[1]
    c.poly([(466,y),(674,y),(680,y+190),(624,y+200),(570,y+188),(515,y+201),(460,y+190)],TOWEL,TEDGE,3.5)
    for x in (515,570,624): c.line([(x,y+18),(x-4,y+180)],(*TEDGE,110),2.5)
    c.line([(463,y+160),(677,y+160)],TEDGE,3)
    for x,_ in (p1,p2): c.d.rounded_rectangle(q([(x-9,y-26),(x+9,y+22)]),5*S,fill=(226,184,80),outline=INK,width=2*S)
    c.poly([(520,1085),(620,1085),(606,1168),(534,1168)],(150,178,200))
    c.d.arc(q([(520,1045),(620,1125)]),180,360,fill=INK,width=3*S); c.line([(520,1085),(620,1085)],INK,4)
    # kuvvetler (olcekli: 2.2 px = 1 N)
    k=2.2
    for (px,py),sx in ((p1,-1),(p2,1)):
        u=(sx*math.cos(th),-math.sin(th)); a=(px+u[0]*12,py+u[1]*12-22); b=(a[0]+u[0]*F_*k,a[1]+u[1]*F_*k)
        c.arrow(a,b,BLUE,5)
        c.text((a[0]+b[0])/2,min(a[1],b[1])-30,f'T = {F_:.0f} N',34,BLUE)
    c.arrow((570,y+40),(570,y+40+20*k),RED,5); c.text(582,y+68,'G = 20 N',32,RED,'l')
    # aci
    c.line([(830,y0),(985,y0)],(*GRAY,200),1.5)
    c.d.arc(q([(R[0]-105,y0-105),(R[0]+105,y0+105)]),180-deg,180,fill=INK,width=2*S); c.d.text((862*S,(y0+8+52*math.tan(th))*S),'θ',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',34*S),fill=INK,anchor='mm')
    c.line([(690,1130),(734,1130)],INK,3); 
    for x in (690,734): c.line([(x,1120),(x,1140)],INK,3)
    c.text(746,1130,'20 N  (oklar ölçekli)',25,GRAY,'l')
    # hesap
    c.runs(1245,[('20 N',RED),(f'  ÷  (2 × sin {deg:.0f}°)  =  ',INK),(f'{F_:.0f} N',BLUE)],56)
    c.text(560,1292,'ipin eğimi θ',24,GRAY); c.text(870,1292,'ipteki kuvvet T',24,GRAY)
    # kuvvet ucgeni
    c.text(70,1385,'üç kuvvet, uç uca, ölçekli',30,GRAY,'l')
    k=2.5; A=(100,1540-10*k); B=(100,A[1]+20*k); D=(A[0]+F_*math.cos(th)*k,A[1]+10*k)
    c.poly([A,B,D],(45,80,180,22),None); c.arrow(A,B,RED); c.arrow(B,D,BLUE); c.arrow(D,A,BLUE)
    c.text(70,A[1]+25,'G',30,RED)
    # T - aci grafigi
    X=lambda a:640+a/35*370; Y=lambda v:1720-v/140*290
    c.arrow((X(0),Y(0)),(X(37),Y(0)),INK,2.5); c.arrow((X(0),Y(0)),(X(0),Y(150)),INK,2.5)
    for v in (50,100): c.text(X(0)-10,Y(v),str(v),24,GRAY,'r'); c.line([(X(0)-5,Y(v)),(X(0),Y(v))],INK,2)
    for a in (0,10,20,30): c.text(X(a),Y(0)+22,str(a),24,GRAY); c.line([(X(a),Y(0)),(X(a),Y(0)+5)],INK,2)
    c.text(X(0)+14,Y(146),'T / N',28,INK,'l','italic'); c.text(X(18),Y(0)+58,'ipin eğimi θ (derece)',26,GRAY)
    c.line([(X(a/4),Y(10/math.sin(math.radians(a/4)))) for a in range(17,141)],BLUE,3)
    c.line([(X(0),Y(F_)),(X(deg),Y(F_)),(X(deg),Y(0))],(*GRAY,120),1.5); c.circ(X(deg),Y(F_),9,BLUE,None)
    if 5.2<t<8: c.text(540,1845,'Artar! Yaklaşık 6 katı. Dümdüz ip imkânsız.',38,O,'m','bold')
    return c.img.resize((W,H),Image.LANCZOS)
if __name__=='__main__':
    if len(sys.argv)>1: kare(float(sys.argv[1])).save(sys.argv[2]); sys.exit()
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','muzik/Newness.mp3',
     '-filter:a',f'volume=0.8,afade=t=out:st={T-1.2}:d=1.2','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-profile:v','main','-level','4.0','-g','30','-c:a','aac','-ar','48000','-b:a','160k','-t',str(T),'-movflags','+faststart','videolar/camasir_ipi_v2_kanca.mp4'],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): ff.stdin.write(kare(i/FPS).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
