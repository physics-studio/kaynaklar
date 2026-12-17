"""Simulasyon videosu 5: egik duzlem ve surtunme. Rampa acisi yavasca artar; mg*sin(t) > mu_s*m*g*cos(t) olunca blok kayar (tan t_c = mu_s).
Kullanim: python sim_egik_duzlem.py [cikti.mp4]   (ONIZLE=1 -> birkac kare)"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import sim_video as sv
from sim_video import W, H, FPS, G, BG, INK, RED, ORANGE, TXT, GRAYT, GREEN, font, F_SERIF, F_SANS, F_MONO

M = 2.0
MUS, MUK = 0.5, 0.4
OMEGA = 4.0                     # derece/s
TH_MAX = 40.0
P = (990, 1150)
L = 820.0
PXM = 270.0                     # px / m
BW, BH = 120, 76
INTRO, RUN, SON = 1.3, 9.4, 4.2
S0 = 700.0                      # blok baslangic konumu (rampa uzerinde, mesnetten px)
S_MIN = 90.0


def simule():
    dt = 1 / 600
    n = int(RUN / dt) + 1
    th = np.minimum(OMEGA * np.arange(n) * dt, TH_MAX)
    s = np.zeros(n)
    v = np.zeros(n)
    s[0] = S0
    kayma = None
    bitti = None
    for i in range(1, n):
        r = math.radians(th[i])
        if kayma is None:
            if math.tan(r) >= MUS:
                kayma = i
        if kayma is not None and bitti is None:
            a = G * (math.sin(r) - MUK * math.cos(r))
            v[i] = v[i - 1] + a * dt
            s[i] = s[i - 1] - v[i] * PXM * dt
            if s[i] <= S_MIN:
                s[i] = S_MIN
                bitti = i
                v[i] = 0
        else:
            s[i] = s[i - 1]
            v[i] = 0 if bitti is not None else v[i - 1]
    return th, s, v, kayma, bitti


def uret(cikti):
    th, s, v, kayma, bitti = simule()
    t_kayma = kayma / 600
    t_bitti = bitti / 600 if bitti else RUN
    print("kayma t=%.2f aci=%.2f bitis t=%.2f" % (t_kayma, th[kayma], t_bitti))
    toplam = INTRO + RUN + SON
    n = int(toplam * FPS)
    bg = sv.arka_plan()
    zemin = bg.copy()
    d0 = ImageDraw.Draw(zemin)
    d0.rectangle((0, P[1], W, P[1] + 12), fill=INK)
    d0.rectangle((0, P[1] + 12, W, P[1] + 70), fill=(236, 229, 210))
    onizle = os.environ.get("ONIZLE") == "1"
    kareler = range(n) if not onizle else [int(x * FPS) for x in (0.7, INTRO + 3.0, INTRO + t_kayma + 0.1, INTRO + t_kayma + 1.5, INTRO + RUN - 0.2, INTRO + RUN + 1.0)]
    if not onizle:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/egd_only.mp4"], stdin=subprocess.PIPE)
    for fi in kareler:
        tv = fi / FPS
        tr = min(max(tv - INTRO, 0.0), RUN)
        i = min(int(tr * 600), len(th) - 1)
        aci = th[i] if tv >= INTRO else 0.0
        sv_ = s[i] if tv >= INTRO else S0
        r = math.radians(aci)
        c, sn = math.cos(r), math.sin(r)
        img = zemin.copy()
        d = ImageDraw.Draw(img)
        sv.aralikli(d, (W / 2, 180), "PHYSICS STUDIO", font(F_SANS, 24), (150, 146, 138), 10)
        kayiyor = tv >= INTRO and kayma is not None and i >= kayma
        if tv < INTRO:
            b, a = "Cisim ne zaman kayar?", "Rampa yavaşça yükselir. m = 2 kg, μ = 0,5."
            eq = r"$\tan\theta_c=\mu$"
        elif tv < INTRO + RUN:
            if not kayiyor:
                b, a = "Hâlâ duruyor", "Kaydıran bileşen sürtünme sınırına ulaşmadı."
            else:
                b, a = "Kaymaya başladı!", "Kaydıran bileşen sürtünme sınırını aştı."
            eq = r"$mg\sin\theta\ \leq\ \mu\, mg\cos\theta$" if not kayiyor else r"$mg\sin\theta\ >\ \mu\, mg\cos\theta$"
        else:
            b, a = "Kayma açısı: 26,6°", "Sınır açı yalnızca sürtünme katsayısına bağlı."
            eq = r"$\theta_c=\arctan\mu\approx 26{,}6^\circ$"
        b = b.replace("Cisim", "Cisim")
        if onizle:
            sv._son_b[0], sv._son_b[1] = b, tv - 1.0
        sv.metin_blok(img, d, b, a, tv)
        # rampa
        top = (P[0] - L * c, P[1] - L * sn)
        d.polygon([P, top, (top[0], P[1])], fill=(233, 226, 206), outline=INK)
        d.line([P, top], fill=INK, width=14)
        d.ellipse((P[0] - 12, P[1] - 12, P[0] + 12, P[1] + 12), fill=(120, 112, 96))
        # aci yayi
        if aci > 0.5:
            rr = 150
            d.arc((P[0] - rr, P[1] - rr, P[0] + rr, P[1] + rr), 180, 180 + aci, fill=RED, width=5)
            f = font(F_MONO, 34)
            d.text((P[0] - rr - 110, P[1] - 68), f"{aci:4.1f}°".replace(".", ","), font=f, fill=RED)
        # blok
        dx, dy = -c, -sn
        nx, ny = sn, -c
        cx = P[0] + sv_ * dx + (BH / 2 + 7) * nx
        cy = P[1] + sv_ * dy + (BH / 2 + 7) * ny
        pts = []
        for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            pts.append((cx + a_ * BW / 2 * dx + b_ * BH / 2 * nx, cy + a_ * BW / 2 * dy + b_ * BH / 2 * ny))
        d.polygon(pts, fill=(210, 220, 246), outline=INK, width=4)
        f = font(F_MONO, 36)
        d.text((cx - d.textlength("2 kg", font=f) / 2, cy - 22), "2 kg", font=f, fill=INK)
        # formul
        im = sv.eq_img(eq, 920, TXT, 110)
        img.paste(im, ((W - im.width) // 2, 1360 - im.height // 2), im)
        # istatistik
        kay = M * G * math.sin(r)
        sin_ = MUS * M * G * math.cos(r)
        asildi = kay > sin_ + 1e-9
        f_l, f_v = font(F_SANS, 27), font(F_MONO, 50)
        d.text((70, 1500), "AÇI", font=f_l, fill=GRAYT)
        d.text((70, 1538), f"{aci:4.1f}°".replace(".", ","), font=f_v, fill=TXT)
        t1 = "KAYDIRAN: mg sinθ"
        w1 = d.textlength(t1, font=font(F_SANS, 24))
        d.text(((W - w1) / 2 - 40, 1500), t1, font=font(F_SANS, 24), fill=RED if asildi else GRAYT)
        t = f"{kay:5.1f} N".replace(".", ",")
        d.text(((W - d.textlength(t, font=f_v)) / 2 - 40, 1538), t, font=f_v, fill=RED if asildi else TXT)
        t2 = "SÜRTÜNME SINIRI"
        w2 = d.textlength(t2, font=font(F_SANS, 24))
        d.text((W - 60 - w2, 1500), t2, font=font(F_SANS, 24), fill=GRAYT)
        t = f"{sin_:5.1f} N".replace(".", ",")
        d.text((W - 60 - d.textlength(t, font=f_v), 1538), t, font=f_v, fill=TXT)
        if onizle:
            img.save(f"/tmp/egd_onizle_{fi}.png")
        else:
            ff.stdin.write(img.tobytes())
    if onizle:
        return
    ff.stdin.close()
    ff.wait()
    ses_yaz(th, s, v, kayma, bitti, toplam)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/egd_only.mp4", "-i", "/tmp/egd_ses.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", "-shortest", cikti], check=True)


def ses_yaz(th, s, v, kayma, bitti, toplam):
    sr = 44100
    n = int(toplam * sr)
    rng = np.random.default_rng(9)
    out = np.zeros(n)

    def ekle(ts, dizi, g=1.0):
        i = int(ts * sr)
        k = min(len(dizi), n - i)
        if k > 0 and i >= 0:
            out[i:i + k] += g * dizi[:k]

    def tik(f0, sure):
        x = np.arange(int(sure * sr)) / sr
        return np.sin(2 * np.pi * f0 * x) * np.exp(-x * 9 / sure)

    t0 = INTRO
    # rampa her 2 derecede kucuk 'tik' (mandal sesi)
    aci = 0.0
    k = 1
    while 2.0 * k <= TH_MAX:
        tt = t0 + 2.0 * k / OMEGA
        if kayma is None or tt - t0 < kayma / 600:
            ekle(tt, tik(1300, 0.04), 0.5)
        k += 1
    tk = t0 + kayma / 600
    ekle(tk, tik(300, 0.18), 1.0)       # kayma baslar: tok
    # kayma surtunme gurultusu: hizla artar
    i0, i1 = kayma, (bitti or len(s) - 1)
    m = int((i1 - i0) / 600 * sr)
    tt = np.arange(m) / sr
    vv = np.interp(tt, (np.arange(i0, i1) - i0) / 600, v[i0:i1])
    z = np.convolve(rng.standard_normal(m), np.ones(30) / 30, mode="same")
    ekle(tk, z * (vv / (vv.max() + 1e-9)) * 0.6 * (0.4 + 0.6 * vv / (vv.max() + 1e-9)))
    if bitti:
        x = np.arange(int(0.4 * sr)) / sr
        ekle(t0 + bitti / 600, np.sin(2 * np.pi * (80 + 50 * np.exp(-x * 25)) * x) * np.exp(-x * 8), 1.2)
    for kk, fr in enumerate((784, 988)):
        x = np.arange(int(0.55 * sr)) / sr
        ekle(t0 + RUN + 0.1 + 0.15 * kk, np.sin(2 * np.pi * fr * x) * np.exp(-x * 5), 0.4)
    x = np.arange(int(1.3 * sr)) / sr
    ekle(t0 + RUN + 0.5, np.sin(2 * np.pi * 392 * x) * np.exp(-x * 2.5), 0.25)
    out = out / (np.abs(out).max() + 1e-9)
    rms = np.sqrt((out ** 2).mean())
    out = np.clip(out * (0.14 / max(rms, 1e-6)), -0.95, 0.95)
    w = wave.open("/tmp/egd_ses.wav", "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
    w.close()


if __name__ == "__main__":
    uret(sys.argv[1] if len(sys.argv) > 1 else "videolar/egik_duzlem_efekt.mp4")
