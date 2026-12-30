"""Cift yarik, acik tema: ikinci yarik acilinca isaretli yere elektron gelmez.
Tek yarik: sinc^2(x/A); iki yarik: cos^2(pi x/P)*sinc^2(x/A) (ideal uzak alan)."""
import math, subprocess, sys, glob
import numpy as np
from PIL import Image, ImageDraw
from sim_video import font, F_SANS, F_SANSB
W,H,FPS,T=1080,1920,30,14.0
CREAM,INK,GRAY,O,KUTU=(251,246,236),(47,42,38),(128,120,108),(168,67,15),(255,253,248)
P,A,X=170.0,330.0,450
X0=P/2                     # karanlik cizgi
A0,A1,B0,B1=0.0,4.6,5.0,11.2
def ornek(n,iki,seed):
    r=np.random.default_rng(seed); xs=[]
    while len(xs)<n:
        x=r.uniform(-X,X); p=np.sinc(x/A)**2*(math.cos(math.pi*x/P)**2 if iki else 1)
        if r.random()<p: xs.append(x)
    return np.array(xs), r.uniform(0,1,n)
def zaman(n,a,b): return a+(b-a)*(np.arange(n)/n)**0.8
S={False:(*ornek(900,False,3),zaman(900,A0-0.5,A1)), True:(*ornek(2200,True,7),zaman(2200,B0,B1))}
def orta(d,y,t,f,c=INK):
    while d.textlength(t,font=f)>W-80: f=font(F_SANSB,f.size-2)
    d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def kare(t):
    iki=t>=B0-0.4
    img=Image.new('RGB',(W,H),CREAM); d=ImageDraw.Draw(img,'RGBA')
    orta(d,190,'P H Y S I C S   S T U D I O',font(F_SANS,28),GRAY)
    if t<4.6: b,c='İkinci yarığı açarsak','turuncu şeride ne olur?'
    elif t<8.0: b,c='Şimdi iki yarık da açık.','Turuncu şeride bak!'
    elif t<11.4: b,c='Daha çok yol açtık,','ama şerit neredeyse boş kalıyor!'
    else: b,c='Elektron dalga gibi davranır:','dalgalar orada söner.'
    orta(d,260,b,font(F_SANSB,62)); orta(d,345,c,font(F_SANSB,62),O)
    bx,by=W/2,660; yar=[bx-60,bx+60]
    acik=[True, t>=B0-0.4]
    d.ellipse((bx-20,480,bx+20,520),fill=INK); d.text((bx+40,482),'elektronlar',font=font(F_SANS,32),fill=GRAY)
    for k in range(6):  # tek tek giden elektronlar
        q=(t*2.2+k/6)%1; sx=yar[k%2] if acik[1] else yar[0]
        x=bx+(sx-bx)*q; y=520+(by-520)*q; d.ellipse((x-6,y-6,x+6,y+6),fill=O)
    for i,sx in enumerate(yar):
        if not acik[i]: continue
        ph=(t*110)%46
        for k in range(8):
            r=ph+46*k
            if r>8: d.arc((sx-r,by-r,sx+r,by+r),20,160,fill=(*O,int(110*max(0,1-r/380))),width=3)
    son=40
    for i,sx in enumerate(yar):
        d.rectangle((son,by-10,sx-16,by+10),fill=INK); son=sx+16
        if not acik[i]: d.rectangle((sx-18,by-10,sx+18,by+10),fill=INK); d.text((sx-38,by-64),'kapalı',font=font(F_SANS,30),fill=GRAY)
    d.rectangle((son,by-10,W-40,by+10),fill=INK)
    f=font(F_SANSB,34)
    d.text((60,by-70),'2 yarık açık' if acik[1] else '1 yarık açık',font=f,fill=INK)
    y0,y1=1000,1440
    d.rounded_rectangle((60,y0,W-60,y1),18,fill=KUTU,outline=INK,width=3)
    d.text((80,y0-46),'ekran',font=font(F_SANS,32),fill=GRAY)
    mx=W/2+X0; d.rectangle((mx-13,y0+4,mx+13,y1-4),fill=(*O,45),outline=O,width=4)
    xs,ys,ts=S[iki]; n=int(np.searchsorted(ts,t))
    for x,u in zip(xs[:n],ys[:n]):
        px,py=W/2+x,y0+14+u*(y1-y0-28); d.ellipse((px-3.2,py-3.2,px+3.2,py+3.2),fill=INK)
    say=int(np.sum(np.abs(xs[:n]-X0)<13))
    orta(d,1462,('2 yarık: ' if acik[1] else '1 yarık: ')+'turuncu şeride düşen elektron',font(F_SANS,34),GRAY)
    orta(d,1505,str(say),font(F_SANSB,90),O)
    if iki: orta(d,1720,'(tek yarık açıkken: '+str(int(np.sum(np.abs(S[False][0]-X0)<13)))+')',font(F_SANS,36),GRAY)
    if t>=11.4: orta(d,1625,'karanlık çizgi:  d·sinθ = (n + ½)λ',font(F_SANSB,40))
    return img,say
if __name__=='__main__':
    if len(sys.argv)>2:
        kare(float(sys.argv[2]))[0].save(sys.argv[1]); sys.exit()
    print('serit',kare(4.55)[1],kare(11.3)[1])
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',glob.glob('muzik/*')[0],
      '-filter:a',f'volume=0.8,afade=t=out:st={T-1.2}:d=1.2','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-profile:v','main','-level','4.0','-g','30','-ar','48000','-c:a','aac','-b:a','160k','-t',str(T),'-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): ff.stdin.write(kare(i/FPS)[0].tobytes())
    ff.stdin.close(); ff.wait()
