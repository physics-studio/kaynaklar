"""Yayin bekcisi: GitHub zamanlayicisi saatlerce gecikebildigi icin, sirada yakin bir
video varsa calisma acik kalip saatini bekler. Sure yetmezse bir sonraki calismayi kendisi baslatir."""
import json, os, subprocess, sys, time
from datetime import datetime, timedelta, timezone

TR = timezone(timedelta(hours=3))
YOL = os.path.join("yayin", "takvim.json")
PENCERE = timedelta(hours=5, minutes=30)  # bir calismanin acik kaldigi en uzun sure (GitHub siniri 6 saat)
ZINCIR = timedelta(hours=8)               # pencere bitiminden bu kadar sonrasina kadar video varsa devret
UYKU = 600                                # takvim degisikligini gormek icin en gec 10 dakikada bir uyan


def calistir(*a):
    return subprocess.run(a).returncode


def siradaki(simdi):
    z = [datetime.fromisoformat(o["zaman"]).replace(tzinfo=TR)
         for o in json.load(open(YOL, encoding="utf-8")) if o.get("durum") == "bekliyor"]
    z = [t for t in z if t > simdi]
    return min(z) if z else None


def kaydet():
    calistir("git", "add", "yayin/takvim.json", "dm/kurallar.json")
    if calistir("git", "diff", "--cached", "--quiet") == 0:
        return
    if calistir("git", "commit", "-qm", "Yayin durumu guncellendi"):
        sys.exit("commit basarisiz")
    for _ in range(5):
        if calistir("git", "pull", "--rebase", "-q") == 0 and calistir("git", "push", "-q") == 0:
            return
        time.sleep(20)
    sys.exit("durum kaydedilemedi; cift yayin olmasin diye duruyorum")


def main():
    bitis = datetime.now(TR) + PENCERE
    while True:
        if calistir("git", "pull", "--rebase", "-q"):
            sys.exit("depo guncellenemedi")
        if calistir(sys.executable, "yayin/yayin.py"):
            sys.exit("yayin.py hata verdi")
        if os.environ.get("KURU") == "1":
            return
        kaydet()
        simdi = datetime.now(TR)
        sonraki = siradaki(simdi)
        if sonraki is None:
            return
        if sonraki > bitis:
            if sonraki - bitis <= ZINCIR:
                time.sleep(max(0, (bitis - datetime.now(TR)).total_seconds()))
                calistir("gh", "workflow", "run", "instagram_yayin.yml", "--ref", "main", "-f", "kuru=false")
            return
        bekle = min((sonraki - simdi).total_seconds() + 5, UYKU)
        print(f"siradaki: {sonraki:%d.%m %H:%M}, {bekle:.0f} sn bekleniyor", flush=True)
        time.sleep(bekle)


if __name__ == "__main__":
    main()
