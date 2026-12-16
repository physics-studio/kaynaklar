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

import sahne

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


OLCEK = 1.25 if "Caveat" in FONT_YOLU else 1.0


def font(boyut, kalin=True):
    f = ImageFont.truetype(FONT_YOLU, int(boyut * OLCEK))
    try:  # Caveat degisken fontu
        f.set_variation_by_axes([700 if kalin else 500])
    except Exception:
        pass
    return f


def yuk(f):
    a, d = f.getmetrics()
    return int((a + d) * 0.98)


def sigdir(metin, taban, kalin, maxsat, enaz, genislik=800):
    """Metin maxsat satira sigana kadar fontu kucultur."""
    b = taban
    f = font(b, kalin)
    while len(sar(metin, f, genislik)) > maxsat and b > enaz:
        b -= 4
        f = font(b, kalin)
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
    tb = 64
    f_e = font(int(tb * o))
    while f_e.getlength(etiket) > w - 100 and tb > 24:
        tb -= 2
        f_e = font(int(tb * o))
    d.text((x + 50, y + 44 * o), yazi_orani(etiket, a, a + ara, t), font=f_e, fill=renk)
    lb = 52
    f_l = font(int(lb * o), False)
    while max(f_l.getlength(s) for s in satirlar) > w - 100 and lb > 22:
        lb -= 2
        f_l = font(int(lb * o), False)
    yy = y + 44 * o + yuk(f_e) + 6 * o
    for i, s in enumerate(satirlar):
        d.text((x + 50, yy), yazi_orani(s, a + ara * (i + 1), a + ara * (i + 2), t), font=f_l, fill=INK)
        yy += yuk(f_l) + 2 * o
    bx, by, bw, bh = x + 50, y + h - 76 * o, w - 100, 32 * o
    d.rounded_rectangle((bx, by, bx + bw, by + bh), 17, fill=(224, 228, 238))
    dolu = max(0.0, min(1.0, (t - (b - 2 * ara)) / (2 * ara))) * bar
    if dolu > 0:
        d.rounded_rectangle((bx, by, bx + max(bh, bw * dolu), by + bh), 17, fill=renk)


def panel(img, d, x, y, pw, ph, kid, v, etiket, satirlar, bar, renk_, t, a, b, sure):
    """Hareketli sahne + altinda etiket, sayilar ve bar."""
    if t < a:
        return
    if TAHTA:
        d.rounded_rectangle((x, y, x + pw, y + ph), 22, fill=BOARD, outline=CH_BEYAZ, width=4)
        d.rounded_rectangle((x + 7, y + 7, x + pw - 7, y + ph - 7), 18, outline=(150, 180, 166), width=2)
    else:
        d.rounded_rectangle((x + 8, y + 8, x + pw + 8, y + ph + 8), 30, fill=(60, 60, 66))
        d.rounded_rectangle((x, y, x + pw, y + ph), 30, fill=(36, 38, 44))
        d.rounded_rectangle((x + 12, y + 12, x + pw - 12, y + ph - 12), 20, fill=(252, 252, 250))
    tb = 46
    f_e = font(tb)
    while f_e.getlength(etiket) > pw - 50 and tb > 22:
        tb -= 2
        f_e = font(tb)
    lb = 38
    f_l = font(lb, False)
    while max(f_l.getlength(s) for s in satirlar) > pw - 50 and lb > 20:
        lb -= 2
        f_l = font(lb, False)
    metin_h = yuk(f_e) + len(satirlar) * (yuk(f_l) + 2) + 30 + 34
    sh = max(180, ph - 24 - metin_h)
    lt = (t - a) * sure
    sc = sahne.sahne_ciz(kid, v, pw - 24, sh, max(0.0, lt), font)
    img.paste(sc, (x + 12, y + 12))
    ara = (b - a) / (len(satirlar) + 2)
    yy = y + 12 + sh + 6
    d.text((x + 26, yy), yazi_orani(etiket, a, a + ara, t), font=f_e, fill=renk_)
    yy += yuk(f_e)
    for i, s in enumerate(satirlar):
        d.text((x + 26, yy), yazi_orani(s, a + ara * (i + 1), a + ara * (i + 2), t), font=f_l, fill=(CH_BEYAZ if TAHTA else INK))
        yy += yuk(f_l) + 2
    bx, by, bw, bh = x + 26, y + ph - 44, pw - 52, 24
    d.rounded_rectangle((bx, by, bx + bw, by + bh), 12, fill=((50, 86, 74) if TAHTA else (224, 228, 238)))
    dolu = max(0.0, min(1.0, (t - (b - 2 * ara)) / (2 * ara))) * bar
    if dolu > 0:
        d.rounded_rectangle((bx, by, bx + max(bh, bw * dolu), by + bh), 12, fill=renk_)


def kare_ciz(zemin, k, t, pl, sure=15.0):
    """pl = [e0, e1, e2, e3]: konusma parcalarinin bitis oranlari."""
    e0, e1, e2, e3 = pl
    img = zemin.copy()
    d = ImageDraw.Draw(img)
    f_b = sigdir(k["baslik"], 86, True, 2, 56)
    baslik_satirlari = sar(k["baslik"], f_b, 800)
    y = 150
    toplam = " ".join(baslik_satirlari)
    kalan = len(yazi_orani(toplam, 0.01, e0 * 0.85, t))
    for s in baslik_satirlari:
        d.text((190, y), s[:max(0, kalan)], font=f_b, fill=INK)
        kalan -= len(s) + 1
        y += yuk(f_b)
    f_s = sigdir(k["soru"], 56, False, 2, 40)
    y += 10
    kalan = len(yazi_orani(k["soru"], e0 * 0.6, e0 + 0.02, t))
    for s in sar(k["soru"], f_s, 800):
        d.text((190, y), s[:max(0, kalan)], font=f_s, fill=RED)
        kalan -= len(s) + 1
        y += yuk(f_s)
    f_c = sigdir(k["sonuc"], 64, True, 3, 44)
    sonuc_satirlari = sar(k["sonuc"], f_c, 800)
    sonuc_h = len(sonuc_satirlari) * yuk(f_c) + 30
    ky = y + 24
    bos = 1700 - ky - sonuc_h - 30
    if k["id"] in sahne.SAHNELER:
        ph = int(min(1000, bos))
        pw = 395
        panel(img, d, 180, ky, pw, ph, k["id"], "a", k["a"]["etiket"], k["a"]["satirlar"], k["a"]["bar"], RED, t, e0, e1 - 0.01, sure)
        panel(img, d, 180 + pw + 30, ky, pw, ph, k["id"], "b", k["b"]["etiket"], k["b"]["satirlar"], k["b"]["bar"], INK, t, e1, e2 - 0.01, sure)
        kh = ph
        sy = ky + ph + 40
    else:
        kh = int(max(250, min(440, (bos - 40) / 2)))
        kart(d, 190, ky, 790, kh, k["a"]["etiket"], k["a"]["satirlar"], k["a"]["bar"], RED, t, e0, e1 - 0.01)
        kart(d, 190, ky + kh + 40, 790, kh, k["b"]["etiket"], k["b"]["satirlar"], k["b"]["bar"], INK, t, e1, e2 - 0.01)
        sy = ky + 2 * kh + 80
    kalan = len(yazi_orani(k["sonuc"], e2, e3 - 0.01, t))
    for s in sonuc_satirlari:
        d.text((190, sy), s[:max(0, kalan)], font=f_c, fill=RED)
        kalan -= len(s) + 1
        sy += yuk(f_c)
    if t > e3:
        zig_zag_alt_cizgi(d, 190, 980, sy + 2, RED, min(1.0, (t - e3) / 0.03))
    return img


SIN = os.environ.get("TEMA", "") == "sinematik"
if SIN:
    INK = (26, 36, 88)
    RED = (200, 88, 30)
    sahne.INK, sahne.RED = INK, RED
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
CREAM = (238, 230, 216)
SAYFA = (44, 410, 1036, 1790)  # defter sayfasi kutusu


def masa_aksesuar(img):
    """Masa gorseli yoksa: kupa ve gozluk cizer (2x ciziip kucultulur, golgeli)."""
    from PIL import ImageFilter
    S = 2
    kat = Image.new("RGBA", (W * S, 520 * S), (0, 0, 0, 0))
    gol = Image.new("L", kat.size, 0)
    d, g = ImageDraw.Draw(kat), ImageDraw.Draw(gol)
    cx, cy, r = 920 * S, 190 * S, 92 * S
    g.ellipse((cx - r + 14 * S, cy - r + 22 * S, cx + r + 14 * S, cy + r + 22 * S), fill=210)
    g.rounded_rectangle((cx + r - 10 * S, cy - 40 * S, cx + r + 70 * S, cy + 40 * S), 30 * S, fill=210)
    d.rounded_rectangle((cx + r - 14 * S, cy - 42 * S, cx + r + 62 * S, cy + 42 * S), 30 * S, outline=(26, 40, 90), width=18 * S)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(24, 40, 92))
    d.ellipse((cx - r + 12 * S, cy - r + 12 * S, cx + r - 12 * S, cy + r - 12 * S), fill=(40, 62, 124))
    d.ellipse((cx - r + 26 * S, cy - r + 26 * S, cx + r - 26 * S, cy + r - 26 * S), fill=(34, 20, 14))
    d.ellipse((cx - 58 * S, cy - 70 * S, cx + 10 * S, cy - 36 * S), fill=(86, 52, 34))
    # gozluk
    for gx in (640, 760):
        d.ellipse(((gx - 46) * S, 60 * S, (gx + 46) * S, 152 * S), outline=(190, 150, 90), width=5 * S)
    d.arc((694 * S, 84 * S, 706 * S, 100 * S), 180, 360, fill=(190, 150, 90), width=4 * S)
    d.line([(806 * S, 100 * S), (860 * S, 70 * S)], fill=(190, 150, 90), width=5 * S)
    kat = kat.resize((W, 520), Image.LANCZOS)
    gol = gol.resize((W, 520), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14))
    img.paste((0, 0, 0), (0, 0), gol.point(lambda v: v * 170 // 255))
    img.paste(kat, (0, 0), kat)


def arka_plan_sin():
    from PIL import ImageFilter
    if os.path.exists("arkaplan_masa.png"):
        img = Image.open("arkaplan_masa.png").convert("RGB")
        # 9:16 kirp + boyutlandir
        oran = img.width / img.height
        if oran > W / H:
            nw = int(img.height * W / H)
            img = img.crop(((img.width - nw) // 2, 0, (img.width - nw) // 2 + nw, img.height))
        else:
            nh = int(img.width * H / W)
            img = img.crop((0, 0, img.width, nh))
        img = img.resize((W, H), Image.LANCZOS)
    else:  # yedek: duz koyu masa
        img = Image.new("RGB", (W, H), (30, 30, 34))
        d = ImageDraw.Draw(img)
        for i in range(0, H, 6):
            ton = 4 if (i // 6) % 2 else 0
            d.line([(0, i), (W, i)], fill=(30 + ton, 30 + ton, 34 + ton), width=3)
    yedek_masa = not os.path.exists("arkaplan_masa.png")
    # vinyet + sicak isik
    maske = Image.new("L", (W, H), 0)
    ImageDraw.Draw(maske).ellipse((-200, 200, W + 200, H - 100), fill=255)
    maske = maske.filter(ImageFilter.GaussianBlur(220))
    koyu = Image.new("RGB", (W, H), (8, 8, 10))
    img = Image.composite(img, koyu, maske.point(lambda v: 70 + v * 185 // 255))
    if yedek_masa:
        masa_aksesuar(img)
    # sayfa golgesi + sayfa
    x0, y0, x1, y1 = SAYFA
    gol = Image.new("L", (W, H), 0)
    ImageDraw.Draw(gol).rounded_rectangle((x0 + 12, y0 + 24, x1 + 12, y1 + 24), 18, fill=200)
    gol = gol.filter(ImageFilter.GaussianBlur(26))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, gol.point(lambda v: v * 190 // 255))
    sayfa = Image.new("RGB", (x1 - x0, y1 - y0), CREAM)
    sd = ImageDraw.Draw(sayfa)
    for yy in range(70, y1 - y0 - 40, 64):
        sd.line([(28, yy), (x1 - x0 - 28, yy)], fill=(206, 200, 190), width=2)
    # kenar golgesi (cilt/ortusme hissi)
    kenar = Image.new("L", sayfa.size, 0)
    ImageDraw.Draw(kenar).rectangle((0, 0, 70, sayfa.height), fill=60)
    kenar = kenar.filter(ImageFilter.GaussianBlur(40))
    sayfa = Image.composite(Image.new("RGB", sayfa.size, (150, 138, 120)), sayfa, kenar)
    m = Image.new("L", sayfa.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, sayfa.width - 1, sayfa.height - 1), 16, fill=255)
    img.paste(sayfa, (x0, y0), m)
    d = ImageDraw.Draw(img)
    # ust marka
    f1 = ImageFont.truetype(SANS, 30)
    x = 96
    for ch in "P H Y S I C S   S T U D I O":
        d.text((x, 96), ch, font=f1, fill=(214, 120, 60))
        x += d.textlength(ch, font=f1) + 2
    d.line([(96, 150), (330, 150)], fill=(214, 120, 60), width=3)
    return img


def sin_baslik(img, d, k, t, e0):
    """Ustteki koyu alanda buyuk serif baslik (yazilarak belirir)."""
    boyut = 84
    while boyut > 52:
        f = ImageFont.truetype(SERIF_B, boyut)
        satirlar = textwrap.wrap(k["baslik"], width=max(8, int(700 / (boyut * 0.62))))
        if len(satirlar) <= 2 and all(d.textlength(s, font=f) <= 710 for s in satirlar):
            break
        boyut -= 4
    f = ImageFont.truetype(SERIF_B, boyut)
    toplam = " ".join(satirlar)
    kalan = len(yazi_orani(toplam, 0.01, e0 * 0.85, t))
    y = 180
    for s in satirlar:
        d.text((96, y), s[:max(0, kalan)], font=f, fill=CREAM)
        kalan -= len(s) + 1
        y += int(boyut * 1.2)


def kalem_ciz(d, x, y):
    """Dolma kalem ucu (x, y) noktasinda; yazarken metni takip eder."""
    import math
    a = math.radians(-20)
    ux, uy = math.cos(a), math.sin(a)
    def nk(u): return (x + ux * u, y + uy * u)
    d.line([nk(0), nk(26)], fill=(120, 100, 60), width=7)
    d.line([nk(26), nk(190)], fill=(20, 20, 24), width=20)
    d.line([nk(70), nk(82)], fill=(214, 120, 60), width=21)
    d.line([nk(190), nk(205)], fill=(190, 150, 90), width=22)


def kare_ciz_sin(zemin, k, t, pl, sure=15.0):
    e0, e1, e2, e3 = pl
    kalem = None
    img = zemin.copy()
    d = ImageDraw.Draw(img)
    sin_baslik(img, d, k, t, e0)
    x0, y0, x1, y1 = SAYFA
    gx, gw = x0 + 36, (x1 - x0) - 72
    f_s = sigdir(k["soru"], 56, False, 2, 40, gw)
    y = y0 + 30
    kalan = len(yazi_orani(k["soru"], e0 * 0.6, e0 + 0.02, t))
    for s in sar(k["soru"], f_s, gw):
        d.text((gx, y), s[:max(0, kalan)], font=f_s, fill=RED)
        if 0 < kalan < len(s):
            kalem = (gx + d.textlength(s[:kalan], font=f_s) + 4, y + yuk(f_s) * 0.75)
        kalan -= len(s) + 1
        y += yuk(f_s)
    f_c = sigdir(k["sonuc"], 60, True, 3, 42, gw)
    sonuc_satirlari = sar(k["sonuc"], f_c, gw)
    sonuc_h = len(sonuc_satirlari) * yuk(f_c) + 24
    ky = y + 16
    bos = y1 - 36 - ky - sonuc_h - 24
    ph = int(min(1000, bos))
    pw = (gw - 24) // 2
    panel(img, d, gx, ky, pw, ph, k["id"], "a", k["a"]["etiket"], k["a"]["satirlar"], k["a"]["bar"], RED, t, e0, e1 - 0.01, sure)
    panel(img, d, gx + pw + 24, ky, pw, ph, k["id"], "b", k["b"]["etiket"], k["b"]["satirlar"], k["b"]["bar"], INK, t, e1, e2 - 0.01, sure)
    sy = ky + ph + 24
    kalan = len(yazi_orani(k["sonuc"], e2, e3 - 0.01, t))
    for s in sonuc_satirlari:
        d.text((gx, sy), s[:max(0, kalan)], font=f_c, fill=RED)
        if 0 < kalan < len(s):
            kalem = (gx + d.textlength(s[:kalan], font=f_c) + 4, sy + yuk(f_c) * 0.75)
        kalan -= len(s) + 1
        sy += yuk(f_c)
    if t > e3:
        zig_zag_alt_cizgi(d, gx, x1 - 40, sy + 2, RED, min(1.0, (t - e3) / 0.03))
    if kalem:
        kalem_ciz(d, *kalem)
    # alt cubuk: konu etiketi + ilerleme + sure
    fa = ImageFont.truetype(SANS, 30)
    d.text((96, 1812), "@physics.studio0", font=fa, fill=(200, 192, 180))
    by = 1876
    d.line([(96, by), (984, by)], fill=(90, 86, 84), width=5)
    xx = 96 + (984 - 96) * t
    d.line([(96, by), (xx, by)], fill=(214, 120, 60), width=5)
    d.ellipse((xx - 11, by - 11, xx + 11, by + 11), fill=(240, 232, 220))
    zs = f"{int(t * sure) // 60:02d}:{int(t * sure) % 60:02d} / {int(sure) // 60:02d}:{int(sure) % 60:02d}"
    d.text((984 - d.textlength(zs, font=fa), 1812), zs, font=fa, fill=(200, 192, 180))
    return img


NEWTON = os.environ.get("TEMA", "") in ("newton", "tahta")
TAHTA = os.environ.get("TEMA", "") == "tahta"
BOARD = (30, 62, 52)
CH_BEYAZ = (242, 242, 234)
CH_SARI = (250, 226, 120)
CH_PEMBE = (250, 150, 150)
CH_MAVI = (140, 198, 250)
if TAHTA:
    INK, RED = CH_MAVI, CH_PEMBE
    sahne.tema_ayarla(BOARD, (40, 76, 64), (226, 226, 216), CH_MAVI, CH_PEMBE)


def arka_plan_tahta():
    """Okul tahtasi: yesil tahta, tebesir tozu, tahta cerceve, alt rafta tebesir."""
    import random
    from PIL import ImageFilter
    rnd = random.Random(7)
    img = Image.new("RGB", (W, H), (96, 62, 38))  # cerceve
    d = ImageDraw.Draw(img)
    for y in range(0, H, 10):  # cerceve damari
        d.line([(0, y), (W, y)], fill=(90 + (y // 10) % 3 * 5, 58, 34), width=2)
    tahta = Image.new("RGB", (W - 70, 1790 - 40), BOARD)
    td = ImageDraw.Draw(tahta)
    toz = Image.new("L", tahta.size, 0)
    zd = ImageDraw.Draw(toz)
    for _ in range(26):  # silinmis tebesir izleri
        x, y = rnd.randint(0, tahta.width), rnd.randint(0, tahta.height)
        zd.ellipse((x - rnd.randint(60, 220), y - rnd.randint(20, 60), x + rnd.randint(60, 220), y + rnd.randint(20, 60)), fill=rnd.randint(8, 22))
    toz = toz.filter(ImageFilter.GaussianBlur(34))
    tahta = Image.composite(Image.new("RGB", tahta.size, (120, 150, 136)), tahta, toz)
    img.paste(tahta, (35, 40))
    d = ImageDraw.Draw(img)
    d.rectangle((35, 40, W - 35, 1790), outline=(70, 44, 26), width=6)
    # alt raf
    d.rectangle((0, 1790, W, H), fill=(120, 80, 48))
    d.rectangle((0, 1790, W, 1812), fill=(150, 104, 66))
    for tx, tw, col in ((130, 70, CH_BEYAZ), (220, 56, CH_SARI), (300, 64, CH_PEMBE)):
        d.rounded_rectangle((tx, 1768, tx + tw, 1790), 6, fill=col)
    d.rounded_rectangle((420, 1764, 540, 1790), 6, fill=(60, 60, 66))  # silgi
    d.rounded_rectangle((420, 1764, 540, 1776), 6, fill=(200, 190, 120))
    d.text((120, 1826), "@physics.studio0", font=font(46, False), fill=CH_BEYAZ)
    return img


def kare_ciz_newton(zemin, k, t, pl, sure, agiz):
    """Defter veya tahta + sag altta konusan Newton karikaturu."""
    import newton
    e0, e1, e2, e3 = pl
    img = zemin.copy()
    d = ImageDraw.Draw(img)
    mx = 110 if TAHTA else 190
    px = 110 if TAHTA else 180
    pw = 410 if TAHTA else 395
    gen = 860 if TAHTA else 800
    rwid = 470 if TAHTA else 430
    c_b = CH_BEYAZ if TAHTA else INK
    c_s = CH_SARI if TAHTA else RED
    f_b = sigdir(k["baslik"], 86, True, 2, 56, gen)
    y = 110 if TAHTA else 150
    satir_b = sar(k["baslik"], f_b, gen)
    kalan = len(yazi_orani(" ".join(satir_b), 0.01, e0 * 0.85, t))
    for s in satir_b:
        d.text((mx, y), s[:max(0, kalan)], font=f_b, fill=c_b)
        kalan -= len(s) + 1
        y += yuk(f_b)
    f_s = sigdir(k["soru"], 52, False, 2, 38, gen)
    y += 6
    kalan = len(yazi_orani(k["soru"], e0 * 0.6, e0 + 0.02, t))
    for s in sar(k["soru"], f_s, gen):
        d.text((mx, y), s[:max(0, kalan)], font=f_s, fill=c_s)
        kalan -= len(s) + 1
        y += yuk(f_s)
    ky = y + 20
    ph = int(min(900, 1385 - ky))
    panel(img, d, px, ky, pw, ph, k["id"], "a", k["a"]["etiket"], k["a"]["satirlar"], k["a"]["bar"], RED, t, e0, e1 - 0.01, sure)
    panel(img, d, px + pw + 30, ky, pw, ph, k["id"], "b", k["b"]["etiket"], k["b"]["satirlar"], k["b"]["bar"], INK, t, e1, e2 - 0.01, sure)
    f_c = sigdir(k["sonuc"], 50, True, 6, 32, rwid)
    sy = ky + ph + 40
    kalan = len(yazi_orani(k["sonuc"], e2, e3 - 0.01, t))
    for s in sar(k["sonuc"], f_c, rwid):
        d.text((mx, sy), s[:max(0, kalan)], font=f_c, fill=c_s)
        kalan -= len(s) + 1
        sy += yuk(f_c)
    newton.newton_koy(img, 640, 1395, agiz, t, 0.98, giris=min(1.0, t / 0.04))
    return img


def ses_enerji(mp3, n):
    """Ses dosyasindan kare basina 0..1 agiz acikligi."""
    import array, math
    ham = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", "24000", "-"],
                         capture_output=True).stdout
    a = array.array("h")
    a.frombytes(ham[: len(ham) // 2 * 2])
    spk = 24000 // FPS
    rms = []
    for i in range(n):
        blok = a[i * spk:(i + 1) * spk]
        rms.append(math.sqrt(sum(x * x for x in blok) / len(blok)) if len(blok) else 0.0)
    ref = sorted(rms)[int(0.9 * (len(rms) - 1))] or 1.0
    ham_e = [min(1.0, r / ref) for r in rms]
    out = []
    for i in range(n):
        w = ham_e[max(0, i - 1):i + 2]
        out.append(sum(w) / len(w))
    return out


def parcalar(k):
    return [k["baslik"], k["a"]["say"], k["b"]["say"], k["sonuc"]]


_SON_CAGRI = 0.0


def gemini_ses(metin, yol):
    """Gemini TTS (GEMINI_API_KEY ortam degiskeni). Basarisizsa istisna firlatir."""
    import base64, json, time, urllib.request, urllib.error, wave
    anahtar = os.environ.get("GEMINI_API_KEY", "").strip()
    if not anahtar:
        raise RuntimeError("GEMINI_API_KEY yok")
    ses = (os.environ.get("GEMINI_SES") or "Puck")
    model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash-preview-tts")
    istem = ("Genç, samimi ve enerjik bir Türk fizik öğretmeni gibi, doğal bir konuşma "
             "tonuyla, robotik olmadan oku: " + metin)
    govde = json.dumps({
        "contents": [{"parts": [{"text": istem}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": ses}}}}}).encode()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    son = None
    global _SON_CAGRI
    bekle = 22 - (time.time() - _SON_CAGRI)
    if bekle > 0:
        time.sleep(bekle)
    for deneme in range(5):
        try:
            _SON_CAGRI = time.time()
            r = urllib.request.Request(url, data=govde, headers={
                "Content-Type": "application/json", "x-goog-api-key": anahtar})
            with urllib.request.urlopen(r, timeout=120) as f:
                veri = json.load(f)
            b64 = veri["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
            pcm = base64.b64decode(b64)
            wav = yol + ".wav"
            with wave.open(wav, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", "atempo=1.12",
                            "-ar", "24000", "-ac", "1", yol], check=True)
            return
        except urllib.error.HTTPError as e:
            son = f"HTTP {e.code}"
            time.sleep(30 if e.code == 429 else 4)
        except Exception as e:
            son = type(e).__name__
            time.sleep(4)
    raise RuntimeError("Gemini ses basarisiz: " + str(son))


async def ses_uret(metin, yol, ses="tr-TR-AhmetNeural"):
    import edge_tts
    await edge_tts.Communicate(metin, ses, rate="+15%").save(yol)


def piper_ses(metin, yol):
    """Piper (ucretsiz, internetsiz calisan Turkce TTS). Model: piper_modeller/<ad>.onnx"""
    ad = os.environ.get("PIPER_SES") or "tr_TR-fettah-medium"
    model = f"piper_modeller/{ad}.onnx"
    if not os.path.exists(model):
        raise RuntimeError("piper modeli yok: " + model)
    wav = yol + ".wav"
    subprocess.run(["piper", "--model", model, "--output_file", wav], input=metin.encode(), check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", "atempo=1.08",
                    "-ar", "24000", "-ac", "1", yol], check=True)


KAYNAK = []


def ses_olustur(metin, yol, sadece_edge=False):
    motor = os.environ.get("SES_MOTORU", "")
    if not sadece_edge and motor == "piper":
        try:
            piper_ses(metin, yol)
            print("ses: piper")
            KAYNAK.append("p")
            return
        except Exception as e:
            print("piper olmadi, edge-tts'e donuluyor:", e)
    elif not sadece_edge and motor != "edge" and os.environ.get("GEMINI_API_KEY", "").strip():
        try:
            gemini_ses(metin, yol)
            print("ses: gemini")
            KAYNAK.append("g")
            return
        except Exception as e:
            print("gemini olmadi, edge-tts'e donuluyor:", e)
    asyncio.run(ses_uret(metin, yol))
    print("ses: edge-tts")
    KAYNAK.append("e")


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
    PAD, SON = 0.2, 1.2
    sureler, dosyalar = [], []
    for i, metin in enumerate(parcalar(k)):
        yol = f"{gecici}/p{i}.mp3"
        if os.environ.get("SESSIZ") == "1":
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                            "-t", os.environ.get("SESSIZ_SN", "5.5"), yol], check=True)
        else:
            for deneme in range(3):
                try:
                    ses_olustur(metin, yol)
                    break
                except Exception as e:
                    print("ses hatasi, tekrar:", e)
                    if deneme == 2:
                        raise
        sureler.append(sure_olc(yol) + PAD)
        dosyalar.append(yol)
    if len(set(KAYNAK)) > 1:  # karisik ses olmasin: hepsini tek sesle yeniden
        print("karisik ses, hepsi edge-tts ile yeniden uretiliyor")
        sureler = []
        for i, metin in enumerate(parcalar(k)):
            ses_olustur(metin, dosyalar[i], sadece_edge=True)
            sureler.append(sure_olc(dosyalar[i]) + PAD)
    KAYNAK.clear()
    girdiler, filtre = [], ""
    for i, yol in enumerate(dosyalar):
        girdiler += ["-i", yol]
        filtre += f"[{i}:a]aresample=24000,apad=pad_dur={PAD}[a{i}];"
    filtre += "".join(f"[a{i}]" for i in range(len(dosyalar))) + f"concat=n={len(dosyalar)}:v=0:a=1,apad=pad_dur={SON}[out]"
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + girdiler + ["-filter_complex", filtre, "-map", "[out]", mp3], check=True)
    sure = sum(sureler) + SON
    cum, pl = 0.0, []
    for x in sureler:
        cum += x
        pl.append(cum / sure)
    n = int(sure * FPS)
    zemin = arka_plan_tahta() if TAHTA else (arka_plan_sin() if SIN else arka_plan())
    ciz = kare_ciz_sin if SIN else kare_ciz
    env = None
    if NEWTON:
        env = ses_enerji(mp3, n)
        if os.environ.get("SESSIZ") == "1":
            import math as _m
            env = [abs(_m.sin(i * 0.5)) for i in range(n)]
    ek = os.environ.get("VIDEO_EK", "")
    cikti = f"{cikis}/{k['id']}{ek}.mp4"
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-i", mp3, "-t", f"{sure:.2f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", cikti],
        stdin=subprocess.PIPE)
    for i in range(n):
        kare = kare_ciz_newton(zemin, k, i / (n - 1), pl, sure, env[i]) if NEWTON else ciz(zemin, k, i / (n - 1), pl, sure)
        if SIN:  # yavas kamera yakinlasmasi
            z = 1 + 0.04 * i / (n - 1)
            cw, ch = W / z, H / z
            kare = kare.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        ff.stdin.write(kare.tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit("ffmpeg hata verdi")
    with open(f"{cikis}/{k['id']}{ek}.txt", "w", encoding="utf-8") as f:
        f.write(aciklama(k))
    print("uretildi:", cikti, f"({sure:.1f} sn)")
    return cikti


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adet", type=int, default=1)
    ap.add_argument("--konu", default="")
    ap.add_argument("--yeniden", action="store_true", help="var olan videolari da yeniden uret")
    a = ap.parse_args()
    with open("konular.json", encoding="utf-8") as f:
        konular = json.load(f)
    if a.konu:
        secilen = [k for k in konular if k["id"] == a.konu]
    else:
        secilen = [k for k in konular if a.yeniden or not os.path.exists(f"videolar/{k['id']}.mp4")][: a.adet]
    if not secilen:
        print("Uretilecek konu kalmadi: konular.json'a yeni konu ekle.")
        return
    for k in secilen:
        video_uret(k)


if __name__ == "__main__":
    main()
