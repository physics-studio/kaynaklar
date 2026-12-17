"""Simulasyon videosu 2: egik atis. Ayni hiz, 30 / 60 / 45 derece. Gercek fizik, canli hiz/yukseklik/mesafe.
Kullanim: python sim_atis.py [cikti.mp4]   (ONIZLE=1 -> birkac kare)"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import sim_video as sv
from sim_video import W, H, FPS, G, BG, INK, RED, ORANGE, TXT, GRAYT, GREEN, font, F_SERIF, F_SANS, F_MONO

V0 = 15.0
PX = 42.0
OX, GY = 60, 1180
SLOW = 0.6
ACILAR = [(30, INK), (60, ORANGE), (45, RED)]
A_PRE, A_HOLD = 0.6, 1.1
INTRO, SON = 1.3, 4.0


def sx(x):
    return OX + PX * x


def sy(y):
    return GY - 17 - PX * y


def ucus(a):
    r = math.radians(a)
    vx, vy = V0 * math.cos(r), V0 * math.sin(r)
    T = 2 * vy / G
    return vx, vy, T, vx * T, vy * vy / (2 * G)


def zemin_ciz(bg):
    img = bg.copy()
    d = ImageDraw.Draw(img)
    d.rectangle((0, GY, W, GY + 10), fill=INK)
    d.rectangle((0, GY + 10, W, GY + 70), fill=(236, 229, 210))
    f = font(F_MONO, 24)
    for m in range(0, 26, 5):
        x = sx(m)
        d.line([(x, GY), (x, GY + 24)], fill=INK, width=3)
        t = f"{m} m"
        d.text((x - d.textlength(t, font=f) / 2, GY + 30), t, font=f, fill=GRAYT)
    for m in range(1, 26):
        if m % 5:
            d.line([(sx(m), GY), (sx(m), GY + 12)], fill=INK, width=2)
    return img


def uret(cikti):
    bg = sv.arka_plan()
    zemin = zemin_ciz(bg)
    veri = [ucus(a) for a, _ in ACILAR]
    # zaman cizelgesi
    t0 = INTRO
    seg = []
    for (vx, vy, T, R, hm) in veri:
        ts = t0 + A_PRE
        te = ts + T / SLOW
        seg.append((t0, ts, te, te + A_HOLD))
        t0 = te + A_HOLD
    toplam = t0 + SON
    n = int(toplam * FPS)
    print("sure", round(toplam, 1), "kare", n, "menzil", [round(v[3], 1) for v in veri], "tepe", [round(v[4], 1) for v in veri])
    onizle = os.environ.get("ONIZLE") == "1"
    kareler = range(n) if not onizle else [int(x * FPS) for x in (0.8, seg[0][1] + 1.0, seg[0][3] - 0.3, seg[1][2] - 0.3, seg[2][1] + 1.5, seg[2][3] - 0.2, t0 + 1.5)]
    if not onizle:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/atis_only.mp4"], stdin=subprocess.PIPE)
    for fi in kareler:
        tv = fi / FPS
        img = zemin.copy()
        d = ImageDraw.Draw(img)
        sv.aralikli(d, (W / 2, 180), "PHYSICS STUDIO", font(F_SANS, 24), (150, 146, 138), 10)
        # hangi sahne
        k = None
        for i, s in enumerate(seg):
            if s[0] <= tv < s[3]:
                k = i
        bitti = [i for i, s in enumerate(seg) if tv >= s[2]]  # inmis atislar
        son_sahne = tv >= seg[-1][3]
        eq = None
        if tv < INTRO:
            b, a = "En uzağa hangi açıyla?", "Aynı hız: 15 m/s. Sürtünme yok. Tek fark: açı."
            eq = r"$R=\frac{v_0^2\sin 2\theta}{g}$"
        elif son_sahne:
            b, a = "45° en uzağa", "30° ve 60° aynı yere düşer. 45° hepsinden uzak."
            eq = r"$R_{max}=\frac{v_0^2}{g}=%s\ \mathrm{m}$" % f"{veri[2][3]:.1f}".replace(".", "{,}")
        else:
            a_, _ = ACILAR[k]
            vx, vy, T, R, hm = veri[k]
            ts_, te_ = seg[k][1], seg[k][2]
            if tv >= te_:
                if k == 1:
                    b, a = "Aynı yere düştü!", "30° ve 60°: birbirinin tümler açısı, menzil aynı."
                    eq = r"$\sin 60^\circ\!\cdot 2=\sin 120^\circ=\sin 60^\circ$" if False else r"$R_{30^\circ}=R_{60^\circ}=%s\ \mathrm{m}$" % f"{R:.1f}".replace(".", "{,}")
                elif k == 2:
                    b, a = "En uzağa gitti!", "Menzil: %s m" % f"{R:.1f}".replace(".", ",")
                    eq = r"$R=\frac{v_0^2\sin 90^\circ}{g}$"
                else:
                    b, a = f"θ = {a_}°", "Menzil: %s m" % f"{R:.1f}".replace(".", ",")
                    eq = r"$R=\frac{v_0^2\sin 2\theta}{g}$"
            else:
                b, a = f"{k + 1}. atış: θ = {a_}°", "Uçuş süresi: %s s" % f"{T:.2f}".replace(".", ",")
                eq = r"$R=\frac{v_0^2\sin 2\theta}{g}$"
        if onizle:
            sv._son_b[0], sv._son_b[1] = b, tv - 1.0
        sv.metin_blok(img, d, b, a, tv)
        # onceki yorungeler + inis isaretleri
        for i in bitti:
            vx, vy, T, R, hm = veri[i]
            col = ACILAR[i][1]
            for j in range(0, 60, 2):
                tt = T * j / 59
                x, y = vx * tt, vy * tt - 0.5 * G * tt * tt
                d.ellipse((sx(x) - 3, sy(y) - 3, sx(x) + 3, sy(y) + 3), fill=col)
            xl = sx(R)
            d.line([(xl, GY - 46), (xl, GY)], fill=col, width=4)
            d.polygon([(xl, GY - 46), (xl + 30, GY - 38), (xl, GY - 30)], fill=col)
            t = f"{R:.1f} m".replace(".", ",")
            f_m = font(F_MONO, 30)
            d.text((xl - d.textlength(t, font=f_m) / 2, GY - 86 - 0), t, font=f_m, fill=col)
        # top ve top durumu
        if k is not None and not son_sahne:
            a_, col = ACILAR[k]
            vx, vy, T, R, hm = veri[k]
            ts_, te_ = seg[k][1], seg[k][2]
            if tv < ts_:
                x = y = 0.0
                v, vyy = 0.0, 0.0
            elif tv < te_:
                tt = (tv - ts_) * SLOW
                x, y = vx * tt, vy * tt - 0.5 * G * tt * tt
                vyy = vy - G * tt
                v = math.hypot(vx, vyy)
            else:
                x, y, v, vyy = R, 0.0, 0.0, 0.0
            # namlu
            r = math.radians(a_)
            bx, by = sx(0), GY - 17
            d.line([(bx, by), (bx + 85 * math.cos(r), by - 85 * math.sin(r))], fill=col, width=16)
            d.ellipse((bx - 18, by - 18, bx + 18, by + 18), fill=(120, 112, 96))
            # iz
            if tv >= ts_:
                tmax = min(tv, te_)
                nsteps = 28
                for j in range(nsteps):
                    tt = max(0.0, ((tmax - ts_) * SLOW) * j / nsteps)
                    xx, yy = vx * tt, vy * tt - 0.5 * G * tt * tt
                    al = (j + 1) / nsteps
                    c2 = tuple(int(BG[c] * (1 - 0.7 * al) + col[c] * 0.7 * al) for c in range(3))
                    rr = 2 + 3 * al
                    d.ellipse((sx(xx) - rr, sy(yy) - rr, sx(xx) + rr, sy(yy) + rr), fill=c2)
            # hiz oku
            if ts_ <= tv < te_:
                ang = math.atan2(-vyy, vx)
                ln = min(130, 9 * v)
                sv.ok_ciz(d, sx(x), sy(y), sx(x) + ln * math.cos(ang), sy(y) + ln * math.sin(ang), TXT, 4)
            sv.top_ciz(img, sx(x), sy(y), 17)
            d = ImageDraw.Draw(img)
            hv, hh, hx = v, y, x
        else:
            hv = hh = hx = 0.0
            if tv < INTRO or son_sahne:
                sv.top_ciz(img, sx(0), sy(0), 17)
                d = ImageDraw.Draw(img)
        # formul
        if eq:
            im = sv.eq_img(eq, 920, TXT, 150)
            img.paste(im, ((W - im.width) // 2, 1380 - im.height // 2), im)
        # istatistikler
        f_l, f_v = font(F_SANS, 27), font(F_MONO, 50)
        d.text((70, 1560), "HIZ", font=f_l, fill=GRAYT)
        d.text((70, 1598), f"{hv:5.2f} m/s".replace(".", ","), font=f_v, fill=TXT)
        mw = d.textlength("MESAFE", font=f_l)
        d.text(((W - mw) / 2, 1560), "MESAFE", font=f_l, fill=GRAYT)
        t = f"{hx:5.2f} m".replace(".", ",")
        d.text(((W - d.textlength(t, font=f_v)) / 2, 1598), t, font=f_v, fill=TXT)
        yw = d.textlength("YÜKSEKLİK", font=f_l)
        d.text((W - 70 - yw, 1560), "YÜKSEKLİK", font=f_l, fill=GRAYT)
        t = f"{hh:4.2f} m".replace(".", ",")
        d.text((W - 70 - d.textlength(t, font=f_v), 1598), t, font=f_v, fill=TXT)
        if onizle:
            img.save(f"/tmp/atis_onizle_{fi}.png")
        else:
            ff.stdin.write(img.tobytes())
    if onizle:
        return
    ff.stdin.close()
    ff.wait()
    ses_yaz(seg, veri, toplam, t0)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/atis_only.mp4", "-i", "/tmp/atis_ses.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", "-shortest", cikti], check=True)


def ses_yaz(seg, veri, toplam, tson):
    sr = 44100
    n = int(toplam * sr)
    rng = np.random.default_rng(5)
    out = np.zeros(n)

    def ekle(t0, dizi, g=1.0):
        i = int(t0 * sr)
        k = min(len(dizi), n - i)
        if k > 0 and i >= 0:
            out[i:i + k] += g * dizi[:k]

    def tik(f0, sure):
        x = np.arange(int(sure * sr)) / sr
        return np.sin(2 * np.pi * f0 * x) * np.exp(-x * 9 / sure)

    def vurus(f0, sure):
        x = np.arange(int(sure * sr)) / sr
        return np.sin(2 * np.pi * (f0 + 60 * np.exp(-x * 30)) * x) * np.exp(-x * 7 / sure)

    for (t_pre, ts, te, th), (vx, vy, T, R, hm) in zip(seg, veri):
        # atis: tok vurus + 'fiss' havasi
        ekle(ts - 0.01, vurus(95, 0.30), 1.0)
        x = np.arange(int(0.30 * sr)) / sr
        z = np.convolve(rng.standard_normal(len(x)), np.ones(8) / 8, mode="same") * np.exp(-x * 9)
        ekle(ts, z, 0.7)
        # ucus: hizla degisen ince ruzgar tonu + hava gurultusu
        dur = te - ts
        m = int(dur * sr)
        tt = np.arange(m) / sr * SLOW
        vyy = vy - G * tt
        v = np.hypot(vx, vyy)
        f = 330 + 14 * v
        faz = 2 * np.pi * np.cumsum(f) / sr
        zarf = np.sin(np.pi * np.arange(m) / m) ** 0.5
        ton = 0.07 * np.sin(faz) * zarf * (v / V0)
        gur = np.convolve(rng.standard_normal(m), np.ones(24) / 24, mode="same") * 0.35 * zarf * (v / V0)
        ekle(ts, ton + gur, 1.0)
        # inis
        ekle(te, vurus(70, 0.4), 1.0)
        ekle(te + 0.01, tik(280, 0.09), 0.5)
    # ikinci atis ayni yere dustu: iki notalik cani
    te2 = seg[1][2]
    for k, fr in enumerate((784, 988)):
        x = np.arange(int(0.5 * sr)) / sr
        ekle(te2 + 0.15 + 0.16 * k, np.sin(2 * np.pi * fr * x) * np.exp(-x * 5), 0.35)
    # en uzak: yukselen uclu cani
    te3 = seg[2][2]
    for k, fr in enumerate((784, 988, 1319)):
        x = np.arange(int(0.6 * sr)) / sr
        ekle(te3 + 0.12 + 0.15 * k, np.sin(2 * np.pi * fr * x) * np.exp(-x * 4.5), 0.4)
    x = np.arange(int(1.3 * sr)) / sr
    ekle(tson + 0.1, np.sin(2 * np.pi * 392 * x) * np.exp(-x * 2.5), 0.25)
    out = out / (np.abs(out).max() + 1e-9)
    rms = np.sqrt((out ** 2).mean())
    out = np.clip(out * (0.14 / max(rms, 1e-6)), -0.95, 0.95)
    w = wave.open("/tmp/atis_ses.wav", "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
    w.close()


if __name__ == "__main__":
    uret(sys.argv[1] if len(sys.argv) > 1 else "videolar/egik_atis_efekt.mp4")
