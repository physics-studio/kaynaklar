# Physics Studio video fabrikası

`konular.json` içindeki konulardan defter tarzında 15 saniyelik fizik videoları üretir:
animasyon (Pillow) + Türkçe seslendirme (edge-tts) + montaj (ffmpeg).

## Kullanım
1. GitHub'da **Actions → Video fabrikası → Run workflow**.
2. Videolar `videolar/` klasörüne `<konu>.mp4` olarak, Instagram açıklaması `<konu>.txt` olarak düşer.
3. Yeni konu eklemek için `konular.json`'a aynı biçimde bir kayıt ekle.

Depoya anahtar, token veya şifre koyulmaz.
