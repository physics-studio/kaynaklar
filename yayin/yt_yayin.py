"""YouTube Shorts'a ucretsiz otomatik yukleme: YouTube Data API v3 + GitHub Actions.
Takvim: yayin/yt_takvim.json (zaman Istanbul saati). Gizli bilgiler sadece GitHub Secrets'ta:
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. Kodda/depoda anahtar YOKTUR."""
import json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

TR = timezone(timedelta(hours=3))
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YOL = os.path.join(KOK, "yayin", "yt_takvim.json")
GECIKME_SAAT = 6


def erisim_tokeni():
    veri = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", veri, method="POST"), timeout=60) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"token HTTP {e.code}: {e.read().decode()[:300]}")


def yukle(token, oge):
    yol = os.path.join(KOK, oge["video"])
    boyut = os.path.getsize(yol)
    meta = {"snippet": {"title": oge["baslik"][:100], "description": oge.get("aciklama", ""), "tags": oge.get("etiketler", []), "categoryId": "27"},
            "status": {"privacyStatus": oge.get("gizlilik", "public"), "selfDeclaredMadeForKids": False}}
    req = urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                                 json.dumps(meta).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8",
                                          "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(boyut)})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            konum = r.headers["Location"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"baslat HTTP {e.code}: {e.read().decode()[:300]}")
    with open(yol, "rb") as f:
        req = urllib.request.Request(konum, f.read(), method="PUT", headers={"Content-Type": "video/mp4", "Content-Length": str(boyut)})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)["id"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"yukle HTTP {e.code}: {e.read().decode()[:300]}")


def main():
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        if not os.environ.get(k):
            sys.exit(f"{k} secret tanimli degil.")
    kuru = os.environ.get("KURU") == "1"
    takvim = json.load(open(YOL, encoding="utf-8"))
    simdi = datetime.now(TR)
    token = None
    for oge in takvim:
        if oge.get("durum") != "bekliyor":
            continue
        zaman = datetime.fromisoformat(oge["zaman"]).replace(tzinfo=TR)
        if zaman > simdi:
            continue
        if simdi - zaman > timedelta(hours=GECIKME_SAAT):
            oge["durum"] = "atlandi"
            continue
        print("yukleniyor:", oge["baslik"], oge["video"])
        if kuru:
            token = token or erisim_tokeni()   # kuru denemede yalnizca yetkiyi sina
            print("yetki tamam (kuru)")
            continue
        try:
            token = token or erisim_tokeni()
            oge["video_id"] = yukle(token, oge)
            oge["durum"] = "yayinlandi"
        except Exception as e:
            oge["durum"] = "hata"
            oge["hata"] = str(e)[:300]
            print("HATA:", e)
    json.dump(takvim, open(YOL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
