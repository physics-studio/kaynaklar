"""Instagram'a ucretsiz otomatik yayin: Instagram Graph API + GitHub Actions.
Takvim: yayin/takvim.json  (zaman Istanbul saati). Gizli bilgiler sadece GitHub Secrets'ta:
IG_USER_ID, IG_TOKEN. Kodda/depoda anahtar YOKTUR."""
import json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

API = "https://graph.facebook.com/v21.0"  # main() token turune gore graph.instagram.com a cevirir
TR = timezone(timedelta(hours=3))
YOL = os.path.join(os.path.dirname(__file__), "takvim.json")
GECIKME_SAAT = 6  # bundan eski kacmis yayinlar atlanir (toplu yayin olmasin)


def istek(yol, veri=None, yontem="POST"):
    url = f"{API}/{yol}"
    if yontem == "GET":
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(veri or {})
        req = urllib.request.Request(url)
    else:
        req = urllib.request.Request(url, urllib.parse.urlencode(veri or {}).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode()[:300]}")


def yayinla(ig, token, oge):
    p = {"access_token": token, "video_url": oge["video"]}
    if oge["tur"] == "story":
        p["media_type"] = "STORIES"
    else:
        p["media_type"] = "REELS"
        p["caption"] = oge.get("aciklama", "")
        p["share_to_feed"] = "true"
        if oge.get("kapak"):
            p["cover_url"] = oge["kapak"]
    kap = istek(f"{ig}/media", p)["id"]
    for _ in range(40):  # isleme bitene kadar bekle (en fazla ~10 dk)
        d = istek(kap, {"fields": "status_code", "access_token": token}, "GET")
        if d.get("status_code") == "FINISHED":
            break
        if d.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"isleme hatasi: {d}")
        time.sleep(15)
    else:
        raise RuntimeError("isleme zaman asimi")
    return istek(f"{ig}/media_publish", {"creation_id": kap, "access_token": token})["id"]


def dm_kurali_ekle(oge):
    """Reel yayinlaninca yorum->DM kuralini dm/kurallar.json'a yazar (Worker bu dosyayi okur).
    takvim ogesinde: "dm": {"ad": "yay", "baslik": "...", "kelime": "yay", "link": "https://..."}"""
    yol = os.path.join(os.path.dirname(YOL), "..", "dm", "kurallar.json")
    d = oge["dm"]
    try:
        kurallar = json.load(open(yol, encoding="utf-8"))
        kurallar = [k for k in kurallar if k.get("ad") != d["ad"]]
        kurallar.append({"ad": d["ad"], "baslik": d["baslik"], "kelime": d["kelime"], "media": [oge["medya_id"]], "link": d["link"]})
        json.dump(kurallar, open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("DM kurali eklendi:", d["ad"])
    except Exception as e:
        print("DM kurali eklenemedi:", e)


def main():
    ig, token = os.environ.get("IG_USER_ID"), os.environ.get("IG_TOKEN")
    if not ig or not token:
        sys.exit("IG_USER_ID / IG_TOKEN secret tanimli degil.")
    global API
    if token.startswith("IG"):  # Instagram Login tokeni (IGAA...) -> graph.instagram.com
        API = "https://graph.instagram.com/v21.0"
    kuru = os.environ.get("KURU") == "1"
    takvim = json.load(open(YOL, encoding="utf-8"))
    simdi = datetime.now(TR)
    for oge in takvim:
        if oge.get("durum") != "bekliyor":
            continue
        zaman = datetime.fromisoformat(oge["zaman"]).replace(tzinfo=TR)
        if zaman > simdi:
            continue
        if simdi - zaman > timedelta(hours=GECIKME_SAAT):
            oge["durum"] = "atlandi"
            continue
        print("yayinlaniyor:", oge["tur"], oge["video"])
        if kuru:
            continue
        try:
            oge["medya_id"] = yayinla(ig, token, oge)
            oge["durum"] = "yayinlandi"
            if oge.get("dm") and oge["tur"] == "reel":
                dm_kurali_ekle(oge)
        except Exception as e:
            oge["durum"] = "hata"
            oge["hata"] = str(e)[:300]
            print("HATA:", e)
    json.dump(takvim, open(YOL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
