"""
Demo 2 — DOĞRU YÖNTEM

Üç düzeltme uygulanıyor:
1. Screenshot 1280x720'ye küçültülür (Claude 4.6 limitinin altı)
2. API'a 'metin önce, görsel sonra' sıra ile gönderilir
3. Geri ölçekleme Retina-aware: pyautogui mantıksal piksel kullanır,
   ImageGrab fiziksel piksel verir → ratio otomatik tespit edilir

Beklenen: tıklama tam butona düşer, sayfada 'TIKLANDI ✓' yazısı çıkar.
"""

import base64
import io
import sys
import time

import anthropic
import pyautogui
from dotenv import load_dotenv
from PIL import Image, ImageGrab

load_dotenv()

pyautogui.FAILSAFE = True

DISPLAY_W, DISPLAY_H = 1280, 720

print("[1/5] 3 saniye sonra screenshot alınacak. target.html'i önde tut...")
time.sleep(3)

screenshot = ImageGrab.grab()
phys_w, phys_h = screenshot.size
logical_w, logical_h = pyautogui.size()
retina = phys_w / logical_w
print(
    f"[2/5] Fiziksel: {phys_w}x{phys_h} | "
    f"Mantıksal: {logical_w}x{logical_h} | "
    f"Retina: {retina:.1f}x"
)

resized = screenshot.resize((DISPLAY_W, DISPLAY_H), Image.LANCZOS)
buffer = io.BytesIO()
resized.save(buffer, format="PNG")
b64 = base64.standard_b64encode(buffer.getvalue()).decode()
print(f"[3/5] Küçültüldü: {DISPLAY_W}x{DISPLAY_H} (Claude 4.6 limitinin altı)")

client = anthropic.Anthropic()

print("[4/5] Claude'a soruluyor (metin görselden ÖNCE)...")
response = client.beta.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    betas=["computer-use-2025-11-24"],
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Click the Submit button"},
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/png",
                    "data": b64,
                },
            },
        ],
    }],
    tools=[{
        "type": "computer_20251124",
        "name": "computer",
        "display_width_px": DISPLAY_W,
        "display_height_px": DISPLAY_H,
    }],
)

scale_x = logical_w / DISPLAY_W
scale_y = logical_h / DISPLAY_H

clicked = False
for block in response.content:
    if block.type == "tool_use" and block.name == "computer":
        action = block.input
        if action.get("action") == "left_click":
            api_x, api_y = action["coordinate"]
            screen_x = int(api_x * scale_x)
            screen_y = int(api_y * scale_y)
            print(
                f"[5/5] API koordinatı: ({api_x}, {api_y}) "
                f"→ Ekran (mantıksal): ({screen_x}, {screen_y})"
            )
            print("       2 saniye sonra tıklanacak. İptal: Cmd+C veya mouse sol-üst köşe")
            time.sleep(2)
            pyautogui.click(screen_x, screen_y)
            clicked = True
            break

if not clicked:
    print("[!] Claude tıklama isteği döndürmedi. Response içeriği:")
    for block in response.content:
        print(f"  - {block.type}: {block}")
    sys.exit(1)

print("\nBeklenen: tıklama TAM butona düştü. 'TIKLANDI ✓' yazısı sayfada görünüyor.")
