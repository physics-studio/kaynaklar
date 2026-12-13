#!/usr/bin/env python3
"""Physics Studio video fabrikasi.

Bir konu (konular.json) alir; defter sayfasi tarzinda 1080x1920 animasyon,
Turkce seslendirme (edge-tts) ve ffmpeg ile montaj yapar.
Kullanim:
    python uret.py --adet 2            # siradaki kullanilmamis konulari uretir
    python uret.py --konu salincak     # belirli bir konu
Cikti: videolar/<id>.mp4 ve videolar/<id>.txt (Instagram aciklamasi)
"""
import argparse
import asyncio
import json
import os
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 20
INK = (33, 52, 160)
RED = (196, 48, 40)
PAPER = (248, 244, 232)
LINE = (190, 208, 232)
DESK = (150, 104, 66)

FONT_ADAYLARI = [
    os.environ.get("FONT_YOLU", ""),
    "fonts/Caveat.ttf",
    "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def font_bul():
    for yol in FONT_ADAYLARI:
        if yol and os.path.exists(yol):
            return yol
    sys.exit("Font bulunamadi")


FONT_YOLU = font_bul()


def font(boyut, kalin=True):
    f = ImageFont.truetype(FONT_YOLU, boyut)
    try:  # Caveat degisken fontu
        f.set_variation_by_axes([700 if kalin else 500])
    except Exception:
        pass
    return f


def sar(metin, f, genislik):
    """Metni piksel genisligine gore satirlara boler."""
    satirlar, cur = [], ""
    for kelime in metin.split():
        deneme = (cur + " " + kelime).strip()
        if f.getlength(deneme) <= genislik:
            cur = deneme
        else:
            if cur:
                satirlar.append(cur)
            cur = kelime
    if cur:
        satirlar.append(cur)
    return satirlar


def arka_plan():
    img = Image.new("RGB", (W, H), DESK)
    d = ImageDraw.Draw(img)
    for y in range(0, H, 14):  # masa damarlari
        ton = 6 if (y // 14) % 3 else -6
        d.line([(0, y), (W, y)], fill=tuple(max(0, min(255, c + ton)) for c in DESK), width=2)
    # golge + defter
    d.rounded_rectangle((74, 134, 1030, 1814), 26, fill=(110, 74, 46))
    d.rounded_rectangle((60, 120, 1020, 1800), 26, fill=PAPER)
    for y in range(250, 1760, 64):  # cizgiler
        d.line([(100, y), (990, y)], fill=LINE, width=3)
    d.line([(160, 130), (160, 1790)], fill=(226, 150, 150), width=4)  # kenar boslugu
    for y in range(170, 1780, 92):  # spiraller
        d.rounded_rectangle((26, y, 110, y + 24), 12, fill=(70, 70, 76))
        d.rounded_rectangle((26, y + 4, 106, y + 14), 6, fill=(150, 150, 158))
    d.text((190, 1722), "@physics.studio0", font=font(48, False), fill=INK)
    return img


def yazi_orani(metin, a, b, t):
    """t zamaninda metnin ne kadari gorunur (daktilo)."""
    if t <= a:
        return ""
    if t >= b:
        return metin
    n = int(len(metin) * (t - a) / (b - a))
    return metin[:n]


def zig_zag_alt_cizgi(d, x0, x1, y, renk, oran):
    x1 = x0 + (x1 - x0) * oran
    pts, x, yon = [], x0, 0
    while x < x1:
        pts.append((x, y + (6 if yon else -6)))
        x += 18
        yon ^= 1
    if len(pts) > 1:
        d.line(pts, fill=renk, width=6)


def kart(d, x, y, w, h, etiket, satirlar, bar, renk, t, a, b):
    """Karsilastirma karti (tablet). t: sure icindeki oran. h'ye gore olceklenir."""
    if t < a:
        return
    o = h / 400.0
    d.rounded_rectangle((x + 10, y + 10, x + w + 10, y + h + 10), 34, fill=(60, 60, 66))
    d.rounded_rectangle((x, y, x + w, y + h), 34, fill=(36, 38, 44))
    d.rounded_rectangle((x + 16, y + 16, x + w - 16, y + h - 16), 22, fill=(252, 252, 250))
    for gx in range(x + 16, x + w - 16, 40):
        d.line([(gx, y + 16), (gx, y + h - 16)], fill=(226, 232, 242), width=1)
    for gy in range(y + 16, y + h - 16, 40):
        d.line([(x + 16, gy), (x + w - 16, gy)], fill=(226, 232, 242), width=1)
    ara = (b - a) / (len(satirlar) + 2)
    f_e = font(int(66 * o))
    while f_e.getlength(etiket) > w - 100 and f_e.size > 30:
        f_e = font(f_e.size - 2)
    d.text((x + 50, y + 44 * o), yazi_orani(etiket, a, a + ara, t), font=f_e, fill=renk)
    f_l = font(int(54 * o), False)
    while max(f_l.getlength(s) for s in satirlar) > w - 100 and f_l.size > 28:
        f_l = font(f_l.size - 2, False)
    yy = y + 134 * o
    for i, s in enumerate(satirlar):
        d.text((x + 50, yy), yazi_orani(s, a + ara * (i + 1), a + ara * (i + 2), t), font=f_l, fill=INK)
        yy += 74 * o
    bx, by, bw, bh = x + 50, y + h - 84 * o, w - 100, 36 * o
    d.rounded_rectangle((bx, by, bx + bw, by + bh), 17, fill=(224, 228, 238))
    dolu = max(0.0, min(1.0, (t - (b - 2 * ara)) / (2 * ara))) * bar
    if dolu > 0:
        d.rounded_rectangle((bx, by, bx + max(bh, bw * dolu), by + bh), 17, fill=renk)


def kare_ciz(zemin, k, t):
    img = zemin.copy()
    d = ImageDraw.Draw(img)
    f_b = font(84)
    baslik_satirlari = sar(k["baslik"], f_b, 800)
    y = 160
    toplam = " ".join(baslik_satirlari)
    kalan = len(yazi_orani(toplam, 0.02, 0.14, t))
    for s in baslik_satirlari:
        d.text((190, y), s[:max(0, kalan)], font=f_b, fill=INK)
        kalan -= len(s) + 1
        y += 96
    f_s = font(52, False)
    y += 14
    soru_satirlari = sar(k["soru"], f_s, 800)
    kalan = len(yazi_orani(k["soru"], 0.15, 0.26, t))
    for s in soru_satirlari:
        d.text((190, y), s[:max(0, kalan)], font=f_s, fill=RED)
        kalan -= len(s) + 1
        y += 62
    f_c = font(58)
    sonuc_satirlari = sar(k["sonuc"], f_c, 800)
    sonuc_h = len(sonuc_satirlari) * 68 + 30
    ky = y + 24
    bos = 1700 - ky - sonuc_h - 40
    kh = int(max(250, min(400, bos / 2)))
    kart(d, 190, ky, 790, kh, k["a"]["etiket"], k["a"]["satirlar"], k["a"]["bar"], RED, t, 0.28, 0.52)
    kart(d, 190, ky + kh + 40, 790, kh, k["b"]["etiket"], k["b"]["satirlar"], k["b"]["bar"], INK, t, 0.54, 0.78)
    sy = ky + 2 * kh + 80
    kalan = len(yazi_orani(k["sonuc"], 0.80, 0.93, t))
    for s in sonuc_satirlari:
        d.text((190, sy), s[:max(0, kalan)], font=f_c, fill=RED)
        kalan -= len(s) + 1
        sy += 68
    if t > 0.93:
        zig_zag_alt_cizgi(d, 190, 980, sy + 2, RED, min(1.0, (t - 0.93) / 0.05))
    return img


def anlatim(k):
    return " ".join([k["baslik"], k["soru"], k["a"]["say"], k["b"]["say"], k["sonuc"]])


async def ses_uret(metin, yol, ses="tr-TR-AhmetNeural"):
    import edge_tts
    await edge_tts.Communicate(metin, ses, rate="+5%").save(yol)


def sure_olc(yol):
    c = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yol],
        capture_output=True, text=True, check=True)
    return float(c.stdout.strip())


def aciklama(k):
    a, b = k["a"], k["b"]
    return (
        f"{k['emoji']} {k['baslik']}\n\n{k['soru']}\n\n"
        f"Herkes \"{k['yanlis']}\" diyor ama...\n"
        f"{a['ozet']} ✅\n{b['ozet']} ✅\n\n{k['sonuc']}\n\n"
        f"Takip edip beğenirsen sevinirim 🙏\n\nKonu - {k['konu']}\n"
        f"#yks #tytfizik #fizik #{k['etiket']} #physicsstudio\n")


def video_uret(k, cikis="videolar"):
    os.makedirs(cikis, exist_ok=True)
    gecici = f"/tmp/ps_{k['id']}"
    os.makedirs(gecici, exist_ok=True)
    mp3 = f"{gecici}/ses.mp3"
    if os.environ.get("SESSIZ") == "1":  # yerel test: ses yok
        sure = 14.0
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                        "-t", str(sure), mp3], check=True)
    else:
        asyncio.run(ses_uret(anlatim(k), mp3))
        sure = max(14.0, sure_olc(mp3) + 1.2)
    n = int(sure * FPS)
    zemin = arka_plan()
    cikti = f"{cikis}/{k['id']}.mp4"
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-i", mp3, "-af", "apad", "-t", f"{sure:.2f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", cikti],
        stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(kare_ciz(zemin, k, i / (n - 1)).tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit("ffmpeg hata verdi")
    with open(f"{cikis}/{k['id']}.txt", "w", encoding="utf-8") as f:
        f.write(aciklama(k))
    print("uretildi:", cikti, f"({sure:.1f} sn)")
    return cikti


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adet", type=int, default=1)
    ap.add_argument("--konu", default="")
    a = ap.parse_args()
    with open("konular.json", encoding="utf-8") as f:
        konular = json.load(f)
    if a.konu:
        secilen = [k for k in konular if k["id"] == a.konu]
    else:
        secilen = [k for k in konular if not os.path.exists(f"videolar/{k['id']}.mp4")][: a.adet]
    if not secilen:
        print("Uretilecek konu kalmadi: konular.json'a yeni konu ekle.")
        return
    for k in secilen:
        video_uret(k)


if __name__ == "__main__":
    main()
