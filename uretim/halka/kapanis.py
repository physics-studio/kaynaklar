# kapanış: ikon yukarıdan büyüyerek iner, sola kayar, turuncu PSI, sonra Physics Studio Interactive açılır
from PIL import Image,ImageDraw,ImageFont
import json
BG=(250,247,239,255); INK=(20,23,28,255); ORG=(168,67,15,255)
IK=Image.open("ikon192.png").convert("RGBA")
# ikonun büyük hâli keskin olsun
IK=IK.resize((768,768),Image.LANCZOS)
FT=ImageFont.truetype("../font/Poppins-Bold.ttf",58)
words=["Physics","Studio","Interactive"]
sp=FT.getlength(" "); wl=[FT.getlength(w) for w in words]; tw=sum(wl)+2*sp
IS=112; GAP=24; total=IS+GAP+tw; X0=(1080-total)/2; CY=960
TX=X0+IS+GAP
final=[TX,TX+wl[0]+sp,TX+wl[0]+wl[1]+2*sp]
start=[TX]
for w in words[:2]: start.append(start[-1]+FT.getlength(w[0])+3)
def cl(x): return max(0,min(1,x))
def out(x): x=cl(x); return 1-(1-x)**3
def io(x): x=cl(x); return x*x*(3-2*x)
def icon(im,cx,cy,s):
    s=int(round(s)); im.alpha_composite(IK.resize((s,s),Image.LANCZOS),(int(round(cx-s/2)),int(round(cy-s/2))))
def frame(t):
    im=Image.new("RGBA",(1080,1920),BG); d=ImageDraw.Draw(im)
    a=out(t/0.8); b=io((t-0.95)/0.45)
    y=-40+(CY+40)*a; s=70+(330-70)*a
    s=s+(IS-s)*b; x=540+(X0+IS/2-540)*b
    if t>=1.4:
        c=io((t-2.0)/0.7)
        for i,w in enumerate(words):
            al=int(255*cl((t-1.4-i*0.13)/0.18))
            px=start[i]+(final[i]-start[i])*c
            d.text((px,CY),w[0],font=FT,fill=ORG[:3]+(al,),anchor="lm") if al==255 else None
            if 0<al<255:
                L=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(L).text((px,CY),w[0],font=FT,fill=ORG[:3]+(al,),anchor="lm"); im.alpha_composite(L)
            # kalan harfler: açılan boşluğa soldan sağa yazılır
            rest=w[1:]; r=cl((t-2.15-i*0.12)/0.6); n=int(round(len(rest)*r))
            if n: d.text((px+FT.getlength(w[0]),CY),rest[:n],font=FT,fill=INK,anchor="lm")
    icon(im,x,y,s)
    return im.convert("RGB")
SURE=3.9
