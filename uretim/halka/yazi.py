from PIL import Image,ImageDraw,ImageFont
import json,math,subprocess
def F(sz,w="Regular"):
    return ImageFont.truetype(f"../font/Inter-{w}.otf",sz)
INK=(18,24,38); ACC=(168,67,15); W=(255,255,255); GRY=(185,192,205); AM=(240,170,90)
def logo(d):
    d.rounded_rectangle((318,88,364,134),10,fill=ACC); d.text((341,111),"Ψ",font=F(36,"Bold"),fill=W,anchor="mm")
    d.text((380,111),"Physics Studio Interactive",font=F(29,"SemiBold"),fill=INK,anchor="lm")
def tag(d,x,y,s,sz=32,fill=(14,18,30,215),fg=W):
    f=F(sz,"SemiBold"); w=d.textlength(s,font=f)
    d.rounded_rectangle((x-w/2-18,y-sz*.8,x+w/2+18,y+sz*.8),9,fill=fill); d.text((x,y),s,font=f,fill=fg,anchor="mm")
def dash(d,a,b,c=W,wd=3):
    L=math.dist(a,b); n=int(L//24)
    for i in range(n):
        t0=i/n; t1=(i+.55)/n
        d.line([(a[0]+(b[0]-a[0])*t0,a[1]+(b[1]-a[1])*t0),(a[0]+(b[0]-a[0])*t1,a[1]+(b[1]-a[1])*t1)],fill=c,width=wd)
def arrow(d,a,b,c,wd=8):
    an=math.atan2(b[1]-a[1],b[0]-a[0]); h=28
    base=(b[0]-h*math.cos(an),b[1]-h*math.sin(an))
    d.line([a,base],fill=c,width=wd)
    d.polygon([b,(b[0]-h*math.cos(an-.42),b[1]-h*math.sin(an-.42)),(b[0]-h*math.cos(an+.42),b[1]-h*math.sin(an+.42))],fill=c)
def dim(d,x,y1,y2,c=W):
    d.line([(x,y1),(x,y2)],fill=c,width=3)
    for y in (y1,y2): d.line([(x-13,y),(x+13,y)],fill=c,width=3)
for m in ("acilis","cozum"):
    j=json.load(open(m+".json")); im=Image.open(f"r_{m}.png").convert("RGBA")
    o=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(o); logo(d)
    title=("Bu halkayı dönmek için","araç en az kaç metreden bırakılmalı?") if m=="acilis" else ("Sınır durum: tepede","ray araca kuvvet uygulamaz (N = 0)")
    d.text((540,225),title[0],font=F(60,"Bold"),fill=INK,anchor="mm"); d.text((540,305),title[1],font=F(47,"Bold"),fill=ACC,anchor="mm")
    if m=="acilis":
        y=j["car"][1]; cx=j["car"][0]
        dash(d,(cx+70,j["lt"][1]),(j["lt"][0],j["lt"][1]))
        dim(d,j["lt"][0],j["lt"][1],j["lb"][1]); tag(d,j["lt"][0],(j["lt"][1]+j["lb"][1])/2,"2R = 16 m")
        tag(d,cx+190,j["lt"][1]-40,"h = 16 m")
    else:
        car=j["car"]
        arrow(d,(car[0]-40,car[1]),(j["vtip"][0],car[1]),(120,235,160,255)); tag(d,j["vtip"][0]+10,car[1]+55,"v")
        arrow(d,(car[0],car[1]+30),tuple(j["mg"]),(255,176,80,255)); tag(d,j["mg"][0]+62,j["mg"][1]-30,"mg")
        dash(d,tuple(j["top"]),(1000,j["gtop"][1]))
        dim(d,1000,j["gtop"][1],j["ground"][1]); tag(d,955,j["gtop"][1]-42,"h = 20 m")
    d.rounded_rectangle((50,1395,1030,1840),26,fill=(12,16,28,228))
    if m=="acilis":
        d.text((540,1478),"R = 8 m · motorsuz araç · sürtünmesiz ray",font=F(36,"Medium"),fill=GRY,anchor="mm")
        d.text((540,1590),"Halkanın tepesi 16 m.",font=F(52,"Bold"),fill=W,anchor="mm")
        d.text((540,1665),"16 m'den bırakmak yeter mi?",font=F(52,"Bold"),fill=AM,anchor="mm")
        d.text((540,1770),"Tahminini yaz, sonra deneyelim.",font=F(34,"Regular"),fill=GRY,anchor="mm")
    else:
        rows=(("Tepede","mg = mv²/R  →  v² = gR"),("Enerji","mgh = mg·2R + ½mv²"),("Sonuç","h = 2R + R/2 = 2,5R"))
        for i,(a,b) in enumerate(rows):
            y=1470+i*92; d.text((105,y),a,font=F(32,"Medium"),fill=GRY,anchor="lm"); d.text((300,y),b,font=F(44,"SemiBold"),fill=W,anchor="lm")
            d.line([(105,y+46),(975,y+46)],fill=(255,255,255,40),width=2)
        d.text((540,1768),"h ≥ 2,5 × 8 m = 20 m",font=F(58,"Bold"),fill=AM,anchor="mm")
    Image.alpha_composite(im,o).convert("RGB").save("1_acilis.png" if m=="acilis" else "2_cozum.png")
a,b=Image.open('1_acilis.png'),Image.open('2_cozum.png')
c=Image.new('RGB',(2190,1920),'#888'); c.paste(a,(0,0)); c.paste(b,(1110,0)); c.resize((1095,960)).save('ikisi.png')
