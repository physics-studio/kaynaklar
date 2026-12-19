"""Simulasyon videosu 8: Duzgun cembersel hareket. Ipli top: hiz teget, kuvvet merkeze. Ip kopunca top teget gider.
F = m v^2 / r  (m=2 kg, r=1,5 m, T=3 s -> v=3,14 m/s, F=13,2 N).  Kullanim: python sim_cembersel.py [cikti.mp4]  (ONIZLE=1)"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import sim_video as sv
from sim_video import W, H, FPS, BG, INK, RED, ORANGE, TXT, GRAYT, GREEN, font, F_SERIF, F_SANS, F_MONO

SC_Y0, SC_Y1 = 560, 1240
CX, CY = W // 2, 900
R = 250                     # px
PXM = R / 1.5               # px / m
MK, RM = 2.0, 1.5
TV = 3.6                    # video periyodu (s) (gercek T=3 s, hafif yavas)
OM = 2 * math.pi / TV
INTRO, A, SON_UC = 1.3, 7.2, 3.6
TC = INTRO + A              # ip kopma ani (top en ustte)
TOPLAM = INTRO + A + SON_UC
VM = 2 * math.pi * RM / 3.0           # 3,14 m/s
FM = MK * VM ** 2 / RM                # 13,16 N
AM = VM ** 2 / RM


def theta(t):
    return math.pi / 2 + OM * (min(t, TC) - INTRO)


def top_konum(t):
    if t <= TC:
        th = theta(t)
        return CX + R * math.cos(th), CY - R * math.sin(th)
    vpx = OM * R
    return CX - vpx * (t - TC), CY - R


def ok(d, p0, p1, renk, w=7):
    d.line([p0, p1], fill=renk, width=w)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for s in (+1, -1):
        a = ang + math.pi + s * 0.45
        d.line([p1, (p1[0] + 26 * math.cos(a), p1[1] + 26 * math.sin(a))], fill=renk, width=w)


def top_ciz(img, d, x, y):
    # golge + gradyan hissi
    d.ellipse((x - 22, y - 8, x + 34, y + 38), fill=(214, 206, 186))
    d.ellipse((x - 28, y - 28, x + 28, y + 28), fill=(255, 255, 255))
    d.ellipse((x - 25, y - 25, x + 25, y + 25), fill=INK)
    d.ellipse((x - 15, y - 17, x - 3, y - 7), fill=(150, 168, 236))


def kare(tv, zemin, onizle=False):
    img = zemin.copy()
    d = ImageDraw.Draw(img)
    d.rectangle((24, SC_Y0, W - 24, SC_Y1), outline=INK, width=3)
    # kutupsal izgara
    for rr in (R * 1 / 3, R * 2 / 3):
        d.ellipse((CX - rr, CY - rr, CX + rr, CY + rr), outline=(226, 219, 200), width=2)
    for k in range(8):
        a = k * math.pi / 4
        d.line([(CX, CY), (CX + (R + 40) * math.cos(a), CY - (R + 40) * math.sin(a))], fill=(226, 219, 200), width=2)
    # yorunge
    d.ellipse((CX - R, CY - R, CX + R, CY + R), outline=(150, 168, 224), width=4)
    d.ellipse((CX - 11, CY - 11, CX + 11, CY + 11), fill=TXT)
    x, y = top_konum(tv)
    kopti = tv > TC
    # sabit referans hiz oklari (hiz yonu degisir, buyukluk ayni)
    if INTRO < tv < TC + 0.3:
        for kk in range(4):
            th = kk * math.pi / 2
            px, py = CX + R * math.cos(th), CY - R * math.sin(th)
            vx, vy = -math.sin(th), -math.cos(th)
            ok(d, (px, py), (px + vx * 90, py + vy * 90), (170, 214, 190), w=5)
            d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(170, 214, 190))
    # iz (solan yay)
    if not kopti:
        for j in range(26, 0, -1):
            tj = tv - j * 0.035
            xj, yj = top_konum(tj)
            f = 1 - j / 27
            col = tuple(int(BG[i] + (INK[i] - BG[i]) * f * 0.8) for i in range(3))
            rr = 4 + 9 * f
            d.ellipse((xj - rr, yj - rr, xj + rr, yj + rr), fill=col)
    # ip
    if not kopti:
        d.line([(CX, CY), (x, y)], fill=(120, 96, 60), width=6)
        mx, my = CX + (x - CX) * 0.3, CY + (y - CY) * 0.3
        nx, ny = (y - CY) / R, -(x - CX) / R
        lab = "r = 1,5 m"
        f = font(F_SANS, 30)
        d.text((mx + nx * 46 - d.textlength(lab, font=f) / 2, my + ny * 46 - 16), lab, font=f, fill=(96, 76, 40))
    else:
        d.line([(CX, CY), (CX, CY - R * max(0.0, 1 - (tv - TC) / 0.25))], fill=(120, 96, 60), width=6)
        # teget iz ve stroboskopik toplar
        for sx in range(int(x), int(CX) + 1, 28):
            d.line([(sx, CY - R), (min(sx + 14, CX), CY - R)], fill=RED, width=4)
        k = 1
        while k * 0.2 < tv - TC:
            gx, gy = top_konum(TC + (tv - TC) - 0 - ((tv - TC) - k * 0.2) * 0 - 0) if False else (CX - OM * R * k * 0.2, CY - R)
            if 40 < gx < W - 40:
                d.ellipse((gx - 22, gy - 22, gx + 22, gy + 22), outline=(150, 168, 224), width=3)
            k += 1
    # vektorler
    if not kopti:
        th = theta(tv)
        vx, vy = -math.sin(th), -math.cos(th)
        ok(d, (x, y), (x + vx * 150, y + vy * 150), GREEN)
        nx, ny = (CX - x) / R, (CY - y) / R
        ok(d, (x, y), (x + nx * 120, y + ny * 120), RED)
        d.text((x + vx * 150 + 14, y + vy * 150 - 20), "v", font=font(F_SERIF, 46), fill=GREEN)
        d.text((x + nx * 120 + 16, y + ny * 120 - 14), "F", font=font(F_SERIF, 46), fill=RED)
    else:
        ok(d, (x, y), (x - 150, y), GREEN)
        d.text((x - 150 + 8, y - 58), "v", font=font(F_SERIF, 46), fill=GREEN)
    if SC_Y0 + 30 < y < SC_Y1 - 30 and 50 < x < W - 50:
        top_ciz(img, d, x, y)
    # sahne ici bilgi kutusu
    fs = font(F_MONO, 28)
    d.text((54, SC_Y1 - 84), "v = 2πr / T", font=fs, fill=GRAYT)
    d.text((54, SC_Y1 - 48), "a = v² / r = 6,58 m/s²", font=fs, fill=GRAYT)
    d.text((W - 54 - d.textlength("● hız  ● kuvvet", font=fs), SC_Y0 + 20), "", font=fs, fill=GRAYT)
    lg = font(F_SANS, 28)
    d.ellipse((W - 330, SC_Y0 + 28, W - 310, SC_Y0 + 48), fill=GREEN)
    d.text((W - 298, SC_Y0 + 20), "hız (teğet)", font=lg, fill=GRAYT)
    d.ellipse((W - 330, SC_Y0 + 70, W - 310, SC_Y0 + 90), fill=RED)
    d.text((W - 298, SC_Y0 + 62), "kuvvet (merkeze)", font=lg, fill=GRAYT)
    sv.aralikli(d, (W / 2, 180), "PHYSICS STUDIO", font(F_SANS, 24), (150, 146, 138), 10)
    if tv < INTRO:
        b, al = "Çembersel harekette hız sabit mi?", "Büyüklük sabit, yönü sürekli değişir."
        eq = r"$v=\dfrac{2\pi r}{T}$"
    elif tv < TC:
        b, al = "Hız teğet, kuvvet merkeze", "İp gerilmesi topu sürekli merkeze çeker."
        eq = r"$F=\dfrac{m\,v^2}{r}$"
    elif tv < TC + 1.6:
        b, al = "İp kopunca top teğet gider", "Merkeze çeken kuvvet yok, top düz gider."
        eq = r"$F=0\ \Rightarrow\ \mathrm{d\ddot{u}z\ gider}$"
    else:
        b, al = "Merkezcil kuvvet yönü değiştirir", "Hızın büyüklüğünü değil, yönünü değiştirir."
        eq = r"$F_c=\dfrac{m\,v^2}{r}$"
    if onizle:
        sv._son_b[0], sv._son_b[1] = b, tv - 1.0
    sv.metin_blok(img, d, b, al, tv)
    im = sv.eq_img(eq, 920, TXT, 110)
    img.paste(im, ((W - im.width) // 2, 1440 - im.height // 2), im)
    f_l, f_v = font(F_SANS, 24), font(F_MONO, 50)
    d.text((70, 1530), "HIZ v", font=f_l, fill=GRAYT)
    d.text((70, 1566), f"{VM:4.2f} m/s".replace(".", ","), font=f_v, fill=TXT)
    t2 = "MERKEZE KUVVET F"
    d.text((W - 70 - d.textlength(t2, font=f_l), 1530), t2, font=f_l, fill=GRAYT)
    t = "0 N" if kopti else f"{FM:4.1f} N".replace(".", ",")
    d.text((W - 70 - d.textlength(t, font=f_v), 1566), t, font=f_v, fill=RED)
    sm = "m = 2 kg · r = 1,5 m · T = 3 s"
    ff = font(F_MONO, 30)
    d.text((W / 2 - d.textlength(sm, font=ff) / 2, 1660), sm, font=ff, fill=GRAYT)
    return img


def uret(cikti):
    onizle = os.environ.get("ONIZLE") == "1"
    n = int(TOPLAM * FPS)
    zemin = sv.arka_plan()
    kareler = range(n) if not onizle else [int(x * FPS) for x in (0.7, INTRO + 0.9, INTRO + 2.2, TC + 0.5, TC + 1.2, TOPLAM - 0.5)]
    if not onizle:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "/tmp/cembersel_only.mp4"], stdin=subprocess.PIPE)
    for fi in kareler:
        img = kare(fi / FPS, zemin, onizle)
        if onizle:
            img.save(f"/tmp/cembersel_onizle_{fi}.png")
        else:
            ff.stdin.write(img.tobytes())
    if onizle:
        return
    ff.stdin.close()
    ff.wait()
    ses_yaz()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/cembersel_only.mp4", "-i", "/tmp/cembersel_ses.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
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

    # top her ceyrek turda tik (yuksek ton: ust nokta)
    xx = np.arange(int(0.06 * sr)) / sr
    k = 0
    while INTRO + k * TV / 4 < TC - 0.01:
        f0 = 880 if k % 4 == 0 else 520
        ekle(INTRO + k * TV / 4, np.sin(2 * np.pi * f0 * xx) * np.exp(-xx * 70), 0.35)
        k += 1
    # ip kopma: kisa gurultu + dusen ton
    rng = np.random.default_rng(3)
    m = int(0.18 * sr)
    x = np.arange(m) / sr
    ekle(TC, rng.standard_normal(m) * np.exp(-x * 28), 0.45)
    m2 = int(0.5 * sr)
    x2 = np.arange(m2) / sr
    faz = 2 * np.pi * np.cumsum(700 - 450 * x2 / 0.5) / sr
    ekle(TC, np.sin(faz) * np.exp(-x2 * 6), 0.4)
    for kk, f0 in enumerate((659, 784)):
        yy = np.arange(int(0.55 * sr)) / sr
        ekle(TC + 2.2 + 0.17 * kk, np.sin(2 * np.pi * f0 * yy) * np.exp(-yy * 5), 0.4)
    out = out / (np.abs(out).max() + 1e-9)
    rms = np.sqrt((out ** 2).mean())
    out = np.clip(out * (0.14 / max(rms, 1e-6)), -0.95, 0.95)
    w = wave.open("/tmp/cembersel_ses.wav", "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
    w.close()


if __name__ == "__main__":
    uret(sys.argv[1] if len(sys.argv) > 1 else "videolar/cembersel_efekt.mp4")
