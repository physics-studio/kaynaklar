import os
import json
import base64
import asyncio
import textwrap
import subprocess
from datetime import datetime
import requests
from PIL import Image, ImageDraw, ImageFont
import edge_tts
from google import genai
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Ayarlar
MIN_STOK = 5
FOLDER_ID = os.environ["DRIVE_FOLDER_ID"]
GEMINI_KEY = os.environ["GEMINI_API_KEY"]
CREDS_JSON = json.loads(os.environ["GDRIVE_CREDENTIALS"])
WEBHOOK_URL = os.environ["DRIVE_WEBHOOK_URL"]

def drive_baglan():
    creds = service_account.Credentials.from_service_account_info(
        CREDS_JSON, scopes=["https://www.googleapis.com/auth/drive"]
    )
    return build("drive", "v3", credentials=creds)

def stok_say(service):
    query = f"'{FOLDER_ID}' in parents and trashed=false and mimeType contains 'video/'"
    results = service.files().list(q=query, fields="files(id, name)").execute()
    return len(results.get("files", []))

def senaryo_uret():
    client = genai.Client(api_key=GEMINI_KEY)
    prompt = (
        "Lise fiziği ve günlük hayattaki ilginç fizik olayları hakkında "
        "Instagram Reels, TikTok ve YouTube Shorts için 35 saniyelik akıcı bir video senaryosu yaz. "
        "Sadece seslendirilecek düz metni ver. Başlık, sahne tarifi, emoji veya yıldız işareti kullanma."
    )
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    return response.text.strip()

async def ses_uret(metin, cikti="ses.mp3"):
    communicate = edge_tts.Communicate(metin, "tr-TR-AhmetNeural")
    await communicate.save(cikti)

def gorsel_uret(metin, cikti="kare.png"):
    img = Image.new("RGB", (1080, 1920), color=(15, 23, 42))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    
    satirlar = textwrap.wrap(metin, width=32)
    y = 300
    for satir in satirlar[:22]:
        draw.text((100, y), satir, font=font, fill=(248, 250, 252))
        y += 62
    img.save(cikti)

def video_birlestir(gorsel="kare.png", ses="ses.mp3", cikti="video.mp4"):
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", gorsel, "-i", ses,
        "-c:v", "libx264", "-tune", "stillimage",
        "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p",
        "-shortest", cikti
    ]
    subprocess.run(cmd, check=True)

def drive_yukle(dosya_yolu):
    tarih = datetime.now().strftime("%Y%m%d_%H%M")
    dosya_adi = f"oto_video_{tarih}.mp4"
    with open(dosya_yolu, "rb") as f:
        icerik_b64 = base64.b64encode(f.read()).decode("utf-8")
    res = requests.post(
        WEBHOOK_URL,
        json={"ad": dosya_adi, "icerik": icerik_b64},
        timeout=120
    )
    res.raise_for_status()
    print(f"Başarıyla yüklendi: {dosya_adi}")

def main():
    service = drive_baglan()
    mevcut_stok = stok_say(service)
    print(f"Mevcut video stoku: {mevcut_stok}")

    if mevcut_stok >= MIN_STOK:
        print("Stok yeterli, yeni video üretilmedi.")
        return

    print("Stok azalmış, yeni video üretiliyor...")
    metin = senaryo_uret()
    asyncio.run(ses_uret(metin))
    gorsel_uret(metin)
    video_birlestir()
    drive_yukle("video.mp4")

if __name__ == "__main__":
    main()
