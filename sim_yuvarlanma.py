"""Dolu silindir - ince boru yarisi. Kullanim: python sim_yuvarlanma.py [t cikti.png]
Model: kaymadan yuvarlanma, a = g sin(th)/(1+k), k=1/2 dolu, k=1 ince boru.
m=1 kg, R=10 cm, rampa 3 m, 15 derece, g=9,81. 4 kat agir cekim."""
import math, subprocess, sys, wave, struct
from PIL import Image
from sim_ornek_ipi2 import C,W,H,FPS,T,S,INK,GRAY,RED,BLUE,O,BG,LOGO,q,font
G,M,R,L=9.81,1.0,.10,3.0
TH=math.radians(15); AGIR=4.0; BIRAK=1.0
PPM=290.0; X0=70
def a_(k): return G*math.sin(TH)/(1+k)
def t_in(k): return math.sqrt(2*L/a_(k))
DUZ=(1028-30-(X0+L*math.cos(TH)*PPM))/PPM        # rampa sonrasi duz kisim (m)
def durum(k,tau):
    """yol s (m), hiz (m/s); rampadan sonra sabit hiz, yumusak takozda durur"""
    a=a_(k); ti=t_in(k)
    if tau<=0: return 0.0,0.0
    if tau<ti: return .5*a*tau*tau, a*tau
    v=a*ti; s=L+v*(tau-ti)
    if s>=L+DUZ: return L+DUZ,0.0
    return s,v
def v_(x,n=2): return f'{x:.{n}f}'.replace('.',',')
AHSAP=(206,170,122); KOYU=(120,86,52)
def rampa(c,y0,k,s,renk):
    """y0: rampa ustundeki baslangic yuzey yuksekligi (px)"""
    x1=X0+L*math.cos(TH)*PPM; y1=y0+L*math.sin(TH)*PPM; taban=y1+34
    c.poly([(X0-30,y0-8.04),(X0,y0),(x1,y1),(1060,y1),(1060,taban),(X0-30,taban)],AHSAP,KOYU,3)
    for i in range(1,4):
        xx=X0+i*(x1-X0)/4; yy=y0+(xx-X0)*math.tan(TH)
        c.line([(xx,yy+6),(xx,taban-3)],KOYU,2)
    for m_ in range(0,4):                                  # metre isaretleri
        px=X0+m_*math.cos(TH)*PPM; py=y0+m_*math.sin(TH)*PPM
        c.line([(px,py),(px-4,py+15)],INK,3); c.text(px-8,py+32,f'{m_} m',22,INK)
    c.line([(x1,y1-84),(x1,y1)],INK,3); c.poly([(x1,y1-84),(x1+34,y1-74),(x1,y1-64)],O,INK,2)
    c.poly([(1028,y1-44),(1056,y1-44),(1056,y1),(1028,y1)],(120,124,134),INK,2.5)
    # silindirin merkezi: yuzeye R kadar dik uzaklikta
    r=R*PPM
    if s<=L:
        cx=X0+s*math.cos(TH)*PPM+r*math.sin(TH); cy=y0+s*math.sin(TH)*PPM-r*math.cos(TH)
    else:
        u=min((s-L)/.12,1)
        cx=x1+(s-L)*PPM+r*math.sin(TH)*(1-u); cy=y1-r*(math.cos(TH)*(1-u)+u)
    an=s/R
    if k<1:
        c.circ(cx,cy,r,renk,INK,3); c.circ(cx,cy,r*.82,tuple(min(255,v+28) for v in renk),None)
    else:
        c.circ(cx,cy,r,renk,INK,3); c.circ(cx,cy,r*.8,BG,INK,2.5)
    ic=0 if k<1 else r*.8
    c.line([(cx+ic*math.cos(an),cy+ic*math.sin(an)),(cx+r*.97*math.cos(an),cy+r*.97*math.sin(an))],(255,255,255),5)
    if k==1: c.circ(cx+r*.9*math.cos(an),cy+r*.9*math.sin(an),7,(255,214,70),INK,1.5)
    if s==0:                                               # tutucu pim
        px=cx+(r+5)*math.cos(TH); py=cy+(r+5)*math.sin(TH)
        c.line([(px+14*math.sin(TH),py+30),(px,py-26)],INK,7)
    return y1
def cubuk(c,x,y,k,s,ad,renk):
    Ep=M*G*(L-min(s,L))*math.sin(TH)
    v=durum(k,9)[1] if False else math.sqrt(2*a_(k)*min(s,L))
    Eo=.5*M*v*v; Ed=k*Eo; top=M*G*L*math.sin(TH); gen=640
    c.text(x,y-34,ad,30,renk,'l','bold')
    x0=x
    for e,col in ((Eo,BLUE),(Ed,(214,128,30)),(Ep,(206,198,184))):
        w=gen*e/top
        if w>0.5: c.poly([(x0,y),(x0+w,y),(x0+w,y+46),(x0,y+46)],col,None)
        x0+=w
    c.poly([(x,y),(x+gen,y),(x+gen,y+46),(x,y+46)],None,INK,2.5)
    c.text(x+gen+24,y+23,f'{v_(v,1)} m/s',34,renk,'l','bold')
def kare(t):
    c=C()
    c.text(540,150,'Aynı kütle, aynı boyut: dolu silindir',52)
    c.text(540,220,'mi, içi boş boru mu önce iner?',52)
    c.text(540,288,'kaymadan yuvarlanıyorlar, hava direnci yok  ·  4 kat ağır çekim',27,GRAY)
    c.img.paste(LOGO,(60*S,322*S))
    tau=max(0,t-BIRAK)/AGIR
    sd,_=durum(.5,tau); sb,_=durum(1,tau)
    c.text(1020,452,'DOLU SİLİNDİR',32,RED,'r','bold')
    y1=rampa(c,500,.5,sd,(196,62,70))
    c.text(1020,812,'İÇİ BOŞ BORU',32,BLUE,'r','bold')
    rampa(c,860,1,sb,(66,100,188))
    c.text(540,1215,f'geçen süre  t = {v_(min(tau,t_in(1)))} s',42)
    cubuk(c,110,1310,.5,sd,'dolu silindir',RED)
    cubuk(c,110,1440,1,sb,'boru',BLUE)
    for i,(ad,col) in enumerate((('ilerleme',BLUE),('dönme',(214,128,30)),('yükseklik',(206,198,184)))):
        x=215+i*250
        c.poly([(x,1530),(x+30,1530),(x+30,1560),(x,1560)],col,INK,1.5); c.text(x+42,1545,ad,30,INK,'l')
    if tau>=t_in(.5): c.text(300,1640,f'dolu: {v_(t_in(.5))} s',44,RED,'m','bold')
    if tau>=t_in(1): c.text(780,1640,f'boru: {v_(t_in(1))} s',44,BLUE,'m','bold')
    if tau>=t_in(1):
        c.text(540,1735,'Dolu silindir kazanır! Boru, enerjisinin',40,O,'m','bold')
        c.text(540,1795,'yarısını dönmeye harcar, dolu olan üçte birini.',40,O,'m','bold')
    return c.img.resize((W,H),Image.LANCZOS)
def ses(yol):
    sr=48000; a=[0.0]*int(sr*T)
    olay=[(BIRAK,.3,900,60)]+[(BIRAK+AGIR*(t_in(k)+DUZ/(a_(k)*t_in(k))),.5,130,22) for k in (.5,1)]
    for t0,g,f,soluk in olay:
        for i in range(int(sr*.3)):
            j=int(t0*sr)+i
            if j<len(a): a[j]+=g*math.sin(2*math.pi*f*i/sr)*math.exp(-i/sr*soluk)*min(i/100,1)
    w=wave.open(yol,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(b''.join(struct.pack('<h',int(32000*x)) for x in a)); w.close()
if __name__=='__main__':
    if len(sys.argv)>1: kare(float(sys.argv[1])).save(sys.argv[2]); sys.exit()
    ses('/home/claude/ornek/tok.wav')
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','muzik/technologist.mp3','-i','/home/claude/ornek/tok.wav',
     '-filter_complex',f'[1:a]volume=0.4,atrim=0:{T}[m];[m][2:a]amix=inputs=2:duration=shortest:normalize=0,afade=t=out:st={T-1.2}:d=1.2[s]','-map','0:v','-map','[s]',
     '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-profile:v','main','-level','4.0','-g','30','-c:a','aac','-ar','48000','-b:a','160k','-t',str(T),'-movflags','+faststart','videolar/yuvarlanma_kanca.mp4'],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): ff.stdin.write(kare(i/FPS).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
