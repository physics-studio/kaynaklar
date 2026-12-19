"""Simulasyon videosu: Newton besigi. 1, 2, 3 top birakilinca kac top kalkar? (esit kutleli elastik carpisma = hiz degisimi)
Kullanim: python sim_besik.py [cikti.mp4] (ONIZLE=1 -> birkac kare)"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import sim_video as sv
from sim_video import W, H, FPS, BG, INK, RED, ORANGE, TXT, GRAYT, GREEN, font, F_SERIF, F_SANS, F_MONO

SC_Y0, SC_Y1 = 560, 1240
PIV_Y = 650
LPX = 370                  # ip uzunlugu (px)
RB = 48                    # top yaricapi
D = 2 * RB
CX = 540
G, LF = 9.81, 0.25         # gercek ip uzunlugu (m)
TH0 = math.radians(40)
SLOW = 0.3                 # fiziksel zaman / video zamani
INTRO, HOLD, PH, SON = 1.5, 0.8, 7.0, 4.6
TOPLAM = INTRO + 3 * PH + SON
N_DENEY = [1, 2, 3]
VCARP = math.sqrt(2 * G * LF * (1 - math.cos(TH0)))
ESIK = 0.3                 # rad/s : carpisma sayilma esigi


def simule(n):
    """Deney n: ilk n top sola cekili. Donus: her video karesi icin (theta[5]) ve carpisma olaylari (video zamani)."""
    th = np.zeros(5); om = np.zeros(5)
    th[:n] = -TH0
    dt = 1e-4
    nk = int(PH * FPS)
    kare, olay = [], []
    t = 0.0
    sub = int(round(SLOW / FPS / dt))
    for k in range(nk):
        tv = k / FPS
        kare.append(th.copy())
        if tv < HOLD:
            continue
        for _ in range(sub):
            a = -(G / LF) * np.sin(th)
            om += a * dt
            th += om * dt
            for _it in range(12):
                degisti = False
                for i in range(4):
                    if om[i] - om[i + 1] > ESIK and math.sin(th[i]) >= math.sin(th[i + 1]) - 1e-12:
                        om[i], om[i + 1] = om[i + 1], om[i]
                        olay.append((tv + 0.0, abs(om[i] - om[i + 1]) if False else 1.0))
                        degisti = True
                if not degisti:
                    break
    return kare, olay


SIM = {n: simule(n) for n in N_DENEY}


def faz(tv):
    t = tv - INTRO
    if t < 0:
        return None, 0.0
    i = int(t // PH)
    if i >= 3:
        return None, 0.0
    return i, t - i * PH


def top(d, x, y, s, golge=False, aktif=False):
    r = RB * s
    if golge:
        d.ellipse((x - r, y - r, x + r, y + r), outline=(165, 180, 222), width=3 * s)
        return
    d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 158, 172), outline=(70, 78, 92), width=3 * s)
    d.ellipse((x - r * 0.78, y - r * 0.78, x + r * 0.78, y + r * 0.78), fill=(176, 184, 198))
    d.ellipse((x - r * 0.52, y - r * 0.62, x - r * 0.08, y - r * 0.2), fill=(236, 240, 246))
    if aktif:
        d.ellipse((x - r - 6 * s, y - r - 6 * s, x + r + 6 * s, y + r + 6 * s), outline=ORANGE, width=3 * s)


def sahne(th, n_birak, goster_golge, sayi_aktif):
    """Besik katmani 2x cizilip kucultulur. Koordinat: ekran, katman baslangici y=SC_Y0."""
    S = 2
    lay = Image.new("RGBA", (W * S, (SC_Y1 - SC_Y0) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    oy = SC_Y0

    def P(x, y):
        return (x * S, (y - oy) * S)

    # cerceve
    for px in (CX - 2.5 * D - 60, CX + 2.5 * D + 60):
        d.line([P(px, PIV_Y), P(px, 1130)], fill=(70, 78, 92), width=12 * S // 2)
    d.line([P(CX - 2.5 * D - 60, PIV_Y), P(CX + 2.5 * D + 60, PIV_Y)], fill=(70, 78, 92), width=14 * S // 2)
    d.rectangle((*P(CX - 2.5 * D - 90, 1128), *P(CX + 2.5 * D + 90, 1148)), fill=(120, 126, 138), outline=(70, 78, 92), width=2 * S)
    # golge (hedef konumlar)
    if goster_golge and n_birak:
        for i in range(n_birak):
            gx = CX + (i - 2) * D - LPX * math.sin(TH0)
            gy = PIV_Y + LPX * math.cos(TH0)
            top(d, gx * S, (gy - oy) * S, S, golge=True)
        for j in range(n_birak):
            i = 4 - j
            gx = CX + (i - 2) * D + LPX * math.sin(TH0)
            gy = PIV_Y + LPX * math.cos(TH0)
            top(d, gx * S, (gy - oy) * S, S, golge=True)
    for i in range(5):
        px = CX + (i - 2) * D
        bx = px + LPX * math.sin(th[i])
        by = PIV_Y + LPX * math.cos(th[i])
        d.line([P(px, PIV_Y), P(bx, by)], fill=(90, 94, 104), width=3 * S)
    for i in range(5):
        px = CX + (i - 2) * D
        bx = px + LPX * math.sin(th[i])
        by = PIV_Y + LPX * math.cos(th[i])
        top(d, bx * S, (by - oy) * S, S)
    lay = lay.resize((W, SC_Y1 - SC_Y0), Image.LANCZOS)
    return lay


def kare(tv, zemin, onizle=False):
    img = zemin.copy()
    d = ImageDraw.Draw(img)
    d.rectangle((24, SC_Y0, W - 24, SC_Y1), outline=INK, width=3)
    sv.aralikli(d, (W / 2, 180), "PHYSICS STUDIO", font(F_SANS, 24), (150, 146, 138), 10)
    i, u = faz(tv)
    if i is None:
        th = np.zeros(5)
        n_b = 0 if tv < INTRO else 2
        golge = False
        kalkan = 0
    else:
        n_b = N_DENEY[i]
        k = min(int(u * FPS), len(SIM[n_b][0]) - 1)
        th = SIM[n_b][0][k]
        golge = True
        kalkan = 0
        for kk in range(k + 1):
            kalkan = max(kalkan, int((SIM[n_b][0][kk] > math.radians(3)).sum()))
    lay = sahne(th, n_b, golge, 0)
    img.paste(lay, (0, SC_Y0), lay)
    d = ImageDraw.Draw(img)
    f_s = font(F_SANS, 26)
    if i is not None and u < HOLD + 0.2:
        d.text((CX - 2 * D - 40, SC_Y0 + 30), f"{n_b} top çekili", font=font(F_SANS, 30), fill=GRAYT)
    if i is None and tv >= INTRO + 3 * PH:
        yy = 1158
        d.text((60, yy), "✔  2 top v ile gelir  →  2 top v ile çıkar", font=font(F_SANS, 30), fill=GREEN)
        d.text((60, yy + 38), "✘  2 top v ile gelir  →  1 top 2v ile çıkar", font=font(F_SANS, 30), fill=RED)
    # metinler
    if tv < INTRO:
        b, al = "Newton beşiğinde 2 top bırakınca?", "Kaç top kalkar? Önce tahmin et."
        eq = r"$p=m\,v$"
    elif i is not None:
        if i == 0:
            b, al = "1 top bırakıldı", "1 top çarpar, karşıda 1 top kalkar."
        elif i == 1:
            b, al = "2 top bırakıldı", "2 top çarpar, karşıda 2 top kalkar."
        else:
            b, al = "3 top bırakıldı", "3 top çarpar, karşıda 3 top kalkar."
        eq = r"$m_1v_1=m_2v_2$"
    else:
        b, al = "Neden 1 top 2 katı hızla çıkmaz?", "Momentum aynı kalır ama enerji 2 katına çıkardı."
        eq = r"$\frac{1}{2}(2m)v^2\neq\frac{1}{2}m(2v)^2$"
    if onizle:
        sv._son_b[0], sv._son_b[1] = b, tv - 1.0
    sv.metin_blok(img, d, b, al, tv)
    im = sv.eq_img(eq, 920, TXT, 110)
    img.paste(im, ((W - im.width) // 2, 1440 - im.height // 2), im)
    f_l, f_v = font(F_SANS, 24), font(F_MONO, 50)
    nb = n_b if i is not None else (0 if tv < INTRO else 2)
    d.text((70, 1530), "BIRAKILAN", font=f_l, fill=GRAYT)
    d.text((70, 1566), f"{nb} top", font=f_v, fill=TXT)
    t1 = "KALKAN"
    d.text((W / 2 - d.textlength(t1, font=f_l) / 2, 1530), t1, font=f_l, fill=GRAYT)
    t1v = f"{kalkan if i is not None else (2 if tv >= INTRO else 0)} top"
    d.text((W / 2 - d.textlength(t1v, font=f_v) / 2, 1566), t1v, font=f_v, fill=RED)
    t2 = "ÇARPMA HIZI"
    d.text((W - 70 - d.textlength(t2, font=f_l), 1530), t2, font=f_l, fill=GRAYT)
    t = f"{VCARP:3.1f} m/s".replace(".", ",")
    d.text((W - 70 - d.textlength(t, font=f_v), 1566), t, font=f_v, fill=TXT)
    return img


def ses_yaz():
    sr = 44100
    n = int(TOPLAM * sr)
    out = np.zeros(n)
    xx = np.arange(int(0.08 * sr)) / sr

    def ekle(ts, dizi, g=1.0):
        i = int(ts * sr)
        k = min(len(dizi), n - i)
        if k > 0 and i >= 0:
            out[i:i + k] += g * dizi[:k]

    for j, nn in enumerate(N_DENEY):
        t0 = INTRO + j * PH
        olay = SIM[nn][1]
        # ayni anda gelen zincir olaylarini sirala: bir karede birden fazla tik -> 10 ms aralik
        sayac = {}
        for (tv, _) in olay:
            kk = round(tv, 4)
            c = sayac.get(kk, 0)
            sayac[kk] = c + 1
            f1 = 2300 + 260 * (c % 4)
            tik = (np.sin(2 * np.pi * f1 * xx) + 0.5 * np.sin(2 * np.pi * f1 * 1.5 * xx)) * np.exp(-xx * 110)
            ekle(t0 + tv + 0.011 * c, tik, 0.5)
    for kk, f0 in enumerate((659, 784)):
        yy = np.arange(int(0.55 * sr)) / sr
        ekle(INTRO + 3 * PH + 0.2 + 0.17 * kk, np.sin(2 * np.pi * f0 * yy) * np.exp(-yy * 5), 0.35)
    out = out / (np.abs(out).max() + 1e-9)
    rms = np.sqrt((out ** 2).mean())
    out = np.clip(out * (0.14 / max(rms, 1e-6)), -0.95, 0.95)
    w = wave.open("/tmp/besik_ses.wav", "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
    w.close()


def uret(cikti):
    onizle = os.environ.get("ONIZLE") == "1"
    n = int(TOPLAM * FPS)
    zemin = sv.arka_plan()
    kareler = range(n) if not onizle else [int(x * FPS) for x in (0.7, INTRO + 0.3, INTRO + 2.2, INTRO + PH + 1.6, INTRO + 2 * PH + 2.4, TOPLAM - 1.0)]
    if not onizle:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/besik_only.mp4"], stdin=subprocess.PIPE)
    for fi in kareler:
        im = kare(fi / FPS, zemin, onizle)
        if onizle:
            im.save(f"/tmp/besik_onizle_{fi}.png")
        else:
            ff.stdin.write(im.tobytes())
    if onizle:
        return
    ff.stdin.close(); ff.wait()
    ses_yaz()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/besik_only.mp4", "-i", "/tmp/besik_ses.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", "-shortest", cikti], check=True)


if __name__ == "__main__":
    uret(sys.argv[1] if len(sys.argv) > 1 else "videolar/besik_efekt.mp4")
