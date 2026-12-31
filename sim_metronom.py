"""Metronom (teknik cizim tarzi). Kullanim: python sim_metronom.py [t cikti.png]
Model: hafif cubuk, M=50 g pivotun 30 mm altinda, m=10 g kayan agirlik x mm ustte, kucuk aci."""
import math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageFont
from sim_ornek_ipi2 import C,W,H,FPS,T,S,INK,GRAY,RED,BLUE,O,BG,LOGO,q,ease
M,A,m,G=.050,.030,.010,9.81
def vurus(x_mm):  # bir tik suresi (yarim periyot), s
    x=x_mm/1000; return math.pi*math.sqrt((M*A*A+m*x*x)/(G*(M*A-m*x)))
def yer(t): return 90+40*ease((t-3)/1.5)-40*ease((t-8.6)/1.5)
DT=1/3000; N=int(T/DT)+2
FAZ=np.zeros(N)
for i in range(1,N): FAZ[i]=FAZ[i-1]+math.pi*DT/vurus(yer(i*DT))
TIK=[i*DT for i in range(1,N) if int(FAZ[i]/math.pi+.5)>int(FAZ[i-1]/math.pi+.5)]
def aci(t): return 20*math.sin(FAZ[min(int(t/DT),N-1)])
def cetvel(bpm):
    lo,hi=1.,149.
    for _ in range(50):
        md=(lo+hi)/2
        lo,hi=(md,hi) if 60/vurus(md)>bpm else (lo,md)
    return lo
PX,PY,K=540,1000,3.6
def virgul(v,n=2): return f'{v:.{n}f}'.replace('.',',')
def kare(t):
    c=C(); x=yer(t); th=math.radians(aci(t)); tik=vurus(x); bpm=60/round(tik,2)
    c.text(540,150,'Ağırlığı yukarı kaydırırsan metronom',54)
    c.text(540,222,'hızlanır mı, yavaşlar mı?',54)
    c.text(540,288,'sabit ağırlık 50 g (pivotun 30 mm altında), kayan ağırlık 10 g',27,GRAY)
    c.img.paste(LOGO,(60*S,322*S))
    # govde
    c.poly([(420,520),(660,520),(830,1185),(250,1185)],(214,178,132),(92,58,36),6)
    c.poly([(442,545),(638,545),(790,1150),(290,1150)],(232,204,162),(120,82,52),2)
    c.poly([(230,1185),(850,1185),(850,1215),(230,1215)],(122,78,48),INK,3)
    c.poly([(408,500),(672,500),(668,522),(412,522)],(122,78,48),INK,3)
    # tempo cetveli (modele gore gercek yerler)
    c.poly([(498,523),(582,523),(582,705),(498,705)],(251,247,232),INK,2)
    for b in (60,72,84,100,120,132):
        y=PY-cetvel(b)*K; c.line([(503,y),(520,y)],INK,2); c.text(550,y,str(b),23,INK)
    # cubuk ve agirliklar
    u=(math.sin(th),-math.cos(th)); n=(math.cos(th),math.sin(th))
    P=lambda r,w=0:(PX+u[0]*r+n[0]*w,PY+u[1]*r+n[1]*w)
    c.line([P(-118),P(510)],INK,12); c.line([P(-118),P(510)],(196,198,204),7); c.circ(*P(510),9,(196,198,204))
    r=30*K
    c.poly([P(-r+26,-38),P(-r+26,38),P(-r-28,38),P(-r-28,-38)],(206,166,70),INK,3)
    r=x*K
    c.poly([P(r+30,-38),P(r+30,38),P(r-30,26),P(r-30,-26)],(176,180,190),INK,3)
    c.circ(PX,PY,17,(206,166,70)); c.circ(PX,PY,5,INK)
    # etiketler
    def etiket(p,tx,ty,yazi,a):
        c.line([p,(tx,ty)],(*GRAY,170),1.5); c.circ(*p,3.5,INK,None); c.text(tx+(-8 if a=='r' else 8),ty,yazi,28,INK,a)
    etiket(P(x*K,-40),228,PY-x*K-30,'kayan ağırlık','r')
    etiket((PX-17,PY),228,985,'pivot','r')
    etiket(P(-30*K,40),860,1105,'sabit ağırlık','l')
    etiket((582,620),790,580,'tempo cetveli','l')
    hz=40*(ease((t-3)/.3)-ease((t-4.3)/.3)); geri=40*(ease((t-8.6)/.3)-ease((t-9.9)/.3))
    if hz>1 or geri>1:
        yon=-1 if hz>geri else 1; yy=PY-x*K
        c.arrow((900,yy-yon*45),(900,yy+yon*45),O,9)
    # hesap
    c.runs(1262,[('60 s  ÷  ',INK),(f'{virgul(tik)} s',RED),('  =  ',INK),(f'{bpm:.0f} vuruş/dk',BLUE)],54)
    c.text(540,1315,f'kayan ağırlık pivotun {x:.0f} mm üstünde  ·  küçük açı kabulü',27,GRAY)
    # aci - zaman
    X=lambda s:80+s/T*420; Y=lambda a:1590-a*4.6
    c.text(70,1385,'çubuğun açısı',28,GRAY,'l')
    c.arrow((X(0),Y(0)),(X(T)+24,Y(0)),INK,2.5); c.arrow((X(0),1710),(X(0),1450),INK,2.5)
    c.line([(X(i/40),Y(aci(i/40))) for i in range(int(min(t,T)*40)+1)] or [(X(0),Y(0))],BLUE,3)
    c.circ(X(t),Y(aci(t)),8,BLUE,None); c.text(X(T),Y(0)+24,'zaman',24,GRAY,'r')
    # tempo - konum
    X2=lambda v:640+(v-80)/60*370; Y2=lambda b:1710-(b-40)/100*250
    c.text(600,1385,'tempo ve ağırlığın yeri',28,GRAY,'l')
    c.arrow((X2(80),Y2(40)),(X2(140)+14,Y2(40)),INK,2.5); c.arrow((X2(80),Y2(40)),(X2(80),1435),INK,2.5)
    for b in (60,90,120): c.text(X2(80)-10,Y2(b),str(b),23,GRAY,'r'); c.line([(X2(80)-5,Y2(b)),(X2(80),Y2(b))],INK,2)
    for v in (90,110,130): c.text(X2(v),Y2(40)+22,str(v),23,GRAY); c.line([(X2(v),Y2(40)),(X2(v),Y2(40)+5)],INK,2)
    c.text(X2(110),Y2(40)+54,'pivottan uzaklık (mm)',25,GRAY)
    c.line([(X2(v),Y2(60/vurus(v))) for v in range(85,136)],BLUE,3); c.circ(X2(x),Y2(bpm),9,BLUE,None)
    if 5.2<t<8.6: c.text(540,1845,'Yavaşlar! Ağırlık yükseldikçe tik uzar.',38,O,'m','bold')
    return c.img.resize((W,H),Image.LANCZOS)
def sesler(yol,hz=48000):
    a=np.zeros(int(T*hz))
    tt=np.arange(int(.05*hz))/hz
    klik=(np.sin(2*np.pi*1900*tt)+.6*np.sin(2*np.pi*3100*tt))*np.exp(-tt*150)*.45
    for s in TIK:
        i=int(s*hz)
        if i<len(a): n=min(len(klik),len(a)-i); a[i:i+n]+=klik[:n]
    with wave.open(yol,'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(hz); w.writeframes((np.clip(a,-1,1)*32000).astype('<i2').tobytes())
if __name__=='__main__':
    if len(sys.argv)>1: kare(float(sys.argv[1])).save(sys.argv[2]); sys.exit()
    sesler('/tmp/tik.wav')
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','/tmp/tik.wav','-i','muzik/Cinemato.mp3',
     '-filter_complex',f'[2:a]volume=0.22[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={T-.8}:d=0.8[s]','-map','0:v','-map','[s]',
     '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-profile:v','main','-level','4.0','-g','30','-c:a','aac','-ar','48000','-b:a','160k','-t',str(T),'-movflags','+faststart','videolar/metronom_kanca.mp4'],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): ff.stdin.write(kare(i/FPS).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
