"""Simulasyon videosu 3: sarkac boyu. L=1 m ve L=4 m, ayni aci. Gercek (dogrusal olmayan) denklem, RK4.
Kullanim: python sim_sarkac.py [cikti.mp4]   (ONIZLE=1 -> birkac kare)"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import sim_video as sv
from sim_video import W, H, FPS, G, BG, INK, RED, ORANGE, TXT, GRAYT, GREEN, font, F_SERIF, F_SANS, F_MONO

TH0 = math.radians(15)
PX = 175.0
PY = 520                    # mesnet yuksekligi (ekran)
X1, X2 = 300, 760
BOYLAR = [1.0, 4.0]
RENK = [INK, RED]
INTRO, HOLD, SON = 1.3, 0.8, 4.2


def coz(L, sure, dt=1 / 600):
    th, om = TH0, 0.0
    out = []
    n = int(sure / dt)
    for i in range(n + 1):
        out.append((i * dt, th, om))
        def f(a, w):
            return w, -G / L * math.sin(a)
        k1 = f(th, om)
        k2 = f(th + 0.5 * dt * k1[0], om + 0.5 * dt * k1[1])
        k3 = f(th + 0.5 * dt * k2[0], om + 0.5 * dt * k2[1])
        k4 = f(th + dt * k3[0], om + dt * k3[1])
        th += dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        om += dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
    return np.array(out)


def periyot(L):
    s = coz(L, 12.0)
    th = s[:, 1]
    # ilk kez baslangic isaretine donus: th en buyuk degere ikinci kez ulasir
    idx = [i for i in range(1, len(th) - 1) if th[i] > th[i - 1] and th[i] >= th[i + 1]]
    return float(s[idx[0], 0])


def uret(cikti):
    T1, T4 = periyot(1.0), periyot(4.0)
    RUN = 2 * T4
    print("T1=%.3f T4=%.3f RUN=%.2f" % (T1, T4, RUN))
    S = [coz(L, RUN + 0.2) for L in BOYLAR]
    Ts = [T1, T4]
    t_run0 = INTRO
    t_run1 = INTRO + RUN
    t_son = t_run1 + HOLD
    toplam = t_son + SON
    n = int(toplam * FPS)
    bg = sv.arka_plan()
    zemin = bg.copy()
    d0 = ImageDraw.Draw(zemin)
    d0.rectangle((90, PY - 16, 990, PY - 4), fill=INK)
    for x in range(100, 990, 28):
        d0.line([(x, PY - 16), (x - 12, PY - 30)], fill=INK, width=3)
    # sabit ayrinti: salinim yayi (kesik) ve etiket
    f_e = font(F_MONO, 34)
    for xc, L, c in ((X1, 1.0, INK), (X2, 4.0, RED)):
        r = L * PX
        for a in np.linspace(-TH0, TH0, 24):
            d0.ellipse((xc + r * math.sin(a) - 2, PY + r * math.cos(a) - 2, xc + r * math.sin(a) + 2, PY + r * math.cos(a) + 2), fill=(206, 198, 178))
        d0.line([(xc, PY), (xc, PY + r)], fill=(214, 206, 186), width=2)
        t = f"L = {int(L)} m"
        d0.text((xc - d0.textlength(t, font=f_e) / 2, PY - 78), t, font=f_e, fill=c)
    onizle = os.environ.get("ONIZLE") == "1"
    kareler = range(n) if not onizle else [int(x * FPS) for x in (0.7, t_run0 + 1.0, t_run0 + T4 * 0.9, t_run1 - 0.2, t_son + 0.5, toplam - 0.5)]
    if not onizle:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/sark_only.mp4"], stdin=subprocess.PIPE)
    izler = [[], []]
    for fi in kareler:
        tv = fi / FPS
        img = zemin.copy()
        d = ImageDraw.Draw(img)
        sv.aralikli(d, (W / 2, 180), "PHYSICS STUDIO", font(F_SANS, 24), (150, 146, 138), 10)
        if tv < INTRO:
            b, a = "Boy 4 katına çıkarsa?", "Periyot ne olur? Aynı açı: 15°. Sürtünme yok."
            eq = r"$T=2\pi\sqrt{\frac{L}{g}}$"
        elif tv < t_run1:
            b, a = "Aynı anda bırakıldı", "Hangisi bir salınımı daha önce bitirir?"
            eq = r"$T=2\pi\sqrt{\frac{L}{g}}$"
        elif tv < t_son:
            b, a = "Periyot 2 katı!", "Boy 4 kat arttı, periyot yalnızca 2 kat."
            eq = r"$\frac{T_4}{T_1}=\sqrt{\frac{4L}{L}}=2$"
        else:
            b, a = "Boy ↑, periyot ↑", "Kütle ve genlik (küçük açıda) periyodu etkilemez."
            eq = r"$T_1\approx 2{,}0\ \mathrm{s}\qquad T_4\approx 4{,}0\ \mathrm{s}$"
        if onizle:
            sv._son_b[0], sv._son_b[1] = b, tv - 1.0
        sv.metin_blok(img, d, b, a, tv)
        tg = min(max(tv - t_run0, 0.0), RUN) if tv >= t_run0 else 0.0
        sayac = []
        for j, (xc, L) in enumerate(zip((X1, X2), BOYLAR)):
            i = min(int(tg * 600), len(S[j]) - 1)
            _, th, om = S[j][i]
            bx, by = xc + L * PX * math.sin(th), PY + L * PX * math.cos(th)
            col = RENK[j]
            if tv < t_run0:
                izler[j] = []
            else:
                izler[j].append((bx, by))
                izler[j] = izler[j][-10:]
            for k, (tx, ty) in enumerate(izler[j][:-1]):
                al = (k + 1) / len(izler[j])
                c2 = tuple(int(BG[c] * (1 - 0.7 * al) + ORANGE[c] * 0.7 * al) for c in range(3))
                rr = 2 + 5 * al
                d.ellipse((tx - rr, ty - rr, tx + rr, ty + rr), fill=c2)
            d.line([(xc, PY), (bx, by)], fill=col, width=5)
            d.ellipse((xc - 9, PY - 9, xc + 9, PY + 9), fill=(120, 112, 96))
            sv.top_ciz(img, bx, by, 24 if L > 1 else 20)
            d = ImageDraw.Draw(img)
            sayac.append(tg / Ts[j])
        # istatistik
        f_l, f_v = font(F_SANS, 27), font(F_MONO, 50)
        d.text((70, 1560), "1 m SARKAÇ", font=f_l, fill=INK)
        d.text((70, 1598), f"{sayac[0]:4.2f}".replace(".", ",") + " salınım", font=font(F_MONO, 40), fill=TXT)
        yw = d.textlength("4 m SARKAÇ", font=f_l)
        d.text((W - 70 - yw, 1560), "4 m SARKAÇ", font=f_l, fill=RED)
        t = f"{sayac[1]:4.2f}".replace(".", ",") + " salınım"
        d.text((W - 70 - d.textlength(t, font=font(F_MONO, 40)), 1598), t, font=font(F_MONO, 40), fill=TXT)
        zw = d.textlength("ZAMAN", font=f_l)
        d.text(((W - zw) / 2, 1660), "ZAMAN", font=f_l, fill=GRAYT)
        t = f"{tg:5.2f} s".replace(".", ",")
        d.text(((W - d.textlength(t, font=f_v)) / 2, 1698), t, font=f_v, fill=TXT)
        im = sv.eq_img(eq, 920, TXT, 150)
        img.paste(im, ((W - im.width) // 2, 1390 - im.height // 2 + 20), im)
        if onizle:
            img.save(f"/tmp/sark_onizle_{fi}.png")
        else:
            ff.stdin.write(img.tobytes())
    if onizle:
        return
    ff.stdin.close()
    ff.wait()
    ses_yaz(S, Ts, t_run0, RUN, t_run1, t_son, toplam)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/sark_only.mp4", "-i", "/tmp/sark_ses.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", "-shortest", cikti], check=True)


def ses_yaz(S, Ts, t0, RUN, t1, tson, toplam):
    sr = 44100
    n = int(toplam * sr)
    rng = np.random.default_rng(11)
    out = np.zeros(n)

    def ekle(ts, dizi, g=1.0):
        i = int(ts * sr)
        k = min(len(dizi), n - i)
        if k > 0 and i >= 0:
            out[i:i + k] += g * dizi[:k]

    def tik(f0, sure):
        x = np.arange(int(sure * sr)) / sr
        return np.sin(2 * np.pi * f0 * x) * np.exp(-x * 8 / sure)

    ekle(t0 - 0.02, tik(1800, 0.06), 0.6)
    for j, (f0, g) in enumerate(((880, 0.55), (440, 0.7))):
        s = S[j]
        for i in range(1, len(s)):
            if s[i - 1][1] > 0 >= s[i][1] or s[i - 1][1] < 0 <= s[i][1]:
                tt = t0 + s[i][0]
                if tt < t1:
                    ekle(tt, tik(f0, 0.22), g)
                    ekle(tt, tik(f0 * 2, 0.10), g * 0.25)
    # hafif hava (hizla)
    m = int(RUN * sr)
    tt = np.arange(m) / sr
    for j in (0, 1):
        s = S[j]
        om = np.abs(np.interp(tt, s[:, 0], s[:, 2]))
        z = np.convolve(rng.standard_normal(m), np.ones(40) / 40, mode="same")
        ekle(t0, z * om / (om.max() + 1e-9) * 0.12, 1.0)
    for k, fr in enumerate((784, 1175)):
        x = np.arange(int(0.55 * sr)) / sr
        ekle(t1 - 0.05 + 0.16 * k, np.sin(2 * np.pi * fr * x) * np.exp(-x * 5), 0.4)
    x = np.arange(int(1.3 * sr)) / sr
    ekle(tson + 0.1, np.sin(2 * np.pi * 392 * x) * np.exp(-x * 2.5), 0.25)
    out = out / (np.abs(out).max() + 1e-9)
    rms = np.sqrt((out ** 2).mean())
    out = np.clip(out * (0.14 / max(rms, 1e-6)), -0.95, 0.95)
    w = wave.open("/tmp/sark_ses.wav", "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
    w.close()


if __name__ == "__main__":
    uret(sys.argv[1] if len(sys.argv) > 1 else "videolar/sarkac_efekt.mp4")
