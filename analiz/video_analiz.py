"""Videoyu 'gormek' icin kare tablosu (contact sheet) uretir. Kullanim: python analiz/video_analiz.py video.mp4 [kare_sayisi]"""
import os, subprocess, sys
from PIL import Image


def tablo(yol, adet=12, cikti="analiz/cikti"):
    os.makedirs(cikti, exist_ok=True)
    sure = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yol], capture_output=True, text=True).stdout)
    ims = []
    for i in range(adet):
        t = sure * (i + 0.5) / adet
        tmp = f"/tmp/_k{i}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", yol, "-frames:v", "1", "-vf", "scale=270:-1", tmp], check=True)
        ims.append(Image.open(tmp))
    w, h = ims[0].size
    sut = 6
    sat = (adet + sut - 1) // sut
    sh = Image.new("RGB", (w * sut, h * sat))
    for i, im in enumerate(ims):
        sh.paste(im, ((i % sut) * w, (i // sut) * h))
    p = os.path.join(cikti, os.path.splitext(os.path.basename(yol))[0] + "_kareler.png")
    sh.save(p)
    print(p)


if __name__ == "__main__":
    tablo(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 12)
