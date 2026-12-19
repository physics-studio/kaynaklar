"""Simulasyon videosu 7: Doppler olayi. Hareketli ses kaynagi: onde dalgalar sikisir (ince ses), arkada seyrekler (kalin ses).
f' = f0 * v / (v -/+ vs).  Kullanim: python sim_doppler.py [cikti.mp4]   (ONIZLE=1 -> birkac kare)"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import sim_video as sv
from sim_video import W, H, FPS, BG, INK, RED, ORANGE, TXT, GRAYT, GREEN, font, F_SERIF, F_SANS, F_MONO

V = 200.0                 # dalga hizi (px/s), video zamani
M = 0.6                   # vs / v
VS = M * V                # kaynak hizi
T0 = 0.5                  # yayin periyodu (s)
SC_Y0, SC_Y1 = 560, 1240  # sahne
CY = (SC_Y0 + SC_Y1) // 2
XA, XB = 110, 970         # gozlemciler (A arka, B on)
X0 = 280                  # kaynak baslangic x
INTRO, A, B, SON = 1.3, 2.7, 4.5, 4.0
TM = INTRO + A            # hareket baslangici
TE = TM + B               # hareket bitisi
TOPLAM = INTRO + A + B + SON
F_ON, F_ARKA = 1 / (1 - M), 1 / (1 + M)


def xs(t):
    """Kaynak konumu (px)."""
    if t <= TM:
        return X0
    return X0 + VS * (min(t, TE) - TM)


def ring_listesi(t):
    """Gecerli halkalar: (merkez x, yaricap, yas)."""
    out = []
    k = math.ceil((t - 4.2) / T0)
    while k * T0 <= t:
        te = k * T0
        out.append((xs(te), V * (t - te), t - te))
        k += 1
    return out


def varis_zamanlari(xo):
    """Dalga cephelerinin gozlemciye varis zamanlari."""
    ts = []
    for k in range(-12, int(TOPLAM / T0) + 2):
        te = k * T0
        ta = te + abs(xo - xs(te)) / V
        ts.append(ta)
    return sorted(ts)


VAR_A = varis_zamanlari(XA)
VAR_B = varis_zamanlari(XB)


def kare(tv, zemin, onizle=False):
    S = 2
    lw, lh = W * S, (SC_Y1 - SC_Y0) * S
    kat = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    kd = ImageDraw.Draw(kat)
    for cx, r, yas in ring_listesi(tv):
        if r < 2:
            continue
        a = 1.0 if yas < 2.8 else max(0.0, 1 - (yas - 2.8) / 1.4)
        if a <= 0:
            continue
        col = (60, 105, 190, int(255 * a))
        c = (cx * S, (CY - SC_Y0) * S)
        kd.ellipse((c[0] - r * S, c[1] - r * S, c[0] + r * S, c[1] + r * S), outline=col, width=7)
    kat = kat.resize((W, SC_Y1 - SC_Y0), Image.LANCZOS)
    # halkalar cerceve disina tasmasin
    maske = Image.new("L", kat.size, 0)
    ImageDraw.Draw(maske).rectangle((27, 3, W - 28, SC_Y1 - SC_Y0 - 3), fill=255)
    kat.putalpha(Image.composite(kat.getchannel("A"), Image.new("L", kat.size, 0), maske))
    img = zemin.copy().convert("RGBA")
    img.alpha_composite(kat, (0, SC_Y0))
    img = img.convert("RGB")
    d = ImageDraw.Draw(img)
    # sahne cercevesi
    d.rectangle((24, SC_Y0, W - 24, SC_Y1), outline=INK, width=3)
    # gozlemciler
    for xo, ad, var in ((XA, "A", VAR_A), (XB, "B", VAR_B)):
        flas = any(abs(tv - ta) < 0.07 for ta in var)
        r = 34 if flas else 28
        d.ellipse((xo - r, CY - r, xo + r, CY + r), fill=(255, 221, 96) if flas else (255, 255, 255), outline=TXT, width=4)
        f = font(F_SANS, 30)
        d.text((xo - d.textlength(ad, font=f) / 2, CY - 18), ad, font=f, fill=TXT)
    # kaynak
    sx = xs(tv)
    d.ellipse((sx - 22, CY - 22, sx + 22, CY + 22), fill=RED, outline=(255, 255, 255), width=4)
    if tv > TM:
        for i in range(3):
            d.line([(sx - 40 - i * 12, CY - 8 + i * 8), (sx - 70 - i * 12, CY - 8 + i * 8)], fill=GRAYT, width=3)
    sv.aralikli(d, (W / 2, 180), "PHYSICS STUDIO", font(F_SANS, 24), (150, 146, 138), 10)
    if tv < INTRO:
        b, al = "Ambulans geçerken ses neden değişir?", "Kaynak hareket edince dalgalar şekil değiştirir."
        eq = r"$f'=f_0\,\dfrac{v}{v\mp v_s}$"
    elif tv < TM:
        b, al = "Duran kaynak", "Halkalar eş merkezli: iki gözlemci de aynı sesi duyar."
        eq = r"$f'=f_0$"
    elif tv < TE:
        b, al = "Kaynak sağa hareket ediyor", "Önde dalgalar sıkışır, arkada seyrekleşir."
        eq = r"$f'=f_0\,\dfrac{v}{v\mp v_s}$"
    else:
        b, al = "Önde ince, arkada kalın ses", "Dalga boyu önde kısalır, frekans artar."
        eq = r"$f'_{\ \mathrm{ön}}>f_0>f'_{\ \mathrm{arka}}$"
    if onizle:
        sv._son_b[0], sv._son_b[1] = b, tv - 1.0
    sv.metin_blok(img, d, b, al, tv)
    im = sv.eq_img(eq, 920, TXT, 110)
    img.paste(im, ((W - im.width) // 2, 1440 - im.height // 2), im)
    # canli frekans
    u = min(1.0, max(0.0, (tv - TM) / 0.5))
    u = u * u * (3 - 2 * u)
    fa = 1 + (F_ARKA - 1) * u
    fb = 1 + (F_ON - 1) * u
    f_l, f_v = font(F_SANS, 24), font(F_MONO, 50)
    d.text((70, 1530), "A (ARKADA) f′", font=f_l, fill=GRAYT)
    d.text((70, 1566), f"{fa+1e-9:4.2f} f₀".replace(".", ","), font=f_v, fill=RED if u > 0.5 else TXT)
    t2 = "B (ÖNDE) f′"
    w2 = d.textlength(t2, font=f_l)
    d.text((W - 70 - w2, 1530), t2, font=f_l, fill=GRAYT)
    t = f"{fb:4.2f} f₀".replace(".", ",")
    d.text((W - 70 - d.textlength(t, font=f_v), 1566), t, font=f_v, fill=RED if u > 0.5 else TXT)
    sm = "vₛ = 0,6 v" if tv >= TM else "vₛ = 0"
    d.text((W / 2 - d.textlength(sm, font=font(F_MONO, 34)) / 2, 1660), sm, font=font(F_MONO, 34), fill=GRAYT)
    return img


def uret(cikti):
    onizle = os.environ.get("ONIZLE") == "1"
    n = int(TOPLAM * FPS)
    zemin = sv.arka_plan()
    kareler = range(n) if not onizle else [int(x * FPS) for x in (0.7, INTRO + 1.5, TM + 1.5, TM + 3.5, TE + 1.0, TOPLAM - 0.5)]
    if not onizle:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/doppler_only.mp4"], stdin=subprocess.PIPE)
    for fi in kareler:
        img = kare(fi / FPS, zemin, onizle)
        if onizle:
            img.save(f"/tmp/doppler_onizle_{fi}.png")
        else:
            ff.stdin.write(img.tobytes())
    if onizle:
        return
    ff.stdin.close()
    ff.wait()
    ses_yaz()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/doppler_only.mp4", "-i", "/tmp/doppler_ses.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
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

    xx = np.arange(int(0.06 * sr)) / sr
    # gozlemciye her cephe vardiginda tik: B (on) ince, A (arka) kalin
    for ta in VAR_B:
        if INTRO <= ta < TOPLAM - 1.0:
            ekle(ta, np.sin(2 * np.pi * 1000 * xx) * np.exp(-xx * 80), 0.30)
    for ta in VAR_A:
        if INTRO <= ta < TOPLAM - 1.0:
            ekle(ta, np.sin(2 * np.pi * 420 * xx) * np.exp(-xx * 60), 0.45)
    # kaynak harekete gecerken kisa yukselen ton
    m = int(0.6 * sr)
    x = np.arange(m) / sr
    faz = 2 * np.pi * np.cumsum(260 + 300 * x / 0.6) / sr
    ekle(TM, np.sin(faz) * np.sin(np.pi * x / 0.6) ** 1.5, 0.35)
    for kk, f0 in enumerate((659, 784)):
        yy = np.arange(int(0.55 * sr)) / sr
        ekle(TE + 0.2 + 0.17 * kk, np.sin(2 * np.pi * f0 * yy) * np.exp(-yy * 5), 0.4)
    out = out / (np.abs(out).max() + 1e-9)
    rms = np.sqrt((out ** 2).mean())
    out = np.clip(out * (0.14 / max(rms, 1e-6)), -0.95, 0.95)
    w = wave.open("/tmp/doppler_ses.wav", "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
    w.close()


if __name__ == "__main__":
    uret(sys.argv[1] if len(sys.argv) > 1 else "videolar/doppler_efekt.mp4")
