"""Simulasyon videosu 9: Newton'un 2. yasasi. Surtunmesiz yuzeyde blok: F ve m degisince a = F/m.
Uc deney: (F=4 N, m=2 kg) -> a=2 ; (F=8 N, m=2 kg) -> a=4 ; (F=8 N, m=4 kg) -> a=2.  Kullanim: python sim_newton.py [cikti.mp4] (ONIZLE=1)"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import sim_video as sv
from sim_video import W, H, FPS, BG, INK, RED, ORANGE, TXT, GRAYT, GREEN, font, F_SERIF, F_SANS, F_MONO

SC_Y0, SC_Y1 = 560, 1240
YL = 1080                    # zemin cizgisi
X0 = 90                      # blok sol kenar baslangic
BW, BH = 150, 110
PXM = 62.0                   # px / m
SLOW = 0.8                   # fiziksel zaman / video zamani
DENEY = [(4.0, 2.0), (8.0, 2.0), (8.0, 4.0)]
INTRO, PH, HOLD, SON = 1.3, 3.0, 0.5, 3.4
PERIYOT = PH + HOLD
TOPLAM = INTRO + 3 * PERIYOT + SON
GHOST = 0.5


def faz(tv):
    """(deney indeksi, deney ici video zamani) ; intro/son icin None."""
    t = tv - INTRO
    if t < 0:
        return None, 0.0
    i = int(t // PERIYOT)
    if i >= 3:
        return None, 0.0
    return i, min(t - i * PERIYOT, PH)


def konum(F, m, u):
    a = F / m
    tp = SLOW * u
    return 0.5 * a * tp ** 2 * PXM, a * tp


def ok(d, p0, p1, renk, w=9):
    d.line([p0, p1], fill=renk, width=w)
    for s in (+1, -1):
        a = math.pi + s * 0.5
        d.line([p1, (p1[0] + 28 * math.cos(a), p1[1] + 28 * math.sin(a))], fill=renk, width=w)


def blok(d, x, m, golge=False):
    ton = (60, 105, 190) if m < 3 else (33, 52, 160)
    if golge:
        d.rectangle((x, YL - BH - 22, x + BW, YL - 22), outline=(170, 185, 225), width=3)
        return
    # tekerlekler
    for wx in (x + 32, x + BW - 32):
        d.ellipse((wx - 20, YL - 40, wx + 20, YL), fill=(44, 40, 36), outline=(255, 255, 255), width=3)
        d.ellipse((wx - 7, YL - 27, wx + 7, YL - 13), fill=(170, 166, 156))
    d.rectangle((x, YL - BH - 22, x + BW, YL - 22), fill=ton, outline=(255, 255, 255), width=4)
    d.rectangle((x + 6, YL - BH - 16, x + BW - 6, YL - BH + 4), fill=tuple(min(255, c + 45) for c in ton))
    f = font(F_SANS, 40)
    sm = f"{int(m)} kg"
    d.text((x + BW / 2 - d.textlength(sm, font=f) / 2, YL - BH / 2 - 42), sm, font=f, fill=(255, 255, 255))


def cetvel(d):
    for k in range(0, 15):
        xx = X0 + k * PXM
        if xx > W - 40:
            break
        uz = 22 if k % 2 == 0 else 12
        d.line([(xx, YL + 6), (xx, YL + 6 + uz)], fill=TXT, width=3)
        if k % 2 == 0:
            ft = font(F_SANS, 24)
            d.text((xx - d.textlength(str(k), font=ft) / 2, YL + 32), str(k), font=ft, fill=GRAYT)
    d.text((W - 90, YL + 32), "m", font=font(F_SANS, 24), fill=GRAYT)


RENK = [(60, 105, 190), RED, ORANGE]
PL = (590, 622, 1010, 842)      # grafik kutusu (x0, y0, x1, y1)
TMAX, VMAX = SLOW * PH, 10.0


def grafik(d, i, u):
    x0, y0, x1, y1 = PL
    d.rectangle((x0, y0, x1, y1), fill=(252, 249, 240), outline=(150, 146, 138), width=2)
    ft = font(F_SANS, 22)
    for tt in (0, 1, 2):
        xx = x0 + (x1 - x0) * tt / TMAX
        d.line([(xx, y1), (xx, y1 + 8)], fill=TXT, width=2)
        d.text((xx - 6, y1 + 10), str(tt), font=ft, fill=GRAYT)
    for vv in (0, 5, 10):
        yy = y1 - (y1 - y0) * vv / VMAX
        d.line([(x0 - 8, yy), (x0, yy)], fill=TXT, width=2)
        d.line([(x0, yy), (x1, yy)], fill=(232, 225, 207), width=1)
        d.text((x0 - 40, yy - 12), str(vv), font=ft, fill=GRAYT)
    d.text((x1 - 48, y1 + 34), "t (s)", font=ft, fill=GRAYT)
    d.text((x0 - 40, y0 - 34), "v (m/s)", font=ft, fill=GRAYT)
    if i is None and u < 0:
        return
    n_bitti = i if i is not None else 3
    for j in range(3):
        if j > n_bitti or (i is not None and j > i):
            continue
        F, m = DENEY[j]
        a = F / m
        uu = u if (i is not None and j == i) else PH
        tp = SLOW * uu
        ax, ay = x0, y1
        bx = x0 + (x1 - x0) * tp / TMAX
        by = y1 - (y1 - y0) * (a * tp) / VMAX
        w = 6 if j != 2 else 4
        if j == 2:
            segs = 14
            for sg in range(0, segs, 2):
                p0 = (ax + (bx - ax) * sg / segs, ay + (by - ay) * sg / segs)
                p1 = (ax + (bx - ax) * (sg + 1) / segs, ay + (by - ay) * (sg + 1) / segs)
                d.line([p0, p1], fill=RENK[j], width=w)
        else:
            d.line([(ax, ay), (bx, by)], fill=RENK[j], width=w)
        d.ellipse((bx - 7, by - 7, bx + 7, by + 7), fill=RENK[j])
        if uu >= PH - 0.01:
            lb = f"a={int(a)}"
            d.text((bx - 78 if j != 2 else bx - 78, by - 34 + (26 if j == 2 else 0)), lb, font=font(F_MONO, 28), fill=RENK[j])


def liste(d, i):
    ft = font(F_MONO, 27)
    d.text((48, 636), "DENEYLER", font=font(F_SANS, 24), fill=GRAYT)
    for j, (F, m) in enumerate(DENEY):
        a = F / m
        y = 684 + j * 62
        aktif = (i == j)
        if aktif:
            d.rectangle((40, y - 8, 540, y + 44), fill=(255, 238, 190))
        d.ellipse((54, y + 6, 74, y + 26), fill=RENK[j])
        d.text((90, y), f"F={int(F)} N  m={int(m)} kg  a={int(a)}", font=ft, fill=TXT)


def kare(tv, zemin, onizle=False):
    img = zemin.copy()
    d = ImageDraw.Draw(img)
    d.rectangle((24, SC_Y0, W - 24, SC_Y1), outline=INK, width=3)
    d.line([(24, YL), (W - 24, YL)], fill=TXT, width=5)
    cetvel(d)
    d.text((W / 2 - 150, SC_Y1 - 46), "sürtünmesiz yüzey", font=font(F_SANS, 26), fill=GRAYT)
    i, u = faz(tv)
    grafik(d, i if i is not None else (None), u if i is not None else (PH if tv >= INTRO else -1))
    liste(d, i)
    sv.aralikli(d, (W / 2, 180), "PHYSICS STUDIO", font(F_SANS, 24), (150, 146, 138), 10)
    if i is None:
        F, m = DENEY[0] if tv < INTRO else DENEY[2]
        xo = 0.0
        bx = X0
        if tv >= INTRO:  # son sahne: son denemenin bitis konumu
            xo, _ = konum(F, m, PH)
            bx = X0 + xo
        blok(d, bx, m)
    else:
        F, m = DENEY[i]
        xo, v = konum(F, m, u)
        # hayalet konumlar
        k = 1
        while k * GHOST <= u:
            gx, _ = konum(F, m, k * GHOST)
            blok(d, X0 + gx, m, golge=True)
            k += 1
        bx = X0 + xo
        blok(d, bx, m)
        # kuvvet oku (blogun onunden itiyor: soldan, blok yonunde)
        L = 60 + F * 14
        ok(d, (bx - L - 10, YL - BH / 2 - 22), (bx - 10, YL - BH / 2 - 22), RED)
        d.text((max(40, bx - L - 10), YL - BH - 82), f"F = {int(F)} N", font=font(F_MONO, 36), fill=RED)
        vl = v * 12
        if vl > 8:
            ok(d, (bx + BW / 2, YL - BH - 44), (bx + BW / 2 + vl, YL - BH - 44), GREEN, w=7)
            d.text((bx + BW / 2 + vl + 14, YL - BH - 64), "v", font=font(F_SERIF, 40), fill=GREEN)
    if tv < INTRO:
        b, al = "Kuvvet iki katına çıkınca ivme?", "Newton'un 2. yasasını sürtünmesiz yüzeyde deneyelim."
        eq = r"$F=m\,a$"
    elif i is not None:
        F, m = DENEY[i]
        a = F / m
        if i == 0:
            b, al = "F = 4 N, m = 2 kg", "İvme a = F / m = 2 m/s²"
        elif i == 1:
            b, al = "Kuvvet iki katına çıktı", "Kütle sabit, F iki katı olunca a da iki katı: 4 m/s²"
        else:
            b, al = "Kütle iki katına çıktı", "Kuvvet sabit, m iki katı olunca a yarıya iner: 2 m/s²"
        eq = r"$a=\dfrac{F}{m}$"
    else:
        b, al = "a = F / m", "İvme kuvvetle doğru, kütleyle ters orantılıdır."
        eq = r"$a=\dfrac{F}{m}$"
    if onizle:
        sv._son_b[0], sv._son_b[1] = b, tv - 1.0
    sv.metin_blok(img, d, b, al, tv)
    im = sv.eq_img(eq, 920, TXT, 110)
    img.paste(im, ((W - im.width) // 2, 1440 - im.height // 2), im)
    # canli degerler
    if i is None:
        Fv, mv = DENEY[0] if tv < INTRO else DENEY[2]
    else:
        Fv, mv = DENEY[i]
    av = Fv / mv
    f_l, f_v = font(F_SANS, 24), font(F_MONO, 50)
    d.text((70, 1530), "KUVVET F", font=f_l, fill=GRAYT)
    d.text((70, 1566), f"{int(Fv)} N", font=f_v, fill=TXT)
    t1 = "KÜTLE m"
    d.text((W / 2 - d.textlength(t1, font=f_l) / 2, 1530), t1, font=f_l, fill=GRAYT)
    t1v = f"{int(mv)} kg"
    d.text((W / 2 - d.textlength(t1v, font=f_v) / 2, 1566), t1v, font=f_v, fill=TXT)
    t2 = "İVME a"
    d.text((W - 70 - d.textlength(t2, font=f_l), 1530), t2, font=f_l, fill=GRAYT)
    t = f"{av:3.1f} m/s²".replace(".", ",")
    d.text((W - 70 - d.textlength(t, font=f_v), 1566), t, font=f_v, fill=RED if i is not None or tv > INTRO else TXT)
    return img


def uret(cikti):
    onizle = os.environ.get("ONIZLE") == "1"
    n = int(TOPLAM * FPS)
    zemin = sv.arka_plan()
    kareler = range(n) if not onizle else [int(x * FPS) for x in (0.7, INTRO + 2.5, INTRO + PERIYOT + 2.5, INTRO + 2 * PERIYOT + 2.5, TOPLAM - 1.0)]
    if not onizle:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/newton_only.mp4"], stdin=subprocess.PIPE)
    for fi in kareler:
        img = kare(fi / FPS, zemin, onizle)
        if onizle:
            img.save(f"/tmp/newton_onizle_{fi}.png")
        else:
            ff.stdin.write(img.tobytes())
    if onizle:
        return
    ff.stdin.close()
    ff.wait()
    ses_yaz()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/newton_only.mp4", "-i", "/tmp/newton_ses.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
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
    for i, (F, m) in enumerate(DENEY):
        t0 = INTRO + i * PERIYOT
        a = F / m
        mm = int(PH * sr)
        x = np.arange(mm) / sr
        v = a * SLOW * x            # hiz ~ video zamaniyla dogru orantili
        fr = 220 + 70 * v
        faz_ = 2 * np.pi * np.cumsum(fr) / sr
        zarf = np.minimum(1.0, x / 0.05) * np.minimum(1.0, (PH - x) / 0.15)
        ekle(t0, np.sin(faz_) * zarf, 0.35)
        k = 1
        while k * GHOST <= PH:
            ekle(t0 + k * GHOST, np.sin(2 * np.pi * 900 * xx) * np.exp(-xx * 80), 0.3)
            k += 1
    for kk, f0 in enumerate((659, 784)):
        yy = np.arange(int(0.55 * sr)) / sr
        ekle(INTRO + 3 * PERIYOT + 0.2 + 0.17 * kk, np.sin(2 * np.pi * f0 * yy) * np.exp(-yy * 5), 0.4)
    out = out / (np.abs(out).max() + 1e-9)
    rms = np.sqrt((out ** 2).mean())
    out = np.clip(out * (0.14 / max(rms, 1e-6)), -0.95, 0.95)
    w = wave.open("/tmp/newton_ses.wav", "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
    w.close()


if __name__ == "__main__":
    uret(sys.argv[1] if len(sys.argv) > 1 else "videolar/newton_efekt.mp4")
