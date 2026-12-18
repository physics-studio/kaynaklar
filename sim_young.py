"""Simulasyon videosu 6: Young cift yarik deneyi. Iki yarigin dalgalari ust uste biner; perdede parlak/karanlik seritler.
Yarik araligi d artinca serit araligi dy = lambda*L/d azalir.
Kullanim: python sim_young.py [cikti.mp4]   (ONIZLE=1 -> birkac kare)"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import sim_video as sv
from sim_video import W, H, FPS, BG, INK, RED, ORANGE, TXT, GRAYT, GREEN, font, F_SERIF, F_SANS, F_MONO

LAM = 24.0                       # dalga boyu (px)
K = 2 * math.pi / LAM
PER = 0.55                       # dalga periyodu (s) - yavas cekim
BY = 640                         # bariyer y
SY = 1255                        # perde y
LL = SY - BY                     # yarik-perde mesafesi (px)
CX = W / 2
D1, D2 = 4.0, 8.0                # yarik araligi (lambda cinsinden)
INTRO, A, GEC, B, SON = 1.3, 3.6, 3.0, 1.8, 4.2
TOPLAM = INTRO + A + GEC + B + SON

ys, xs = np.mgrid[BY:SY, 0:W].astype(np.float32)
YREL = ys - BY


def d_of(tv):
    """Yarik araligi (lambda) zamana gore."""
    t = tv - INTRO - A
    if t <= 0:
        return D1
    if t >= GEC:
        return D2
    u = t / GEC
    u = u * u * (3 - 2 * u)
    return D1 + (D2 - D1) * u


def alan(d_lam, tv):
    d = d_lam * LAM
    x1, x2 = CX - d / 2, CX + d / 2
    r1 = np.sqrt((xs - x1) ** 2 + YREL ** 2) + 1.0
    r2 = np.sqrt((xs - x2) ** 2 + YREL ** 2) + 1.0
    ph = 2 * math.pi * tv / PER
    # silindirik dalga: genlik 1/sqrt(r)
    a = (np.cos(K * r1 - ph) / np.sqrt(r1) + np.cos(K * r2 - ph) / np.sqrt(r2)) * 4.3
    return np.clip(a, -1, 1), r1, r2


def perde_siddeti(d_lam):
    d = d_lam * LAM
    x = np.arange(W, dtype=np.float32)
    s1 = np.sqrt((x - (CX - d / 2)) ** 2 + LL ** 2)
    s2 = np.sqrt((x - (CX + d / 2)) ** 2 + LL ** 2)
    # tek yarik zarfi: yarik genisligi ~1.2 lambda
    th = (x - CX) / np.sqrt((x - CX) ** 2 + LL ** 2)
    arg = math.pi * 1.2 * th
    zarf = np.where(np.abs(arg) < 1e-6, 1.0, (np.sin(arg) / np.where(arg == 0, 1, arg)) ** 2)
    return np.cos(math.pi * (s1 - s2) / LAM) ** 2 * zarf


def uret(cikti):
    onizle = os.environ.get("ONIZLE") == "1"
    n = int(TOPLAM * FPS)
    bg = sv.arka_plan()
    zemin = bg.copy()
    d0 = ImageDraw.Draw(zemin)
    # perde govdesi (koyu)
    d0.rectangle((0, SY + 4, W, SY + 96), fill=(44, 40, 36))
    f = font(F_SANS, 24)
    d0.text((26, SY + 106), "PERDE", font=f, fill=GRAYT)
    kareler = range(n) if not onizle else [int(x * FPS) for x in (0.7, INTRO + 2.0, INTRO + A + 0.2, INTRO + A + GEC / 2, INTRO + A + GEC + 0.5, INTRO + A + GEC + B + 1.5)]
    if not onizle:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/young_only.mp4"], stdin=subprocess.PIPE)
    mavi = np.array([60, 105, 190], np.float32)
    turuncu = np.array([226, 120, 56], np.float32)
    bgc = np.array(BG, np.float32)
    for fi in kareler:
        tv = fi / FPS
        d_lam = d_of(tv)
        a, r1, r2 = alan(d_lam, tv)
        img = zemin.copy()
        # dalga alani
        pos = np.clip(a, 0, 1)[..., None]
        neg = np.clip(-a, 0, 1)[..., None]
        bolge = bgc + (mavi - bgc) * pos * 0.85 + (turuncu - bgc) * neg * 0.85
        arr = np.asarray(img).astype(np.float32)
        arr[BY:SY, :, :] = bolge
        # perde seritleri
        sid = perde_siddeti(d_lam)
        koyu = np.array([44, 40, 36], np.float32)
        parlak = np.array([255, 221, 96], np.float32)
        satir = koyu[None, :] + (parlak - koyu)[None, :] * sid[:, None]
        arr[SY + 4:SY + 96, :, :] = satir[None, :, :]
        img = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        # gelen duz dalga (bariyerin ustu)
        ph = 2 * math.pi * tv / PER
        for yy in range(BY - 150, BY - 8, 4):
            v = math.cos(K * yy - ph)
            if v > 0.55:
                d.line([(40, yy), (W - 40, yy)], fill=(150, 175, 220), width=2)
        # bariyer
        dpx = d_lam * LAM
        g = 11
        d.rectangle((0, BY - 14, CX - dpx / 2 - g, BY), fill=INK)
        d.rectangle((CX - dpx / 2 + g, BY - 14, CX + dpx / 2 - g, BY), fill=INK)
        d.rectangle((CX + dpx / 2 + g, BY - 14, W, BY), fill=INK)
        sv.aralikli(d, (W / 2, 180), "PHYSICS STUDIO", font(F_SANS, 24), (150, 146, 138), 10)
        tv_ = tv
        if tv < INTRO:
            b, al = "Işık iki yarıktan geçerse?", "İki yarığın dalgaları birbirine karışır."
            eq = r"$\Delta y=\dfrac{\lambda\, L}{d}$"
        elif tv < INTRO + A:
            b, al = "Parlak ve karanlık şeritler", "Dalgalar aynı fazda buluşunca parlar, ters fazda söner."
            eq = r"$\Delta y=\dfrac{\lambda\, L}{d}$"
        elif tv < INTRO + A + GEC + B:
            b, al = "Yarıklar birbirinden uzaklaşıyor", "Aralık d artınca şeritler sıklaşıyor."
            eq = r"$d\ \uparrow\ \Rightarrow\ \Delta y\ \downarrow$"
        else:
            b, al = "d iki katı, şerit aralığı yarısı", "Şerit aralığı yarık aralığıyla ters orantılı."
            eq = r"$\Delta y\ \propto\ \dfrac{1}{d}$"
        if onizle:
            sv._son_b[0], sv._son_b[1] = b, tv_ - 1.0
        sv.metin_blok(img, d, b, al, tv_)
        im = sv.eq_img(eq, 920, TXT, 110)
        img.paste(im, ((W - im.width) // 2, 1440 - im.height // 2), im)
        dy = LAM * (LL / LAM) / d_lam  # px, = lambda*L/d
        f_l, f_v = font(F_SANS, 27), font(F_MONO, 50)
        d.text((70, 1530), "YARIK ARALIĞI d", font=font(F_SANS, 24), fill=GRAYT)
        d.text((70, 1566), f"{d_lam:3.1f} λ".replace(".", ","), font=f_v, fill=TXT)
        t2 = "ŞERİT ARALIĞI Δy"
        w2 = d.textlength(t2, font=font(F_SANS, 24))
        d.text((W - 70 - w2, 1530), t2, font=font(F_SANS, 24), fill=GRAYT)
        t = f"{dy / LAM:4.1f} λ".replace(".", ",")
        d.text((W - 70 - d.textlength(t, font=f_v), 1566), t, font=f_v, fill=RED if INTRO + A < tv < INTRO + A + GEC + B else TXT)
        if onizle:
            img.save(f"/tmp/young_onizle_{fi}.png")
        else:
            ff.stdin.write(img.tobytes())
    if onizle:
        return
    ff.stdin.close()
    ff.wait()
    ses_yaz()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/young_only.mp4", "-i", "/tmp/young_ses.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", "-shortest", cikti], check=True)


def ses_yaz():
    sr = 44100
    n = int(TOPLAM * sr)
    out = np.zeros(n)

    def ekle(ts, dizi, g=1.0):
        i = int(ts * sr)
        k = min(len(dizi), n - i)
        if k > 0 and i >= 0:
            out[i:i + k] += g * dizi[:k]

    # yarik acilirken yukselen ton (d artarken)
    t0 = INTRO + A
    m = int(GEC * sr)
    x = np.arange(m) / sr
    fr = 300 + 260 * (x / GEC)
    faz = 2 * np.pi * np.cumsum(fr) / sr
    zarf = np.sin(np.pi * x / GEC) ** 1.5
    ekle(t0, np.sin(faz) * zarf, 0.5)
    # fazda-karsi sesi: kisa tik her 0.55 s (dalga periyodu)
    k = 0
    while INTRO + k * PER < INTRO + A:
        xx = np.arange(int(0.05 * sr)) / sr
        ekle(INTRO + k * PER, np.sin(2 * np.pi * 900 * xx) * np.exp(-xx * 90), 0.25)
        k += 1
    for kk, f0 in enumerate((659, 784)):
        xx = np.arange(int(0.55 * sr)) / sr
        ekle(INTRO + A + GEC + B + 0.15 + 0.17 * kk, np.sin(2 * np.pi * f0 * xx) * np.exp(-xx * 5), 0.4)
    out = out / (np.abs(out).max() + 1e-9)
    rms = np.sqrt((out ** 2).mean())
    out = np.clip(out * (0.14 / max(rms, 1e-6)), -0.95, 0.95)
    w = wave.open("/tmp/young_ses.wav", "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
    w.close()


if __name__ == "__main__":
    uret(sys.argv[1] if len(sys.argv) > 1 else "videolar/young_efekt.mp4")
