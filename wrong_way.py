"""
Demo 1 — YANLIŞ YÖNTEM

Native çözünürlükte screenshot gönderir.
API limiti aşılırsa içeride sessizce küçültülür.
Claude küçültülmüş görüntüye bakar, koordinatları o uzaya göre verir.
Bu kod ise native koordinatlara tıklar → tıklama butonun yanına düşer.

Kayma demosunu görsel olarak vurgulamak için:
- Tarayıcıyı full screen aç (target.html)
- 4K ekran ideal, 1920x1080 yeterli
- Buton küçük olsun (gerekirse Cmd + "-" ile zoom out)
"""

import base64
import io
import sys
import time

import anthropic
import pyautogui
from dotenv import load_dotenv
from PIL import ImageGrab

load_dotenv()

pyautogui.FAILSAFE = True  # mouse sol-üst köşeye giderse iptal

print("[1/4] 3 saniye sonra screenshot alınacak. target.html'i önde tut...")
time.sleep(3)

screenshot = ImageGrab.grab()
native_w, native_h = screenshot.size
print(f"[2/4] Screenshot: {native_w}x{native_h} (native piksel, küçültme YOK)")

# Pixel boyutu native kalıyor → kayma demosu çalışmaya devam ediyor.
# Sadece byte boyutunu küçültmek için JPEG + kalite kullanıyoruz (5MB API limiti).
if screenshot.mode != "RGB":
    screenshot = screenshot.convert("RGB")
buffer = io.BytesIO()
screenshot.save(buffer, format="JPEG", quality=80, optimize=True)
b64 = base64.standard_b64encode(buffer.getvalue()).decode()
print(f"      JPEG byte boyutu: {len(buffer.getvalue()) // 1024} KB")

client = anthropic.Anthropic()

print("[3/4] Claude'a soruluyor: 'Click the Submit button'...")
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
                    "media_type": "image/jpeg",
                    "data": b64,
                },
            },
        ],
    }],
    tools=[{
        "type": "computer_20251124",
        "name": "computer",
        "display_width_px": native_w,
        "display_height_px": native_h,
    }],
)

clicked = False
for block in response.content:
    if block.type == "tool_use" and block.name == "computer":
        action = block.input
        if action.get("action") == "left_click":
            x, y = action["coordinate"]
            print(f"[4/4] Claude tıklamak istedi: ({x}, {y}) — native uzayda")
            print("       2 saniye sonra tıklanacak. İptal: Cmd+C veya mouse sol-üst köşe")
            time.sleep(2)
            pyautogui.click(x, y)
            clicked = True
            break

if not clicked:
    print("[!] Claude tıklama isteği döndürmedi. Response içeriği:")
    for block in response.content:
        print(f"  - {block.type}: {block}")
    sys.exit(1)

print("\nBeklenen: tıklama butonun YANINA düştü. 'TIKLANDI ✓' yazısı ÇIKMADI.")
