"""Her konu icin hareketli cizimler. 2x buyuk tuvale cizilir, sonra kuculturek puruzsuzlestirilir.

Her fonksiyon: sahne_<id>(d, W, H, v, lt)
  d: ImageDraw, W/H: tuval boyutu (px), v: "a" (kirmizi) veya "b" (mavi), lt: kartin gorunmesinden beri saniye.
"""
import math
from PIL import Image, ImageDraw

INK = (33, 52, 160)
RED = (196, 48, 40)
GRAY = (90, 90, 100)
BG = (252, 252, 250)
GRID = (230, 235, 244)


def tema_ayarla(bg, grid, gray, ink, red):
    global BG, GRID, GRAY, INK, RED
    BG, GRID, GRAY, INK, RED = bg, grid, gray, ink, red

SKIN = (60, 60, 70)
WOOD = (176, 128, 80)


def renk(v):
    return RED if v == "a" else INK


def ok(d, x0, y0, x1, y1, col, w):
    """(x0,y0)'dan (x1,y1)'e ok."""
    d.line([(x0, y0), (x1, y1)], fill=col, width=int(w))
    ang = math.atan2(y1 - y0, x1 - x0)
    L = w * 3.2
    for s in (-0.5, 0.5):
        d.line([(x1, y1), (x1 - L * math.cos(ang + s), y1 - L * math.sin(ang + s))], fill=col, width=int(w))


def yazi(d, xy, metin, f, col):
    d.text(xy, metin, font=f, fill=col, anchor="mm")


def sahne_salincak(d, W, H, v, lt, f):
    col = renk(v)
    px, py = W / 2, H * 0.08
    L = min(H * 0.62, W * 0.62)
    T = 1.7  # gorsel periyot, iki cocukta da ayni
    th = 0.5 * math.cos(2 * math.pi * lt / T)
    bx, by = px + L * math.sin(th), py + L * math.cos(th)
    r = W * (0.10 if v == "a" else 0.155)
    d.line([(W * 0.2, py), (W * 0.8, py)], fill=GRAY, width=int(W * 0.03))
    d.line([(px, py), (bx, by)], fill=GRAY, width=int(W * 0.012))
    d.ellipse((bx - r, by - r, bx + r, by + r), fill=col)
    yazi(d, (bx, by), "30" if v == "a" else "60", f, (255, 255, 255))
    # sabit uzunluk isareti
    d.line([(W * 0.9, py), (W * 0.9, py + L)], fill=GRAY, width=int(W * 0.008))
    yazi(d, (W * 0.9, py + L + H * 0.05), "2 m", f, GRAY)


def sahne_kapi(d, W, H, v, lt, f):
    col = renk(v)
    lt = lt % 4.0
    p = min(1.0, lt / 2.4)
    al = math.radians(55) * (1 - (1 - p) ** 2)
    hx, hy = W * 0.12, H * 0.62
    Ld = W * 0.78
    ux, uy = math.cos(al), -math.sin(al)
    ex, ey = hx + Ld * ux, hy + Ld * uy
    d.line([(0, hy + H * 0.03), (W, hy + H * 0.03)], fill=GRAY, width=int(W * 0.008))  # duvar
    d.line([(hx, hy), (ex, ey)], fill=WOOD, width=int(W * 0.045))
    d.ellipse((hx - W * 0.035, hy - W * 0.035, hx + W * 0.035, hy + W * 0.035), fill=GRAY)
    fr = 0.33 if v == "a" else 1.0
    pxx, pyy = hx + Ld * fr * ux, hy + Ld * fr * uy
    nx, ny = -math.sin(al), -math.cos(al)
    uz = H * (0.36 if v == "a" else 0.12)
    ok(d, pxx - nx * uz, pyy - ny * uz, pxx, pyy, col, W * 0.018)
    yazi(d, (pxx - nx * (uz + H * 0.05) , pyy - ny * (uz + H * 0.05) + H * 0.02), "60 N" if v == "a" else "20 N", f, col)


def sahne_kumsal(d, W, H, v, lt, f):
    col = renk(v)
    lt = lt % 4.0
    p = min(1.0, lt / 2.6)
    # kap
    bx0, bx1, by0, by1 = W * 0.08, W * 0.56, H * 0.38, H * 0.78
    dolgu = (150, 200, 240) if v == "a" else (226, 196, 130)
    d.rectangle((bx0, by0, bx1, by1), fill=dolgu, outline=GRAY, width=int(W * 0.012))
    yazi(d, ((bx0 + bx1) / 2, (by0 + by1) / 2), "SU" if v == "a" else "KUM", f, GRAY)
    # isi oklari
    for i in range(3):
        x = bx0 + (bx1 - bx0) * (0.2 + 0.3 * i)
        dy = H * 0.03 * math.sin(lt * 6 + i)
        ok(d, x, H * 0.95 + dy, x, H * 0.82 + dy, (230, 120, 30), W * 0.014)
    # termometre
    tx, ty0, ty1 = W * 0.74, H * 0.1, H * 0.78
    tw = W * 0.07
    d.rounded_rectangle((tx - tw, ty0, tx + tw, ty1), int(tw), fill=(236, 236, 240), outline=GRAY, width=int(W * 0.01))
    d.ellipse((tx - tw * 1.6, ty1 - tw * 0.9, tx + tw * 1.6, ty1 + tw * 2.2), fill=RED)
    son = 0.14 if v == "a" else 0.70
    h = (ty1 - ty0 - tw) * son * (1 - (1 - p) ** 2)
    d.rounded_rectangle((tx - tw * 0.5, ty1 - h, tx + tw * 0.5, ty1), int(tw * 0.5), fill=RED)
    yazi(d, (W * 0.32, H * 0.2), "+1 °C" if v == "a" else "+5 °C", f, col)


def stickman(d, cx, fy, u, bend, col, kol_yukari=0.0):
    w = max(4, int(u * 0.28))
    hip_y = fy - 2.2 * u * (1 - 0.30 * bend)
    kneex = cx + 0.9 * u * bend
    kney = (fy + hip_y) / 2
    d.line([(cx - 0.35 * u, fy), (kneex - 0.2 * u, kney), (cx, hip_y)], fill=col, width=w)
    d.line([(cx + 0.35 * u, fy), (kneex + 0.2 * u, kney), (cx, hip_y)], fill=col, width=w)
    sh_y = hip_y - 1.5 * u
    d.line([(cx, hip_y), (cx, sh_y)], fill=col, width=w)
    ay = sh_y + (0.9 - 1.8 * kol_yukari) * u
    d.line([(cx, sh_y + 0.2 * u), (cx - 1.1 * u, ay)], fill=col, width=w)
    d.line([(cx, sh_y + 0.2 * u), (cx + 1.1 * u, ay)], fill=col, width=w)
    d.ellipse((cx - 0.55 * u, sh_y - 1.3 * u, cx + 0.55 * u, sh_y - 0.2 * u), outline=col, width=w)


def sahne_diz(d, W, H, v, lt, f):
    col = renk(v)
    lt = lt % 4.2
    gy = H * 0.86
    d.line([(W * 0.05, gy), (W * 0.95, gy)], fill=GRAY, width=int(W * 0.015))
    u = H * 0.105
    cx = W * 0.40
    dusme = 0.9
    if lt < dusme:
        k = lt / dusme
        fy = gy - H * 0.45 * (1 - k * k)
        bend = 0.0
    else:
        fy = gy
        s = lt - dusme
        if v == "b":
            bend = math.sin(min(1.0, s / 0.5) * math.pi / 2) if s < 1.6 else max(0.0, 1 - (s - 1.6) / 0.8)
        else:
            bend = 0.0
    stickman(d, cx, fy - 0.0, u, bend, SKIN)
    if lt >= dusme + 0.1:
        k = min(1.0, (lt - dusme - 0.1) / 0.5)
        uz = H * (0.46 if v == "a" else 0.12) * k
        ok(d, W * 0.74, gy, W * 0.74, gy - max(uz, 4), col, W * 0.02)
        yazi(d, (W * 0.74, gy - uz - H * 0.05), "3000 N" if v == "a" else "750 N", f, col)
    yazi(d, (W * 0.40, H * 0.07), "0,1 s" if v == "a" else "0,4 s", f, col)


def sahne_ses_suda(d, W, H, v, lt, f):
    col = renk(v)
    lt = lt % 4.0
    sx, sy_ = W * 0.12, H * 0.5
    ex = W * 0.86
    dist = ex - sx
    Treach = 3.0 if v == "a" else 3.0 * 0.227
    hiz = dist / Treach
    if v == "b":
        d.rectangle((0, 0, W, H), fill=(214, 232, 250))
    # hoparlor
    d.rectangle((sx - W * 0.05, sy_ - H * 0.05, sx, sy_ + H * 0.05), fill=GRAY)
    d.polygon([(sx, sy_ - H * 0.05), (sx + W * 0.07, sy_ - H * 0.1), (sx + W * 0.07, sy_ + H * 0.1), (sx, sy_ + H * 0.05)], fill=GRAY)
    aralik = 0.30 if v == "a" else 0.07
    for k in range(int(lt / aralik) + 1):
        tk = k * aralik
        if lt < tk:
            continue
        r = (lt - tk) * hiz + W * 0.07
        if r > dist * 1.0 + W * 0.07:
            continue
        d.arc((sx - r, sy_ - r, sx + r, sy_ + r), -50, 50, fill=col, width=int(W * 0.012))
    vardi = lt >= Treach
    kulak = (255, 220, 90) if vardi else (255, 255, 255)
    d.ellipse((ex - W * 0.07, sy_ - H * 0.1, ex + W * 0.07, sy_ + H * 0.1), fill=kulak, outline=GRAY, width=int(W * 0.012))
    yazi(d, (ex, sy_), "kulak", f, GRAY)
    yazi(d, (W * 0.5, H * 0.16), "340 m/s" if v == "a" else "1500 m/s", f, col)
    yazi(d, (W * 0.5, H * 0.88), "1 km", f, GRAY)


def sahne_rampa(d, W, H, v, lt, f):
    col = renk(v)
    lt = lt % 4.2
    p = min(1.0, lt / 2.8)
    gy = H * 0.84
    h = H * 0.42
    d.line([(W * 0.03, gy), (W * 0.97, gy)], fill=GRAY, width=int(W * 0.012))
    bw = W * 0.13
    if v == "a":
        x = W * 0.45
        y = gy - bw - h * p
        d.line([(x + bw / 2, gy - h - bw), (x + bw / 2, y)], fill=GRAY, width=int(W * 0.008))  # ip
        d.rectangle((x, y, x + bw, y + bw), fill=WOOD, outline=GRAY, width=int(W * 0.01))
        ok(d, x + bw + W * 0.06, y + bw, x + bw + W * 0.06, y - H * 0.02, col, W * 0.018)
        yazi(d, (W * 0.78, y + bw * 0.6), "600 N", f, col)
        d.line([(W * 0.12, gy), (W * 0.12, gy - h)], fill=GRAY, width=int(W * 0.008))
        yazi(d, (W * 0.12, gy - h - H * 0.05), "2 m", f, GRAY)
    else:
        x0, x1 = W * 0.12, W * 0.88
        d.polygon([(x0, gy), (x1, gy), (x1, gy - h)], fill=(228, 226, 236), outline=GRAY)
        d.line([(x0, gy), (x1, gy - h)], fill=GRAY, width=int(W * 0.012))
        ang = math.atan2(-h, x1 - x0)
        t = 0.08 + 0.78 * p
        cx, cy = x0 + (x1 - x0) * t, gy - h * t
        nx, ny = math.sin(ang), -math.cos(ang)  # yuzeye dik (yukari)
        # kutu: egimli dikdortgen
        ux, uy = math.cos(ang), math.sin(ang)
        vx, vy = uy, -ux
        if vy > 0:
            vx, vy = -vx, -vy
        poly = [(cx, cy), (cx + bw * ux, cy + bw * uy), (cx + bw * ux + bw * vx, cy + bw * uy + bw * vy), (cx + bw * vx, cy + bw * vy)]
        d.polygon(poly, fill=WOOD, outline=GRAY)
        mx, my = cx + bw * 0.5 * (ux + vx), cy + bw * 0.5 * (uy + vy)
        ok(d, mx, my, mx + W * 0.2 * ux, my + W * 0.2 * uy, col, W * 0.014)
        yazi(d, (W * 0.3, gy - H * 0.04 - 0), "6 m", f, GRAY)
        yazi(d, (mx + W * 0.1 * ux + vx * W * 0.12, my + W * 0.1 * uy + vy * W * 0.12 - H * 0.02), "200 N", f, col)


def pil(d, x, y, r, parlak):
    glow = (255, 244, 196) if parlak < 0.5 else (255, 226, 96)
    d.ellipse((x - r * (1.5 if parlak < 0.5 else 2.3), y - r * (1.5 if parlak < 0.5 else 2.3),
               x + r * (1.5 if parlak < 0.5 else 2.3), y + r * (1.5 if parlak < 0.5 else 2.3)), fill=glow)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 240, 120), outline=GRAY, width=4)
    d.line([(x - r * 0.6, y - r * 0.6), (x + r * 0.6, y + r * 0.6)], fill=GRAY, width=4)
    d.line([(x - r * 0.6, y + r * 0.6), (x + r * 0.6, y - r * 0.6)], fill=GRAY, width=4)


def pil_batarya(d, x, y, H):
    d.line([(x - H * 0.06, y - H * 0.03), (x + H * 0.06, y - H * 0.03)], fill=GRAY, width=8)
    d.line([(x - H * 0.03, y + H * 0.03), (x + H * 0.03, y + H * 0.03)], fill=GRAY, width=8)


def sahne_ampul(d, W, H, v, lt, f):
    col = renk(v)
    lw = 8
    x0, x1, y0, y1 = W * 0.1, W * 0.9, H * 0.28, H * 0.78
    nab = 0.1 * math.sin(lt * 5)
    if v == "a":  # seri
        d.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], fill=GRAY, width=lw)
        d.rectangle((x0 - 30, (y0 + y1) / 2 - 36, x0 + 30, (y0 + y1) / 2 + 36), fill=BG)
        pil_batarya(d, x0, (y0 + y1) / 2, H)
        yazi(d, (x0 + 70, (y0 + y1) / 2), "12 V", f, GRAY)
        pil(d, W * 0.38, y0, W * 0.07, 0.2 + nab * 0.1)
        pil(d, W * 0.68, y0, W * 0.07, 0.2 + nab * 0.1)
        yazi(d, (W * 0.5, H * 0.1), "loş", f, col)
    else:  # paralel
        d.line([(x0, y0), (x1, y0)], fill=GRAY, width=lw)
        d.line([(x0, y1), (x1, y1)], fill=GRAY, width=lw)
        d.line([(x0, y0), (x0, y1)], fill=GRAY, width=lw)
        d.rectangle((x0 - 30, (y0 + y1) / 2 - 36, x0 + 30, (y0 + y1) / 2 + 36), fill=BG)
        pil_batarya(d, x0, (y0 + y1) / 2, H)
        yazi(d, (x0 + 70, (y0 + y1) / 2 - 0), "12 V", f, GRAY)
        for bx in (W * 0.45, W * 0.78):
            d.line([(bx, y0), (bx, y1)], fill=GRAY, width=lw)
            pil(d, bx, (y0 + y1) / 2, W * 0.07, 0.9 + nab)
        yazi(d, (W * 0.5, H * 0.1), "parlak", f, col)


def kus(d, cx, cy, u, col):
    """Kus: (cx, cy) ayaklarin tel ustundeki noktasi; u olcek."""
    d.line([(cx - 0.35 * u, cy), (cx - 0.3 * u, cy - 0.7 * u)], fill=(120, 80, 40), width=max(2, int(0.1 * u)))
    d.line([(cx + 0.35 * u, cy), (cx + 0.3 * u, cy - 0.7 * u)], fill=(120, 80, 40), width=max(2, int(0.1 * u)))
    d.ellipse((cx - 1.1 * u, cy - 2.3 * u, cx + 0.9 * u, cy - 0.5 * u), fill=col)
    d.polygon([(cx - 0.9 * u, cy - 1.5 * u), (cx - 2.2 * u, cy - 1.1 * u), (cx - 1.0 * u, cy - 0.9 * u)], fill=col)
    d.ellipse((cx + 0.4 * u, cy - 2.9 * u, cx + 1.4 * u, cy - 1.9 * u), fill=col)
    d.polygon([(cx + 1.35 * u, cy - 2.55 * u), (cx + 1.95 * u, cy - 2.4 * u), (cx + 1.35 * u, cy - 2.25 * u)], fill=(240, 170, 40))
    d.ellipse((cx + 0.95 * u, cy - 2.65 * u, cx + 1.1 * u, cy - 2.5 * u), fill=(20, 20, 30))


def simsek(d, x, y0, y1, col, w):
    n = 5
    pts = [(x + (14 if i % 2 else -14) * (w / 8.0), y0 + (y1 - y0) * i / n) for i in range(n + 1)]
    d.line(pts, fill=col, width=int(w), joint="curve")


def sahne_kuslar(d, W, H, v, lt, f):
    col = renk(v)
    u = W * 0.07
    nab = 0.06 * u * math.sin(lt * 6)
    if v == "a":  # tek tel
        ty = H * 0.56
        d.line([(W * 0.03, ty), (W * 0.97, ty)], fill=GRAY, width=10)
        kus(d, W * 0.5, ty + nab, u * 1.2, (90, 120, 170))
        yazi(d, (W * 0.5, H * 0.1), "çarpmaz", f, col)
    else:  # iki tel
        t1, t2 = H * 0.36, H * 0.74
        d.line([(W * 0.03, t1), (W * 0.97, t1)], fill=GRAY, width=10)
        d.line([(W * 0.03, t2), (W * 0.97, t2)], fill=GRAY, width=10)
        kus(d, W * 0.42, t1 + nab, u * 1.0, (90, 120, 170))
        simsek(d, W * 0.42, t1 + 4, t2 - 4, col, 10 + 3 * abs(math.sin(lt * 14)))
        yazi(d, (W * 0.5, H * 0.1), "çarpar", f, col)


SAHNELER = {
    "salincak": sahne_salincak,
    "kapi": sahne_kapi,
    "kumsal": sahne_kumsal,
    "diz": sahne_diz,
    "ses_suda": sahne_ses_suda,
    "rampa": sahne_rampa,
    "ampul": sahne_ampul,
    "kuslar": sahne_kuslar,
}


def sahne_ciz(konu_id, v, w, h, lt, font_fn, S=2):
    """w x h boyutunda sahne goruntusu dondurur (2x cizilip kucultulur)."""
    img = Image.new("RGB", (w * S, h * S), BG)
    d = ImageDraw.Draw(img)
    for gx in range(0, w * S, 40 * S):
        d.line([(gx, 0), (gx, h * S)], fill=GRID, width=1)
    for gy in range(0, h * S, 40 * S):
        d.line([(0, gy), (w * S, gy)], fill=GRID, width=1)
    f = font_fn(int(0.125 * w * S / 1.25), True)
    SAHNELER[konu_id](d, w * S, h * S, v, lt, f)
    return img.resize((w, h), Image.LANCZOS)
