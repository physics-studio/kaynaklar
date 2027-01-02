import json,math,subprocess,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
exec(open('yazi.py').read().split('for m in ("acilis","cozum")')[0].replace('from PIL import Image,ImageDraw,ImageFont',''))
LOGO=Image.open("../../marka/logo_ust.png").convert("RGBA").resize((675,80),Image.LANCZOS)
def logo(d): pass
plan=json.load(open("plan.json")); meta=json.load(open("meta.json")); j=json.load(open("acilis.json")); jc=json.load(open("cozum.json"))
bg=Image.open("bg.png").convert("RGBA")
LT=j["lt"]; LB=j["lb"]
def scene(k):
    m=meta[k]; cr=Image.open(f"crops/{k}.png").convert("RGBA")
    mask=Image.new("L",cr.size,0); ImageDraw.Draw(mask).rectangle((12,12,cr.width-13,cr.height-13),fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(5)); im=bg.copy(); im.paste(cr,(m["x"],m["ytop"]),mask); return im
def panel(d,lines):
    d.rounded_rectangle((50,1395,1030,1840),26,fill=(12,16,28,228))
    for y,s,sz,w,c in lines: d.text((540,y),s,font=F(sz,w),fill=c,anchor="mm")
def head(d,a,b,s2=47):
    d.text((540,225),a,font=F(60,"Bold"),fill=INK,anchor="mm"); d.text((540,305),b,font=F(s2,"Bold"),fill=ACC,anchor="mm")
GR=(120,235,160,255); OR=(255,176,80,255)
def para(d,pts_):
    for i in range(0,len(pts_)-3,6): d.line([pts_[i],pts_[i+3]],fill=(255,255,255,235),width=5)
trail={}
def overlay(k,ov,o,seen):
    m=meta[k]; im=scene(k); L=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(L); logo(d)
    h=int(k.split("_")[0]); v=o["v"]
    def readout(extra):
        panel(d,[(1478,f"{h} m'den bırakıldı",50,"Bold",W),(1580,f"yükseklik {o['top']:.1f} m".replace(".",","),44,"Medium",GRY),
                 (1650,f"hız {v:.1f} m/s".replace(".",","),44,"Medium",GRY)]+extra)
    slow=[(1765,"ağır çekim",32,"Regular",GRY)]
    if ov=="hook":
        head(d,"Bu halkayı dönmek için","araç en az kaç metreden bırakılmalı?")
        dim(d,LT[0],LT[1],LB[1]); tag(d,LT[0],(LT[1]+LB[1])/2,"2R = 16 m")
        dash(d,(m["car"][0]+70,LT[1]),tuple(LT)); tag(d,m["car"][0]+190,LT[1]-40,"h = 16 m")
        panel(d,[(1478,"R = 8 m · motorsuz araç · sürtünmesiz ray",36,"Medium",GRY),(1590,"Halkanın tepesi 16 m.",52,"Bold",W),
                 (1665,"16 m'den bırakmak yeter mi?",52,"Bold",AM),(1770,"Önce mankenlerle deneyelim.",34,"Regular",GRY)])
    elif ov in ("a16","a18","a20"):
        head(d,f"{h} metre","Tepeyi geçebilecek mi?"); readout([])
    elif ov=="a16f":
        if len(seen)>16: para(d,seen[:-9])
        head(d,"Raydan ayrıldı!","16 m yetmedi",52)
        panel(d,[(1500,"13,3 m yükseklikte ray kuvveti sıfır oldu.",40,"SemiBold",W),(1585,"Araç tepeye (16 m) ulaşamadan",40,"Medium",GRY),
                 (1640,"eğik atış yaparak yere düştü.",40,"Medium",GRY),(1755,"Daha yüksekten: 20 m",44,"Bold",AM)])
    elif ov=="coz":
        head(d,"Sınır durum: tepede","ray araca kuvvet uygulamaz (N = 0)")
        c=m["car"]; arrow(d,(c[0]-40,c[1]),(m["vt"][0],c[1]),GR); tag(d,m["vt"][0]+10,c[1]+55,"v")
        arrow(d,(c[0],c[1]+30),tuple(m["mg"]),OR); tag(d,m["mg"][0]+62,m["mg"][1]-30,"mg")
        dash(d,tuple(jc["top"]),(1000,jc["gtop"][1])); dim(d,1000,jc["gtop"][1],jc["ground"][1]); tag(d,955,jc["gtop"][1]-42,"h = 20 m")
        d.rounded_rectangle((50,1395,1030,1840),26,fill=(12,16,28,228))
        rows=(("Tepede","mg = mv²/R  →  v² = gR"),("Enerji","mgh = mg·2R + ½mv²"),("Sonuç","h = 2R + R/2 = 2,5R"))
        for i,(a,b) in enumerate(rows):
            y=1470+i*92; d.text((105,y),a,font=F(32,"Medium"),fill=GRY,anchor="lm"); d.text((300,y),b,font=F(44,"SemiBold"),fill=W,anchor="lm")
            d.line([(105,y+46),(975,y+46)],fill=(255,255,255,40),width=2)
        d.text((540,1768),"h ≥ 2,5 × 8 m = 20 m",font=F(58,"Bold"),fill=AM,anchor="mm")
    else:
        head(d,"20 metreden","turu tamamladı",56)
        panel(d,[(1500,"En az yükseklik, halkanın yarıçapının",40,"Medium",GRY),(1610,"h = 2,5 R",86,"Bold",AM),
                 (1715,"Kütleye bağlı değil.",42,"SemiBold",W),(1785,"g = 10 m/s²",30,"Regular",GRY)])
    L.alpha_composite(LOGO,((1080-675)//2,72))
    return Image.alpha_composite(im,L).convert("RGB")
def main(preview=None):
    os.makedirs("frames",exist_ok=True); seen=[]; last=None; cache=None
    for i,(k,ov) in enumerate(plan["frames"]):
        o=plan["poses"][k]
        if ov.endswith("f"):
            if o["fly"] and not o.get("hit") and (not seen or k!=last):
                seen.append(tuple(meta[k]["car"]))
        else: seen=[]
        key=(k,ov,len(seen))
        if preview is not None and i not in preview: last=k; continue
        if cache is None or cache[0]!=key: cache=(key,overlay(k,ov,o,seen))
        cache[1].save(f"frames/{i:05d}.jpg",quality=92); last=k
    json.dump(len(plan["frames"]),open("n.json","w"))
import sys
main(None if len(sys.argv)<2 else {int(a) for a in sys.argv[1:]})
