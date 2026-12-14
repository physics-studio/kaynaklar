"""Cizim paketlerinin kurulumunu dener ve her biriyle kucuk bir cikti uretir."""
import os, sys
os.makedirs("paket_test/cikti", exist_ok=True)
sonuc = []

def dene(ad, f):
    try:
        sonuc.append(f"OK    {ad}: {f()}")
    except Exception as e:
        sonuc.append(f"HATA  {ad}: {type(e).__name__}: {e}")

def t_cairo():
    import cairo
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 540, 960)
    c = cairo.Context(s)
    c.set_source_rgb(0.95, 0.92, 0.85); c.paint()
    c.set_source_rgb(0.8, 0.35, 0.1); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.arc(270, 480, 120, 0, 6.283); c.stroke()
    c.move_to(100, 800); c.curve_to(200, 700, 340, 900, 440, 780); c.stroke()
    s.write_to_png("paket_test/cikti/cairo.png")
    return "pycairo " + cairo.version

def t_pymunk():
    import pymunk
    sp = pymunk.Space(); sp.gravity = (0, -981)
    zemin = pymunk.Segment(sp.static_body, (-200, 0), (200, 0), 4); zemin.elasticity = 0.6; sp.add(zemin)
    govde = pymunk.Body(1, pymunk.moment_for_circle(1, 0, 20)); govde.position = (0, 300)
    sek = pymunk.Circle(govde, 20); sek.elasticity = 0.6; sp.add(govde, sek)
    for _ in range(120): sp.step(1 / 60)
    return f"pymunk {pymunk.version}, 2 sn sonra y={govde.position.y:.1f}"

def t_mpl():
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt, numpy as np
    t = np.linspace(0, 3, 200)
    plt.figure(figsize=(5, 3)); plt.plot(t, 5 * t, label="v=at"); plt.legend()
    plt.savefig("paket_test/cikti/mpl.png", dpi=100)
    return "matplotlib " + matplotlib.__version__

def t_manim():
    import subprocess
    r = subprocess.run(["manim", "-ql", "--media_dir", "paket_test/cikti/manim", "paket_test/manim_sahne.py", "Deneme"],
                       capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-400:])
    import glob
    return "manim cikti: " + ", ".join(glob.glob("paket_test/cikti/manim/videos/**/*.mp4", recursive=True))

for ad, f in [("cairo", t_cairo), ("pymunk", t_pymunk), ("matplotlib", t_mpl), ("manim", t_manim)]:
    dene(ad, f)
open("paket_test/cikti/SONUC.txt", "w").write("\n".join(sonuc) + "\n")
print("\n".join(sonuc))
