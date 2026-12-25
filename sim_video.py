"""Simulasyon videosu: rayda top, halka (loop). Gercek fizik, formul, canli hiz/enerji/yukseklik.
Kullanim: python sim_video.py [cikti.mp4]   (SESSIZ=1 -> sessiz, ONIZLE=1 -> sadece birkac kare)"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
G = 9.81
M = 1.0
R = 1.0                  # halka yaricapi (m)
PX = 190.0               # piksel / metre
OX, OY = 44, 1222        # dunya (0,0) -> ekran
SLOW = 0.4               # gercek zaman / video zamani (ağır çekim)

# ---- palet (Physics Studio: krem kagit + murekkep mavisi + kirmizi)
BG = (246, 241, 228)
GRID = (232, 225, 207)
INK = (33, 52, 160)
INK_L = (196, 206, 238)
RED = (196, 48, 40)
ORANGE = (226, 120, 46)
TXT = (34, 36, 48)
GRAYT = (120, 118, 112)
GREEN = (40, 140, 90)


def font(path, size):
    return ImageFont.truetype(path, size)


F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def sx(x):
    return OX + PX * x


def sy(y):
    return OY - PX * y


# =============== RAY ===============
def kur_ray(h_start=3.2):
    """Nokta listesi (dunya m): rampa(60 derece) -> yuvarlatma -> duz -> tam halka -> duz."""
    rf = 1.0
    ang = math.radians(60)
    tx_off = rf * math.sin(ang)          # yuvarlatma baslangici x farki
    ty = rf * (1 - math.cos(ang))        # yuvarlatma baslangic yuksekligi
    xf = (h_start - ty) / math.tan(ang) + tx_off
    pts = []
    ds = 0.004
    # rampa
    x0, y0 = xf - tx_off - (h_start - ty) / math.tan(ang), h_start
    x1, y1 = xf - tx_off, ty
    n = int(math.hypot(x1 - x0, y1 - y0) / ds)
    for i in range(n):
        u = i / n
        pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))
    # yuvarlatma (merkez (xf, rf)), aci -150 -> -90
    a0, a1 = math.radians(-150), math.radians(-90)
    n = int(rf * (a1 - a0) / ds)
    for i in range(n):
        a = a0 + (a1 - a0) * i / n
        pts.append((xf + rf * math.cos(a), rf + rf * math.sin(a)))
    # duz
    xe = xf + 0.6
    n = int((xe - xf) / ds)
    for i in range(n):
        pts.append((xf + (xe - xf) * i / n, 0.0))
    # halka: merkez (xe, R), alttan baslayip saat yonu tersi
    n = int(2 * math.pi * R / ds)
    li0 = len(pts)
    ln = n
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        pts.append((xe + R * math.cos(a), R + R * math.sin(a)))
    # cikis duz
    xend = xe + 2.2
    n = int((xend - xe) / ds)
    for i in range(n + 1):
        pts.append((xe + (xend - xe) * i / n, 0.0))
    P = np.array(pts)
    d = np.diff(P, axis=0)
    seg = np.hypot(d[:, 0], d[:, 1])
    s = np.concatenate([[0], np.cumsum(seg)])
    T = d / seg[:, None]
    T = np.vstack([T, T[-1]])
    Ns = np.stack([-T[:, 1], T[:, 0]], axis=1)       # hareketin solu = topun oturdugu taraf
    th = np.unwrap(np.arctan2(T[:, 1], T[:, 0]))
    kap = np.gradient(th, s)
    kap = np.convolve(kap, np.ones(9) / 9, mode="same")
    return dict(P=P, s=s, T=T, N=Ns, kap=kap, xe=xe, xf=xf, loop_i0=li0, loop_n=ln)


RAY = kur_ray()
PTS = RAY["P"]
LOOP_I0 = RAY["loop_i0"]
LOOP_I1 = LOOP_I0 + RAY["loop_n"]


def simule(h0):
    """Surtunmesiz nokta kutle. Doner: karelere ornek alinabilir durum listesi (gercek zaman, dt)."""
    P, T, Ns, kap, s = RAY["P"], RAY["T"], RAY["N"], RAY["kap"], RAY["s"]
    i0 = int(np.argmin(np.abs(P[:, 1] - h0) + (np.arange(len(P)) > 400) * 99))
    sk = s[i0]
    v = 0.0
    t = 0.0
    dt = 1 / 1200
    dur = []                                           # (t, x, y, vx, vy, v, N, temas, s_index)
    havada = False
    pos = None
    vel = None
    olay = {}
    while t < 14:
        if not havada:
            i = min(int(np.searchsorted(s, sk)), len(P) - 1)
            ty = T[i][1]
            v += -G * ty * dt
            v = max(v, 0.0)
            sk += v * dt
            i = min(int(np.searchsorted(s, sk)), len(P) - 1)
            vv2 = v * v
            Nn = M * (vv2 * kap[i] + G * Ns[i][1])
            x, y = P[i]
            dur.append((t, x, y, T[i][0] * v, T[i][1] * v, v, Nn, True, i))
            if i >= len(P) - 3 and v > 0.5:
                olay["bitti"] = t
                if t - olay.get("bitti_t", 0) > 0:
                    pass
            if i >= len(P) - 2:
                # cikis duzunde birkac saniye daha ilerle
                if "bitis" not in olay:
                    olay["bitis"] = t
                if t - olay["bitis"] > 0.35:
                    break
            if LOOP_I0 < i < LOOP_I1 and Nn < 0 and "kopma" not in olay:
                havada = True
                olay["kopma"] = t
                pos = np.array([x, y])
                vel = np.array([T[i][0] * v, T[i][1] * v])
            if v < 0.02 and t > 0.5 and not LOOP_I0 < i:
                break
        else:
            vel = vel + np.array([0, -G]) * dt
            pos = pos + vel * dt
            dur.append((t, pos[0], pos[1], vel[0], vel[1], float(np.hypot(*vel)), 0.0, False, -1))
            if pos[1] <= 0.0 and vel[1] < 0:
                olay["iniş"] = t
                dur.append((t, pos[0], 0.0, vel[0], 0.0, 0.0, 0.0, False, -2))
                break
        t += dt
    return dur, olay


# =============== YARDIMCI CIZIM ===============
_eq_cache = {}


def eq_img(tex, genislik=900, renk=TXT, boy=170):
    key = (tex, genislik, renk)
    if key in _eq_cache:
        return _eq_cache[key]
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    matplotlib.rcParams["mathtext.fontset"] = "stix"
    fig = plt.figure(figsize=(8, 3.4), dpi=300)
    fig.patch.set_alpha(0)
    fig.text(0.5, 0.5, tex, fontsize=58, ha="center", va="center", color=tuple(c / 255 for c in renk))
    fig.savefig("/tmp/_eq.png", transparent=True, dpi=300)
    plt.close(fig)
    im = Image.open("/tmp/_eq.png").convert("RGBA")
    bb = im.getbbox()
    bb = (max(0, bb[0] - 14), max(0, bb[1] - 14), min(im.width, bb[2] + 14), min(im.height, bb[3] + 14))
    im = im.crop(bb)
    o = min(genislik / im.width, boy / im.height)
    im = im.resize((max(1, int(im.width * o)), max(1, int(im.height * o))), Image.LANCZOS)
    _eq_cache[key] = im
    return im


def aralikli(d, xy, s, f, fill, aralik=6, ortala=True):
    if s == "PHYSICS STUDIO":  # eski baslik yerine yeni logo (marka/logo_ust.png)
        import os
        logo = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "marka", "logo_ust.png")).convert("RGBA")
        d._image.paste(logo, (int(xy[0] - logo.width / 2), int(xy[1] + f.size / 2 - logo.height / 2)), logo)
        return
    w = sum(d.textlength(c, font=f) + aralik for c in s) - aralik
    x, y = xy
    if ortala:
        x -= w / 2
    for c in s:
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f) + aralik


def arka_plan():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=GRID, width=1)
    # kenar yumusatma (vinyet)
    v = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(v)
    vd.rectangle((0, 0, W, H), fill=0)
    vd.ellipse((-300, -200, W + 300, H + 200), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(220))
    koyu = Image.new("RGB", (W, H), (228, 220, 198))
    img = Image.composite(img, koyu, v)
    return img


def ray_katmani(bg):
    """Duragan ray: golge + cift ray + traversler (2x cizilip kucultulur)."""
    S = 2
    P = RAY["P"]
    N = RAY["N"]
    big = Image.new("RGB", (W * S, H * S), (0, 0, 0))
    mask = Image.new("L", (W * S, H * S), 0)
    # golge
    gm = Image.new("L", (W * S, H * S), 0)
    gd = ImageDraw.Draw(gm)
    xy = [(sx(p[0]) * S + 10, sy(p[1]) * S + 14) for p in P[::3]]
    gd.line(xy, fill=70, width=26 * S // 1, joint="curve")
    gm = gm.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(10))
    out = bg.copy()
    out.paste(Image.new("RGB", (W, H), (120, 112, 96)), (0, 0), gm)
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    xy = [(sx(p[0]) * S, sy(p[1]) * S) for p in P[::2]]
    ld.line(xy, fill=INK_L + (255,), width=24 * S // 1, joint="curve")
    for off in (-0.062, 0.062):
        q = P + N * off
        xy = [(sx(p[0]) * S, sy(p[1]) * S) for p in q[::2]]
        ld.line(xy, fill=INK + (255,), width=int(4.2 * S), joint="curve")
    # traversler
    ds = 0.14
    ac = 0.0
    for i in range(1, len(P)):
        ac += math.hypot(*(P[i] - P[i - 1]))
        if ac >= ds:
            ac = 0
            a = P[i] + N[i] * 0.062
            b = P[i] - N[i] * 0.062
            ld.line([(sx(a[0]) * S, sy(a[1]) * S), (sx(b[0]) * S, sy(b[1]) * S)], fill=INK + (255,), width=int(2.4 * S))
    layer = layer.resize((W, H), Image.LANCZOS)
    out = out.convert("RGBA")
    out.alpha_composite(layer)
    return out.convert("RGB")


def top_ciz(img, cx, cy, r=15):
    """Kure: kirmizi gradyan + parlak nokta (4x ornekleme)."""
    S = 4
    n = int(r * 2 + 8)
    c = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    m = n * S / 2
    rr = r * S
    steps = 26
    for i in range(steps):
        u = i / (steps - 1)
        col = (int(150 + 85 * (1 - u)), int(24 + 56 * (1 - u)), int(24 + 40 * (1 - u)))
        rad = rr * (1 - 0.82 * u)
        ox, oy = -0.28 * rr * u, -0.30 * rr * u
        d.ellipse((m + ox - rad, m + oy - rad, m + ox + rad, m + oy + rad), fill=col + (255,))
    # dis kontur silindir: ilk daire arka plana
    hl = rr * 0.20
    d.ellipse((m - 0.42 * rr - hl, m - 0.44 * rr - hl, m - 0.42 * rr + hl, m - 0.44 * rr + hl), fill=(255, 235, 225, 230))
    c = c.resize((n, n), Image.LANCZOS)
    img.paste(c, (int(cx - n / 2), int(cy - n / 2)), c)


def ok_ciz(d, x0, y0, x1, y1, renk, w=5):
    d.line([(x0, y0), (x1, y1)], fill=renk, width=w)
    a = math.atan2(y1 - y0, x1 - x0)
    for da in (2.6, -2.6):
        d.line([(x1, y1), (x1 + 16 * math.cos(a + da), y1 + 16 * math.sin(a + da))], fill=renk, width=w)


# =============== SAHNE PLANI ===============
H1, H2 = 2.0, 3.0


def plan():
    s1, o1 = simule(H1)
    s2, o2 = simule(H2)
    return s1, o1, s2, o2


def kareler_icin(durum, video_sure_gercek):
    """Durum listesini (gercek zaman) video kare indeksine ornekle."""
    ts = np.array([d[0] for d in durum])
    return ts


_son_b = [None, 0.0]


def karis(c, f):
    return tuple(int(BG[i] + (c[i] - BG[i]) * f) for i in range(3))


def metin_blok(img, d, baslik, alt, tv=0.0):
    if _son_b[0] != baslik:
        _son_b[0], _son_b[1] = baslik, tv
    f = max(0.0, min(1.0, (tv - _son_b[1]) / 0.28))
    f_b = font(F_SERIF, 70)
    bw = d.textlength(baslik, font=f_b)
    if bw > 960:
        f_b = font(F_SERIF, int(70 * 960 / bw))
        bw = d.textlength(baslik, font=f_b)
    d.text(((W - bw) / 2, 262), baslik, font=f_b, fill=karis(TXT, f))
    f_a = font(F_SANS, 36)
    aw = d.textlength(alt, font=f_a)
    if aw > 960:
        f_a = font(F_SANS, int(36 * 960 / aw))
        aw = d.textlength(alt, font=f_a)
    d.text(((W - aw) / 2, 372), alt, font=f_a, fill=karis(GRAYT, f))


def stat_cubugu(img, d, v, E, y, e_pot):
    f_l = font(F_SANS, 27)
    f_v = font(F_MONO, 50)
    d.text((70, 1560), "HIZ", font=f_l, fill=GRAYT)
    d.text((70, 1598), f"{v:5.2f} m/s", font=f_v, fill=TXT)
    ew = d.textlength("ENERJİ", font=f_l)
    d.text(((W - ew) / 2, 1578), "ENERJİ", font=f_l, fill=GRAYT)
    t = f"{E:.1f} J"
    f_e = font(F_MONO, 40)
    d.text(((W - d.textlength(t, font=f_e)) / 2, 1618), t, font=f_e, fill=TXT)
    yw = d.textlength("YÜKSEKLİK", font=f_l)
    d.text((W - 70 - yw, 1560), "YÜKSEKLİK", font=f_l, fill=GRAYT)
    t = f"{y:4.2f} m"
    tw = d.textlength(t, font=f_v)
    d.text((W - 70 - tw, 1598), t, font=f_v, fill=TXT)
    # enerji cubugu
    bx0, bx1, by = 70, W - 70, 1700
    d.rounded_rectangle((bx0, by, bx1, by + 16), 8, fill=(220, 212, 192))
    e_pot = max(0.0, min(1.0, e_pot))
    xm = bx0 + (bx1 - bx0) * e_pot
    if e_pot > 0.01:
        d.rounded_rectangle((bx0, by, xm, by + 16), 8, fill=INK)
    if e_pot < 0.99:
        d.rounded_rectangle((max(bx0, xm - 6), by, bx1, by + 16), 8, fill=RED)
    f_k = font(F_SANS, 26)
    d.ellipse((70, 1745, 84, 1759), fill=INK)
    d.text((94, 1738), "POTANSİYEL", font=f_k, fill=INK)
    kw = d.textlength("KİNETİK", font=f_k)
    d.ellipse((W - 70 - kw - 24, 1745, W - 70 - kw - 10, 1759), fill=RED)
    d.text((W - 70 - kw, 1738), "KİNETİK", font=f_k, fill=RED)


def halka_isaretleri(d, ilerleme):
    """Halka icinde tik halkasi; gecilen kisim murekkep rengi."""
    xe = RAY["xe"]
    cx, cy = sx(xe), sy(R)
    n = 36
    for k in range(n):
        a = -math.pi / 2 + 2 * math.pi * k / n
        f = k / n
        r0, r1 = PX * R * 0.66, PX * R * (0.76 if k % 3 else 0.80)
        col = INK if f <= ilerleme else (206, 198, 178)
        d.line([(cx + r0 * math.cos(a), cy - r0 * math.sin(a)), (cx + r1 * math.cos(a), cy - r1 * math.sin(a))], fill=col, width=3)


def uret(cikti):
    s1, o1, s2, o2 = plan()
    print("deneme1:", o1, "n=", len(s1))
    print("deneme2:", o2, "n=", len(s2))
    bg = arka_plan()
    zemin = ray_katmani(bg)
    E1, E2 = M * G * H1, M * G * H2
    kopma1 = o1.get("kopma")
    # ---- zaman cizelgesi (video saniyesi)
    A = 1.3                                    # giris (kisa bekleme)
    d1 = s1[-1][0] / SLOW                      # deneme1 suresi
    hold1 = 1.4
    gecis = 0.0
    d2 = s2[-1][0] / SLOW
    hold2 = 1.2
    son = 4.2
    t1 = A
    t2 = t1 + d1 + hold1
    t3 = t2 + d2 + hold2
    toplam = t3 + son
    n = int(toplam * FPS)
    print("sure:", round(toplam, 1), "kare:", n)
    ts1 = np.array([d[0] for d in s1])
    ts2 = np.array([d[0] for d in s2])

    def al(durum, ts, tg):
        i = int(np.searchsorted(ts, tg))
        return durum[min(i, len(durum) - 1)]

    # ses icin kare durumlari
    log = []
    onizle = os.environ.get("ONIZLE") == "1"
    kare_listesi = range(n) if not onizle else [int(x * FPS) for x in (2.0, t1 + d1 * 0.30, t1 + d1 * 0.9, t2 + 1.0, t2 + d2 * 0.55, t2 + d2 * 0.85, t3 + 1.5)]
    if not onizle:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/sim_video_only.mp4"], stdin=subprocess.PIPE)
    trail = []
    sahne_onceki = -1
    for fi in kare_listesi:
        tv = fi / FPS
        img = zemin.copy()
        d = ImageDraw.Draw(img)
        # sahne secimi
        if tv < t1:
            sahne = 0
            durum = s1[0]
        elif tv < t2:
            sahne = 1
            durum = al(s1, ts1, (tv - t1) * SLOW)
        elif tv < t3:
            sahne = 2
            durum = al(s2, ts2, (tv - t2) * SLOW)
        else:
            sahne = 3
            durum = s2[0]
        h0 = H2 if sahne >= 2 else H1
        E = E2 if sahne >= 2 else E1
        # ---- baslik + alt baslik + formul
        aralikli(d, (W / 2, 180), "PHYSICS STUDIO", font(F_SANS, 24), (150, 146, 138), 10)
        eq = None
        if sahne == 0:
            b, a = "Top halkadan geçer mi?", "Sürtünme yok. Tek fark: bırakıldığı yükseklik."
            eq = r"$h_0=%s\ \mathrm{m}$" % f"{H1:.1f}".replace(".", "{,}")
        elif sahne == 1:
            tg = (tv - t1) * SLOW
            if kopma1 is not None and tg >= kopma1:
                b, a = "Düştü!", "Tepede hız yetmedi: normal kuvvet sıfırın altına indi."
                eq = r"$N=\frac{mv^2}{R}-mg<0$"
            else:
                b, a = "1. deneme: h₀ = 2,0 m", "Yükseklik hıza dönüşür. Enerji korunur."
                eq = r"$mgh_0=\frac{1}{2}mv^2+mgh$"
        elif sahne == 2:
            tg = (tv - t2) * SLOW
            if tg > o2.get("bitis", 99) - 0.2:
                b, a = "Geçti!", "Tepede N ≥ 0 kaldı: top raydan kopmadı."
                eq = r"$v_{tepe}^2=2g(h_0-2R)\geq gR$"
            else:
                b, a = "2. deneme: h₀ = 3,0 m", "Aynı ray, daha yüksekten bırakıldı."
                eq = r"$mgh_0=\frac{1}{2}mv^2+mgh$"
        else:
            b, a = "Alt sınır", "Tepede en az v² = gR gerekir."
            eq = r"$h_0\geq 2{,}5\,R$"
        metin_blok(img, d, b, a, tv)
        # ---- yukseklik cizgisi (h0)
        if sahne in (0, 1, 2):
            yy = sy(h0)
            xr = float(PTS[int(np.argmax(PTS[:, 1] <= h0 + 1e-6))][0])
            for xx in range(int(sx(xr)) + 28, int(sx(xr)) + 28 + 150, 22):
                d.line([(xx, yy), (xx + 11, yy)], fill=(150, 142, 160), width=2)
            f_h = font(F_SANS, 30)
            d.text((sx(xr) + 30, yy - 42), f"h₀ = {h0:.1f} m".replace(".", ","), font=f_h, fill=GRAYT)
        # ---- tik halkasi
        durum_i = durum[8]
        ilerleme = 0.0
        if durum_i >= LOOP_I0:
            ilerleme = min(1.0, (durum_i - LOOP_I0) / (LOOP_I1 - LOOP_I0))
        if sahne == 3:
            ilerleme = 1.0
        halka_isaretleri(d, ilerleme if sahne else 0)
        # ---- top
        _, x, y, vx, vy, v, Nn, temas, ii = durum
        if sahne == 3:
            x, y = RAY["P"][-1] if False else (x, y)
        if ii >= 0:
            nrm = RAY["N"][ii]
            cx, cy = x + nrm[0] * 0.09, y + nrm[1] * 0.09
        else:
            cx, cy = x, y + (0.09 if ii == -2 else 0)
        pxx, pyy = sx(cx), sy(cy)
        # iz
        if sahne != sahne_onceki:
            trail = []
        sahne_onceki = sahne
        if sahne in (1, 2):
            trail.append((pxx, pyy))
            trail = trail[-14:]
        else:
            trail = []
        for k, (tx_, ty_) in enumerate(trail[:-1]):
            al_ = (k + 1) / len(trail)
            col = tuple(int(BG[c] * (1 - 0.8 * al_) + ORANGE[c] * 0.8 * al_) for c in range(3))
            rr = 3 + 5 * al_
            d.ellipse((tx_ - rr, ty_ - rr, tx_ + rr, ty_ + rr), fill=col)
        # hiz oku
        if sahne in (1, 2) and v > 0.3:
            ln = min(120, 16 * v)
            ang = math.atan2(-vy, vx)
            ok_ciz(d, pxx, pyy, pxx + ln * math.cos(ang), pyy + ln * math.sin(ang), TXT, 4)
        if not temas and sahne in (1, 2) and ii != -2:
            ok_ciz(d, pxx, pyy + 18, pxx, pyy + 70, ORANGE, 4)
            d.text((pxx + 12, pyy + 38), "g", font=font(F_SERIF, 30), fill=ORANGE)
        top_ciz(img, pxx, pyy, 17)
        d = ImageDraw.Draw(img)
        # N okumasi (halkada)
        if sahne in (1, 2) and temas and ii >= LOOP_I0 and ii < LOOP_I1:
            ncol = GREEN if Nn > 1.0 else RED
            d.text((pxx + 26, pyy - 50), f"N = {max(Nn, 0):.1f} N".replace(".", ","), font=font(F_MONO, 36), fill=ncol)
        elif sahne == 1 and not temas and ii == -1:
            d.text((pxx + 26, pyy - 50), "N = 0", font=font(F_MONO, 36), fill=RED)
        # ---- formul
        if eq:
            im = eq_img(eq, 920, TXT, 150)
            img.paste(im, ((W - im.width) // 2, 1380 - im.height // 2), im)
        # ---- istatistikler
        hh = max(0.0, y if ii != -2 else 0.0)
        hp = M * G * hh / E
        hv = v if sahne in (1, 2) else (0 if sahne == 0 else math.hypot(0, 0))
        if sahne == 3:
            hv, hh, hp = 0.0, H2, 1.0
        if sahne == 0:
            hh, hp = H1, 1.0
        if temas is False and ii == -2:
            hv, hh, hp = 0.0, 0.0, 0.0
        stat_cubugu(img, d, hv, E, hh, hp)
        log.append((tv, sahne, temas, v, ii))
        if onizle:
            img.save(f"/tmp/onizle_{fi}.png")
        else:
            ff.stdin.write(img.tobytes())
    if onizle:
        return
    ff.stdin.close()
    ff.wait()
    # ---- ses
    if os.environ.get("SESSIZ") == "1":
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/sim_video_only.mp4", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                        "-c:v", "copy", "-c:a", "aac", cikti], check=True)
        return
    ses_yaz(log, toplam, t1, t2, t3, o1, o2, d1, d2)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/sim_video_only.mp4", "-i", "/tmp/sim_ses.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", "-shortest", cikti], check=True)


def ses_yaz(log, toplam, t1, t2, t3, o1, o2, d1, d2):
    """Efekt sesleri: ray gurultusu (hiza bagli), tik, kopma, inis, gecis cani."""
    sr = 44100
    n = int(toplam * sr)
    rng = np.random.default_rng(3)
    out = np.zeros(n)
    nk = len(log)
    # kare bazli hiz ve temas -> ornek bazli
    tv = np.array([l[0] for l in log])
    vv = np.array([l[3] if l[1] in (1, 2) else 0.0 for l in log])
    tm = np.array([1.0 if (l[2] and l[1] in (1, 2)) else 0.0 for l in log])
    tt = np.arange(n) / sr
    vs = np.interp(tt, tv, vv)
    ts = np.interp(tt, tv, tm)
    ii = np.interp(tt, tv, np.array([max(l[4], 0) for l in log], dtype=float))
    # gurultu: kahverengi gurultu, hiz kadar yuksek
    wn = rng.standard_normal(n)
    br = np.cumsum(wn)
    br -= np.convolve(br, np.ones(4000) / 4000, mode="same")
    br /= np.abs(br).max()
    pk = np.convolve(wn, np.ones(6) / 6, mode="same")
    roll = (0.55 * br + 0.10 * pk) * (np.clip(vs / 8, 0, 1) ** 1.2) * ts
    # alcak 'gurleme' tonu (hizla yukselen)
    f = 48 + vs * 7
    faz = 2 * np.pi * np.cumsum(f) / sr
    hum = 0.20 * np.sin(faz) * (np.clip(vs / 8, 0, 1)) * ts
    # halka ici ruzgar
    in_loop = ((ii >= LOOP_I0) & (ii < LOOP_I1)).astype(float)
    in_loop = np.convolve(in_loop, np.ones(2000) / 2000, mode="same")
    wh = np.convolve(wn, np.ones(30) / 30, mode="same") * 0.5 * in_loop * np.clip(vs / 8, 0, 1) * ts
    out += roll + hum + wh

    def ekle(t0, dizi, g=1.0):
        i = int(t0 * sr)
        k = min(len(dizi), n - i)
        if k > 0 and i >= 0:
            out[i:i + k] += g * dizi[:k]

    def tik(f0, sure, g):
        x = np.arange(int(sure * sr)) / sr
        return np.sin(2 * np.pi * f0 * x) * np.exp(-x * 9 / sure)

    def vurus(f0, sure, g):
        x = np.arange(int(sure * sr)) / sr
        return np.sin(2 * np.pi * (f0 + 60 * np.exp(-x * 30)) * x) * np.exp(-x * 7 / sure)

    ekle(t1 - 0.02, tik(1800, 0.06, 1), 0.6)              # birakma
    ekle(t2 - 0.02, tik(1800, 0.06, 1), 0.6)
    if "kopma" in o1:
        tk = t1 + o1["kopma"] / SLOW
        ekle(tk, tik(1100, 0.12, 1), 0.5)
        x = np.arange(int(0.5 * sr)) / sr
        ekle(tk, np.sin(2 * np.pi * (520 - 380 * x) * x) * np.exp(-x * 5), 0.35)   # dusen ton
    if "iniş" in o1:
        ekle(t1 + o1["iniş"] / SLOW, vurus(70, 0.35, 1), 0.9)
        ekle(t1 + o1["iniş"] / SLOW + 0.01, tik(300, 0.08, 1), 0.4)
    tb = t2 + o2.get("bitis", d2 * SLOW) / SLOW - 0.2 * 0  # gecis cani
    for k, fr in enumerate((784, 1175)):
        x = np.arange(int(0.55 * sr)) / sr
        ekle(tb - 0.5 + 0.16 * k, np.sin(2 * np.pi * fr * x) * np.exp(-x * 5) * 0.5, 0.5)
    # son: tek yumusak nota
    x = np.arange(int(1.2 * sr)) / sr
    ekle(t3 + 0.1, np.sin(2 * np.pi * 392 * x) * np.exp(-x * 2.5), 0.25)
    # genel seviye
    out = out / (np.abs(out).max() + 1e-9)
    rms = np.sqrt((out ** 2).mean())
    out = out * (0.14 / max(rms, 1e-6))
    out = np.clip(out, -0.95, 0.95)
    st = (out * 32767).astype(np.int16)
    import wave
    w = wave.open("/tmp/sim_ses.wav", "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(st.tobytes())
    w.close()


if __name__ == "__main__":
    uret(sys.argv[1] if len(sys.argv) > 1 else "videolar/halka_sim.mp4")
