"""Simulasyon videosu 4: yay (Hooke yasasi). 1, 2, 3 kg asilir; yay uzamasi ve F-x grafigi canli.
Kullanim: python sim_yay.py [cikti.mp4]   (ONIZLE=1 -> birkac kare)"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import sim_video as sv
from sim_video import W, H, FPS, G, BG, INK, RED, ORANGE, TXT, GRAYT, GREEN, font, F_SERIF, F_SANS, F_MONO

K = 100.0                  # N/m
PXM = 1000.0               # px / m
TOP = 520                  # yay ust ucu
L0 = 0.30                  # dogal boy (m)
XS = 430                   # yay x
ZETA = 0.18
MASSES = [1.0, 2.0, 3.0]
INTRO, PRE, STEP, SON = 1.3, 0.5, 3.4, 4.2
RULER_X = 250
GX0, GY0, GX1, GY1 = 660, 1150, 1010, 640      # grafik kutusu (x0,y alt) (x1,y ust)


def coz(m, x0, sure, dt=1 / 600):
    c = 2 * ZETA * math.sqrt(K * m)
    x, v = x0, 0.0
    out = []
    for i in range(int(sure / dt) + 1):
        out.append((i * dt, x, v))
        a = G - (K * x + c * v) / m
        v += a * dt
        x += v * dt
    return np.array(out)


def yay_ciz(d, ytop, ybot, col=INK):
    n = 14
    pts = [(XS, ytop)]
    gir = 24
    govde0, govde1 = ytop + gir, ybot - gir
    for i in range(n * 2):
        t = (i + 0.5) / (n * 2)
        pts.append((XS + (34 if i % 2 == 0 else -34), govde0 + (govde1 - govde0) * t))
    pts.append((XS, ybot))
    d.line(pts, fill=col, width=5, joint="curve")


def uret(cikti):
    # her adim icin cozum
    sol = []
    x_onceki = 0.0
    for m in MASSES:
        sol.append(coz(m, x_onceki, STEP))
        x_onceki = m * G / K
    adim_t0 = [INTRO + i * (PRE + STEP) for i in range(3)]
    t_son = INTRO + 3 * (PRE + STEP)
    toplam = t_son + SON
    n = int(toplam * FPS)
    print("sure", round(toplam, 1), "denge uzamalari cm:", [round(m * G / K * 100, 1) for m in MASSES])
    bg = sv.arka_plan()
    zemin = bg.copy()
    d0 = ImageDraw.Draw(zemin)
    d0.rectangle((XS - 130, TOP - 22, XS + 130, TOP - 8), fill=INK)
    for x in range(XS - 126, XS + 130, 22):
        d0.line([(x, TOP - 22), (x - 10, TOP - 36)], fill=INK, width=3)
    # cetvel
    y0 = TOP + L0 * PXM
    d0.line([(RULER_X, y0), (RULER_X, y0 + 0.32 * PXM)], fill=INK, width=3)
    fm = font(F_MONO, 26)
    for cm in range(0, 31, 5):
        yy = y0 + cm / 100 * PXM
        uz = 30 if cm % 10 == 0 else 16
        d0.line([(RULER_X - uz, yy), (RULER_X, yy)], fill=INK, width=3)
        if cm % 10 == 0:
            t = f"{cm} cm"
            d0.text((RULER_X - 34 - d0.textlength(t, font=fm), yy - 15), t, font=fm, fill=GRAYT)
    # grafik ekseni
    d0.line([(GX0, GY0), (GX1, GY0)], fill=INK, width=3)
    d0.line([(GX0, GY0), (GX0, GY1)], fill=INK, width=3)
    fs = font(F_MONO, 22)
    for v in (10, 20, 30):
        xx = GX0 + (GX1 - GX0) * v / 30
        yy = GY0 - (GY0 - GY1) * v / 30
        d0.line([(xx, GY0), (xx, GY0 + 10)], fill=INK, width=2)
        d0.text((xx - d0.textlength(str(v), font=fs) / 2, GY0 + 14), str(v), font=fs, fill=GRAYT)
        d0.line([(GX0 - 10, yy), (GX0, yy)], fill=INK, width=2)
        d0.text((GX0 - 16 - d0.textlength(str(v), font=fs), yy - 12), str(v), font=fs, fill=GRAYT)
        d0.line([(GX0, yy), (GX1, yy)], fill=(226, 218, 198), width=1)
        d0.line([(xx, GY0), (xx, GY1)], fill=(226, 218, 198), width=1)
    d0.text((GX1 - d0.textlength("x (cm)", font=fs), GY0 + 44), "x (cm)", font=fs, fill=INK)
    d0.text((GX0 - 10, GY1 - 40), "F (N)", font=fs, fill=INK)
    onizle = os.environ.get("ONIZLE") == "1"
    kareler = range(n) if not onizle else [int(x * FPS) for x in (0.7, adim_t0[0] + PRE + 0.4, adim_t0[0] + PRE + 3.0, adim_t0[1] + PRE + 0.3, adim_t0[2] + PRE + 3.2, t_son + 1.0)]
    if not onizle:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/yay_only.mp4"], stdin=subprocess.PIPE)
    for fi in kareler:
        tv = fi / FPS
        img = zemin.copy()
        d = ImageDraw.Draw(img)
        sv.aralikli(d, (W / 2, 180), "PHYSICS STUDIO", font(F_SANS, 24), (150, 146, 138), 10)
        # hangi adim
        k = None
        if tv >= INTRO and tv < t_son:
            k = min(2, int((tv - INTRO) // (PRE + STEP)))
        eq = r"$F=k\,x$"
        if tv < INTRO:
            b, a = "Yay ne kadar uzar?", "k = 100 N/m. Sırayla 1, 2 ve 3 kg asıyoruz."
        elif tv < t_son:
            m = MASSES[k]
            xe = m * G / K * 100
            b = f"{int(m)} kg asıldı"
            a = "Yay önce sallanır, sonra dengeye gelir."
            if tv - adim_t0[k] - PRE > STEP - 0.5:
                b, a = f"{int(m)} kg: x = {xe:.1f} cm".replace(".", ","), "Denge: yayın kuvveti ağırlığa eşit."
                eq = r"$kx=mg\ \Rightarrow\ x=\frac{mg}{k}$"
        else:
            b, a = "Kuvvet 2 katı, uzama 2 katı", "Kuvvet ile uzama doğru orantılı."
            eq = r"$F=k\,x\quad (k=100\ \mathrm{N/m})$"
        if onizle:
            sv._son_b[0], sv._son_b[1] = b, tv - 1.0
        sv.metin_blok(img, d, b, a, tv)
        # durum
        if k is None:
            if tv < INTRO:
                m_, x_, v_ = 0.0, 0.0, 0.0
                bas = False
            else:
                m_, x_, v_ = MASSES[-1], MASSES[-1] * G / K, 0.0
                bas = True
        else:
            tg = tv - adim_t0[k] - PRE
            if tg < 0:
                m_ = MASSES[k - 1] if k > 0 else 0.0
                x_ = MASSES[k - 1] * G / K if k > 0 else 0.0
                v_ = 0.0
            else:
                i = min(int(tg * 600), len(sol[k]) - 1)
                m_ = MASSES[k]
                _, x_, v_ = sol[k][i]
            bas = tg >= 0 or k > 0
        ybot = TOP + (L0 + x_) * PXM
        yay_ciz(d, TOP, ybot)
        # kutle
        if m_ > 0:
            bw = 120 + 14 * m_
            bh = 96
            d.line([(XS, ybot), (XS, ybot + 22)], fill=INK, width=5)
            d.rounded_rectangle((XS - bw / 2, ybot + 22, XS + bw / 2, ybot + 22 + bh), 10, fill=(210, 220, 246), outline=INK, width=4)
            t = f"{int(m_)} kg"
            f = font(F_MONO, 44)
            d.text((XS - d.textlength(t, font=f) / 2, ybot + 22 + bh / 2 - 26), t, font=f, fill=INK)
        # cetvel isaretcisi
        yc = ybot
        d.polygon([(RULER_X + 8, yc), (RULER_X + 36, yc - 12), (RULER_X + 36, yc + 12)], fill=RED)
        d.line([(RULER_X + 36, yc), (XS - 40, yc)], fill=(222, 150, 140), width=2)
        # grafik: dengeler + canli nokta
        for j, mm in enumerate(MASSES):
            if (k is not None and (j < k or (j == k and bas and tv - adim_t0[j] - PRE > STEP - 0.5))) or tv >= t_son:
                xc = GX0 + (GX1 - GX0) * (mm * G / K * 100) / 30
                yc2 = GY0 - (GY0 - GY1) * (mm * G) / 30
                d.ellipse((xc - 10, yc2 - 10, xc + 10, yc2 + 10), fill=GREEN)
                t = f"{mm*G:.1f} N".replace(".", ",")
                ft = font(F_MONO, 24)
                d.text((xc - 16 - d.textlength(t, font=ft) if mm == 3.0 else xc + 16, yc2 + (-4 if mm == 3.0 else 6)), t, font=ft, fill=GREEN)
        # dogru (cizilen kisim)
        xmax = max([MASSES[j] * G / K * 100 for j in range(3) if (k is not None and j < k) or tv >= t_son] + [x_ * 100, 0.0])
        if m_ > 0 or xmax > 0:
            xe_px = GX0 + (GX1 - GX0) * min(xmax, 30) / 30
            ye_px = GY0 - (GY0 - GY1) * min(xmax, 30) / 30 * (K * 0.01 / 1.0) * 1.0
            d.line([(GX0, GY0), (xe_px, GY0 - (GY0 - GY1) * (K * xmax / 100) / 30)], fill=INK, width=4)
        if m_ > 0:
            F = K * x_
            px = GX0 + (GX1 - GX0) * min(max(x_ * 100, 0), 31) / 30
            py = GY0 - (GY0 - GY1) * min(max(F, 0), 31) / 30
            d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=RED)
        # formul
        im = sv.eq_img(eq, 920, TXT, 120)
        img.paste(im, ((W - im.width) // 2, 1330 - im.height // 2 + 10), im)
        # istatistik
        f_l, f_v = font(F_SANS, 27), font(F_MONO, 50)
        d.text((70, 1500), "KÜTLE", font=f_l, fill=GRAYT)
        d.text((70, 1538), f"{m_:4.1f} kg".replace(".", ","), font=f_v, fill=TXT)
        mw = d.textlength("UZAMA", font=f_l)
        d.text(((W - mw) / 2, 1500), "UZAMA", font=f_l, fill=GRAYT)
        t = f"{x_ * 100:5.1f} cm".replace(".", ",")
        d.text(((W - d.textlength(t, font=f_v)) / 2, 1538), t, font=f_v, fill=TXT)
        yw = d.textlength("YAY KUVVETİ", font=f_l)
        d.text((W - 70 - yw, 1500), "YAY KUVVETİ", font=f_l, fill=GRAYT)
        t = f"{K * x_:5.1f} N".replace(".", ",")
        d.text((W - 70 - d.textlength(t, font=f_v), 1538), t, font=f_v, fill=TXT)
        if onizle:
            img.save(f"/tmp/yay_onizle_{fi}.png")
        else:
            ff.stdin.write(img.tobytes())
    if onizle:
        return
    ff.stdin.close()
    ff.wait()
    ses_yaz(sol, adim_t0, t_son, toplam)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/yay_only.mp4", "-i", "/tmp/yay_ses.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", "-shortest", cikti], check=True)


def ses_yaz(sol, adim_t0, t_son, toplam):
    sr = 44100
    n = int(toplam * sr)
    out = np.zeros(n)

    def ekle(ts, dizi, g=1.0):
        i = int(ts * sr)
        k = min(len(dizi), n - i)
        if k > 0 and i >= 0:
            out[i:i + k] += g * dizi[:k]

    def tik(f0, sure):
        x = np.arange(int(sure * sr)) / sr
        return np.sin(2 * np.pi * f0 * x) * np.exp(-x * 8 / sure)

    for k, s in enumerate(sol):
        ts = adim_t0[k] + PRE
        ekle(ts - 0.02, tik(1400, 0.08), 0.6)           # kutle takilir
        ekle(ts, tik(220, 0.25), 0.7)
        # yay tonu: uzamaya bagli frekans, hiza bagli genlik
        m = int(STEP * sr)
        tt = np.arange(m) / sr
        x = np.interp(tt, s[:, 0], s[:, 1])
        v = np.abs(np.interp(tt, s[:, 0], s[:, 2]))
        f = 180 + 900 * np.clip(x, 0, 0.35)
        faz = 2 * np.pi * np.cumsum(f) / sr
        env = np.clip(v / 0.8, 0, 1) ** 0.7
        ton = 0.35 * np.sin(faz) * env + 0.10 * np.sin(2 * faz) * env
        ekle(ts, ton)
        # denge zili
        x2 = np.arange(int(0.6 * sr)) / sr
        ekle(ts + STEP - 0.5, np.sin(2 * np.pi * (660 + 110 * k) * x2) * np.exp(-x2 * 5), 0.35)
    for kk, fr in enumerate((523, 659, 784)):
        x = np.arange(int(1.4 * sr)) / sr
        ekle(t_son + 0.1 + 0.14 * kk, np.sin(2 * np.pi * fr * x) * np.exp(-x * 2.6), 0.28)
    out = out / (np.abs(out).max() + 1e-9)
    rms = np.sqrt((out ** 2).mean())
    out = np.clip(out * (0.14 / max(rms, 1e-6)), -0.95, 0.95)
    w = wave.open("/tmp/yay_ses.wav", "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
    w.close()


if __name__ == "__main__":
    uret(sys.argv[1] if len(sys.argv) > 1 else "videolar/yay_efekt.mp4")
