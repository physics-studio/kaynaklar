"""Ses/video analiz araci (acik kaynak: numpy, matplotlib, ffmpeg). Sesi 'duymak' yerine olcer ve resmeder:
spektrogram PNG, ses seviyesi zaman cizgisi, vurus (onset) sayisi, tahmini tempo, frekans merkezi.
Kullanim: python analiz/ses_analiz.py dosya.mp4|mp3 [cikti_klasoru]"""
import os, subprocess, sys
import numpy as np


def oku(yol, sr=16000, sn=None):
    kom = ["ffmpeg", "-v", "error", "-i", yol, "-vn", "-ac", "1", "-ar", str(sr)]
    if sn:
        kom += ["-t", str(sn)]
    r = subprocess.run(kom + ["-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(r, dtype=np.int16).astype(float) / 32768, sr


def analiz(yol, cikti="analiz/cikti"):
    os.makedirs(cikti, exist_ok=True)
    x, sr = oku(yol)
    ad = os.path.splitext(os.path.basename(yol))[0]
    hop = 512
    n = len(x) // hop
    fr = x[: n * hop].reshape(n, hop)
    rms = np.sqrt((fr ** 2).mean(1)) + 1e-9
    db = 20 * np.log10(rms)
    # vurus tespiti: enerji artisi
    d = np.diff(rms, prepend=rms[0])
    esik = d.mean() + 2 * d.std()
    on = np.where((d > esik) & (np.roll(d, 1) <= esik))[0]
    tempo = None
    if len(on) > 4:
        ar = np.diff(on) * hop / sr
        ar = ar[(ar > 0.25) & (ar < 1.5)]
        if len(ar):
            tempo = 60 / np.median(ar)
    S = np.abs(np.fft.rfft(x[: sr * 10])) if len(x) >= sr * 10 else np.abs(np.fft.rfft(x))
    f = np.fft.rfftfreq(len(S) * 2 - 2, 1 / sr)[: len(S)]
    ozet = dict(sure_sn=round(len(x) / sr, 2), ort_db=round(float(db.mean()), 1), tepe_db=round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1),
                frekans_merkezi_hz=int((S * f).sum() / (S.sum() + 1e-9)), vurus_sayisi=int(len(on)), tahmini_tempo_bpm=None if tempo is None else round(tempo))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 1, figsize=(10, 6), dpi=110)
    ax[0].plot(np.arange(n) * hop / sr, db, lw=0.8)
    ax[0].set_ylabel("dB")
    ax[0].set_title(ad)
    nfft = 1024
    k = (len(x) - nfft) // 256
    idx = np.arange(nfft)[None, :] + 256 * np.arange(k)[:, None]
    sp = np.abs(np.fft.rfft(x[idx] * np.hanning(nfft), axis=1)).T
    ax[1].imshow(20 * np.log10(sp + 1e-6), origin="lower", aspect="auto", extent=[0, len(x) / sr, 0, sr / 2], vmin=-90, vmax=-20)
    ax[1].set_ylabel("Hz")
    ax[1].set_ylim(0, 6000)
    ax[1].set_xlabel("sn")
    fig.tight_layout()
    p = os.path.join(cikti, ad + "_spektrogram.png")
    fig.savefig(p)
    plt.close(fig)
    print(ozet, p)
    return ozet


if __name__ == "__main__":
    analiz(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "analiz/cikti")
