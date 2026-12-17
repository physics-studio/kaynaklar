"""Reel kapagi uretir: videodan bir kare + buyuk baslik. Izgara (3:4 orta kirpma) icin baslik guvenli alanda.
Kullanim: python kapak.py video.mp4 saniye "Baslik" cikti.jpg"""
import subprocess, sys
from PIL import Image, ImageDraw
import sim_video as sv
from sim_video import W, H, BG, GRID, TXT, GRAYT, font, F_SERIF, F_SANSB, F_SANS


def sar(d, metin, f, maxw):
    satir, cur = [], ""
    for k in metin.split():
        t = (cur + " " + k).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            satir.append(cur)
            cur = k
    satir.append(cur)
    return satir


def kapak(video, t, baslik, cikti):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", "/tmp/_k.png"], check=True)
    img = Image.open("/tmp/_k.png").convert("RGB")
    d = ImageDraw.Draw(img)
    # ust bandi temizle (yazi alani): zemin + izgara
    d.rectangle((0, 140, W, 484), fill=BG)
    for x in range(0, W, 60):
        d.line([(x, 140), (x, 484)], fill=GRID, width=1)
    for y in range(180, 484, 60):
        d.line([(0, y), (W, y)], fill=GRID, width=1)
    f = font(F_SERIF, 104)
    satir = sar(d, baslik, f, 940)
    while len(satir) > 2:
        f = font(F_SERIF, f.size - 8)
        satir = sar(d, baslik, f, 940)
    y = 262
    sv.aralikli(d, (W / 2, 252), "PHYSICS STUDIO", font(F_SANS, 26), (150, 146, 138), 10)
    y = 318
    for s in satir:
        w = d.textlength(s, font=f)
        d.text(((W - w) / 2, y), s, font=f, fill=TXT)
        y += int(f.size * 1.15)
    img.save(cikti, quality=92)
    # 3:4 izgara onizleme
    c = img.crop((0, (H - 1440) // 2, W, (H - 1440) // 2 + 1440))
    c.save("/tmp/izgara_" + cikti.split("/")[-1].replace(".jpg", ".png"))


if __name__ == "__main__":
    kapak(sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4])
