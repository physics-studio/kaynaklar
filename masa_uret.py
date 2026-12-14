#!/usr/bin/env python3
"""Gemini ile koyu calisma masasi fotografi uretir (arkaplan_masa.png). Basarisizsa cikis kodu 1."""
import base64, json, os, sys, urllib.request

anahtar = os.environ.get("GEMINI_API_KEY", "").strip()
if not anahtar:
    sys.exit("GEMINI_API_KEY yok")
istem = ("Photorealistic top-down photo of a dark moody study desk in warm lamplight, vertical 9:16. "
         "The CENTER of the image is completely empty dark desk surface (nothing in the middle 60% of the frame). "
         "Props only near the edges and corners: a navy coffee mug without any text, round glasses, "
         "a scientific calculator, a fountain pen, a ruler, a hardcover book. "
         "Dark charcoal desk, subtle orange accent light. No text, no letters, no logos, no paper in the center.")
for model in ("gemini-2.5-flash-image", "gemini-2.0-flash-preview-image-generation"):
    govde = json.dumps({"contents": [{"parts": [{"text": istem}]}],
                        "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]}}).encode()
    r = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=govde, headers={"Content-Type": "application/json", "x-goog-api-key": anahtar})
    try:
        with urllib.request.urlopen(r, timeout=180) as f:
            veri = json.load(f)
        for p in veri["candidates"][0]["content"]["parts"]:
            if "inlineData" in p:
                open("arkaplan_masa.png", "wb").write(base64.b64decode(p["inlineData"]["data"]))
                print("masa uretildi:", model)
                sys.exit(0)
        print("gorsel yok:", model)
    except Exception as e:
        print("hata", model, type(e).__name__, getattr(e, "code", ""))
sys.exit(1)
