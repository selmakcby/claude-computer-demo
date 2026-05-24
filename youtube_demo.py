"""
Demo 3 — GERÇEK DÜNYA AGENT LOOP'U

Claude'a şu görevi veriyoruz: YouTube'da bir şey ara, ilk videoyu aç.
Tek atışlık değil — agent loop:
  screenshot → Claude → action → execute → screenshot → tekrar
  ...Claude "bitti" diyene kadar

Bu, basit button demosunun gerçek üründeki haline tekabül ediyor.
right_way.py'daki tüm pratikler burada da uygulanıyor (1280x720,
Retina-aware ölçekleme, metin önce).

KAYIT NOTU: çekimden önce hazırlık:
  1. Chrome'u açıp boş bir tab göster (incognito ideal — popup/login yok)
  2. Tabı sayfanın TAMAMINI kaplayacak şekilde full screen yap
  3. Diğer pencereleri kapat (Claude kafası karışmasın)
  4. Bu script'i çalıştır
  5. 3 saniye içinde Chrome'u önde tut

İPTAL: mouse'u sol-üst köşeye götür (FAILSAFE) veya Cmd+C.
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
pyautogui.PAUSE = 0.3

DISPLAY_W, DISPLAY_H = 1280, 720
MAX_STEPS = 20
TASK = (
    "Go to youtube.com in this browser tab. "
    "Search for 'study music'. "
    "Click the first video result to play it. "
    "Stop when a video starts playing."
)


def grab_and_encode():
    """Screenshot al, 1280x720'ye küçült, base64 döndür + ekran boyutlarını."""
    img = ImageGrab.grab()
    phys_w, phys_h = img.size
    logical_w, logical_h = pyautogui.size()
    resized = img.resize((DISPLAY_W, DISPLAY_H), Image.LANCZOS)
    buf = io.BytesIO()
    resized.save(buf, format="PNG")
    b64 = base64.standard_b64encode(buf.getvalue()).decode()
    return b64, logical_w, logical_h, phys_w, phys_h


def scale_coords(x, y, logical_w, logical_h):
    """API koord (1280x720) → ekran mantıksal koord (pyautogui için)."""
    return int(x * logical_w / DISPLAY_W), int(y * logical_h / DISPLAY_H)


def execute_action(action, logical_w, logical_h):
    """Claude'un aksiyonunu uygula, kısa açıklama döndür."""
    kind = action.get("action")

    if kind == "screenshot":
        return "screenshot will be attached"

    if kind in ("left_click", "right_click", "double_click", "middle_click"):
        x, y = action["coordinate"]
        sx, sy = scale_coords(x, y, logical_w, logical_h)
        print(f"  → {kind} ({sx}, {sy})")
        time.sleep(0.8)
        if kind == "left_click":
            pyautogui.click(sx, sy)
        elif kind == "right_click":
            pyautogui.rightClick(sx, sy)
        elif kind == "double_click":
            pyautogui.doubleClick(sx, sy)
        elif kind == "middle_click":
            pyautogui.middleClick(sx, sy)
        time.sleep(1.5)
        return f"{kind} at ({sx}, {sy})"

    if kind == "type":
        text = action["text"]
        print(f"  → type: {text!r}")
        pyautogui.write(text, interval=0.04)
        time.sleep(0.5)
        return f"typed {text!r}"

    if kind == "key":
        key = action["text"]
        print(f"  → key: {key}")
        key_map = {
            "Return": "enter", "Enter": "enter",
            "Tab": "tab", "Escape": "escape", "Esc": "escape",
            "BackSpace": "backspace", "Space": "space",
            "Up": "up", "Down": "down", "Left": "left", "Right": "right",
        }
        mapped = key_map.get(key, key.lower())
        if "+" in mapped:
            keys = [k.strip() for k in mapped.split("+")]
            pyautogui.hotkey(*keys)
        else:
            pyautogui.press(mapped)
        time.sleep(0.5)
        return f"pressed {key}"

    if kind == "mouse_move":
        x, y = action["coordinate"]
        sx, sy = scale_coords(x, y, logical_w, logical_h)
        pyautogui.moveTo(sx, sy, duration=0.3)
        return f"moved to ({sx}, {sy})"

    if kind == "scroll":
        x, y = action.get("coordinate", (logical_w // 2, logical_h // 2))
        sx, sy = scale_coords(x, y, logical_w, logical_h)
        direction = action.get("scroll_direction", "down")
        amount = action.get("scroll_amount", 3)
        pyautogui.moveTo(sx, sy)
        clicks = amount * (-100 if direction == "down" else 100)
        pyautogui.scroll(clicks)
        time.sleep(0.5)
        return f"scrolled {direction} x{amount}"

    if kind == "wait":
        duration = action.get("duration", 1)
        time.sleep(min(duration, 5))
        return f"waited {duration}s"

    return f"UNSUPPORTED action: {kind}"


def main():
    print(f"[task] {TASK}\n")
    print("3 saniye içinde Chrome'u önde tut (boş tab açık olmalı)...")
    time.sleep(3)

    b64, lw, lh, pw, ph = grab_and_encode()
    print(f"[init] Fiziksel: {pw}x{ph} | Mantıksal: {lw}x{lh} | Display: {DISPLAY_W}x{DISPLAY_H}\n")

    client = anthropic.Anthropic()

    messages = [{
        "role": "user",
        "content": [
            {"type": "text", "text": TASK},
            {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": b64}},
        ],
    }]

    for step in range(1, MAX_STEPS + 1):
        print(f"[step {step}] Claude düşünüyor...")
        response = client.beta.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2048,
            betas=["computer-use-2025-11-24"],
            messages=messages,
            tools=[{
                "type": "computer_20251124",
                "name": "computer",
                "display_width_px": DISPLAY_W,
                "display_height_px": DISPLAY_H,
            }],
        )

        messages.append({"role": "assistant", "content": response.content})

        tool_results = []
        for block in response.content:
            if block.type == "text" and block.text.strip():
                print(f"  💬 {block.text.strip()}")
            elif block.type == "tool_use":
                result_text = execute_action(block.input, lw, lh)
                new_b64, lw, lh, _, _ = grab_and_encode()
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": [
                        {"type": "text", "text": result_text},
                        {"type": "image", "source": {"type": "base64",
                                                     "media_type": "image/png", "data": new_b64}},
                    ],
                })

        if response.stop_reason != "tool_use":
            print(f"\n[done] stop_reason: {response.stop_reason}")
            print("       Claude görevi tamamladığını söylüyor.")
            return

        messages.append({"role": "user", "content": tool_results})

    print(f"\n[timeout] {MAX_STEPS} adım doldu, görev tamamlanamadı.")
    sys.exit(1)


if __name__ == "__main__":
    main()
