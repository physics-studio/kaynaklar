"""Newton karikaturu: konusurken agzi sese gore acilir, degnegiyle ekrani gosterir."""
import math
from PIL import Image, ImageDraw

S = 3  # kucultulerek cizilir (kenar yumusatma)
LW, LH = 400, 520
OX = 360  # degnek sola tasabilsin diye sol bosluk
SKIN = (241, 204, 172)
WIG = (246, 246, 250)
WIGK = (196, 198, 212)
COAT = (34, 48, 108)
COATK = (22, 32, 80)


def _daire(d, cx, cy, r, fill, outline=None, w=3):
    d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=fill, outline=outline, width=w * S)


def newton_katman(agiz, t, gosterim=1.0):
    """LWxLH RGBA katman dondurur. agiz: 0..1 agiz acikligi, t: 0..1 video orani."""
    im = Image.new("RGBA", (LW * S, LH * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bob = 3 * math.sin(t * 60)
    # govde
    d.polygon([(60 * S, LH * S), (340 * S, LH * S), (300 * S, (335 + bob) * S), (100 * S, (335 + bob) * S)], fill=COAT)
    d.line([(200 * S, (350 + bob) * S), (200 * S, LH * S)], fill=COATK, width=3 * S)
    for by in (400, 440, 480):
        _daire(d, 214, by + bob, 5, (212, 175, 70))
    # boyunluk
    d.polygon([(160 * S, (322 + bob) * S), (240 * S, (322 + bob) * S), (222 * S, (395 + bob) * S), (178 * S, (395 + bob) * S)],
              fill=(250, 250, 252), outline=(205, 205, 215))
    # peruk (arka)
    for cx, cy, r in [(112, 205, 44), (100, 262, 46), (118, 322, 40), (288, 205, 44), (300, 262, 46), (282, 322, 40),
                      (150, 140, 44), (200, 125, 46), (250, 140, 44)]:
        _daire(d, cx, cy + bob, r, WIG, WIGK)
    # kafa
    _daire(d, 200, 235 + bob, 84, SKIN, (205, 160, 130))
    # perukun on kivircik
    for cx, cy, r in [(130, 168, 30), (170, 150, 30), (230, 150, 30), (270, 168, 30)]:
        _daire(d, cx, cy + bob, r, WIG, WIGK)
    # yanaklar
    _daire(d, 148, 268 + bob, 16, (236, 160, 150))
    _daire(d, 252, 268 + bob, 16, (236, 160, 150))
    # gozler (baktigi yon: sol ust)
    for ex in (168, 232):
        _daire(d, ex, 228 + bob, 15, (255, 255, 255), (150, 120, 100), 2)
        _daire(d, ex - 4, 225 + bob, 7, (30, 30, 40))
    kas = -4 * agiz
    for ex, sg in ((168, 1), (232, -1)):
        d.line([((ex - 20) * S, (204 + kas + 3 * sg * 0) * S), ((ex + 18) * S, (200 + kas - 4 * sg) * S)],
               fill=(120, 120, 130), width=5 * S)
    # burun
    d.ellipse((188 * S, 242 * S + bob * S, 214 * S, 276 * S + bob * S), fill=(228, 180, 150))
    # agiz
    mh = 5 + 30 * agiz
    d.ellipse((172 * S, (292 - mh / 2 + bob) * S, 228 * S, (292 + mh / 2 + bob) * S), fill=(120, 30, 40), outline=(90, 20, 30), width=2 * S)
    if agiz > 0.35:
        d.ellipse((186 * S, (292 + mh / 4 + bob) * S, 214 * S, (292 + mh / 2 - 1 + bob) * S), fill=(220, 100, 110))
    # kol + degnek (sol uste isaret): genis tuvale tasinir
    tuval = Image.new("RGBA", ((LW + OX) * S, LH * S), (0, 0, 0, 0))
    tuval.paste(im, (OX * S, 0))
    d = ImageDraw.Draw(tuval)
    el = (62 + OX, 318 + bob)
    omuz = (112 + OX, 352 + bob)
    d.line([omuz[0] * S, omuz[1] * S, el[0] * S, el[1] * S], fill=COAT, width=46 * S)
    _daire(d, el[0], el[1], 23, COAT)
    a = math.radians(226 + 7 * math.sin(t * 48))
    L = 300
    tip = (el[0] + L * math.cos(a), el[1] + L * math.sin(a))
    d.line([el[0] * S, (el[1] - 4) * S, tip[0] * S, tip[1] * S], fill=(120, 80, 40), width=9 * S)
    _daire(d, tip[0], tip[1], 8, (214, 60, 50))
    _daire(d, el[0] - 4, el[1] - 6, 16, SKIN, (205, 160, 130))
    im = tuval
    return im.resize((LW + OX, LH), Image.LANCZOS)


def newton_koy(img, x, y, agiz, t, olcek=0.95, giris=1.0):
    """Newton'u img uzerine (x,y) sol-ust kose olacak sekilde yerlestirir. giris: 0..1 sagdan kayarak giris."""
    k = newton_katman(agiz, t)
    w, h = int((LW + OX) * olcek), int(LH * olcek)
    k = k.resize((w, h), Image.LANCZOS)
    kayma = int((1 - min(1.0, giris)) * 620)
    img.paste(k, (x - int(OX * olcek) + kayma, y), k)
