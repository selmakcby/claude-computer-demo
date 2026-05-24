"""
Accessibility izin testi. API çağrısı YOK, mouse'u 200px sağa kaydırır.

İzin VARSA: mouse görünür şekilde sağa kayar.
İzin YOKSA: hiçbir şey olmaz (pyautogui sessizce no-op yapar).
"""
import time
import pyautogui

pyautogui.FAILSAFE = True

print("3 saniye sonra mouse'un 200px sağa kayması beklenir. İzle:")
time.sleep(3)

before = pyautogui.position()
print(f"Önce: {before}")

pyautogui.moveTo(before.x + 200, before.y, duration=1.0)

after = pyautogui.position()
print(f"Sonra: {after}")

if abs(after.x - before.x) >= 100:
    print("\n✓ Accessibility izni AÇIK. wrong_way.py / right_way.py çalışacak.")
else:
    print("\n✗ Mouse hareket etmedi. Accessibility izni hâlâ kapalı.")
    print("  System Settings → Privacy & Security → Accessibility → Terminal AÇ")
    print("  Sonra Terminal'i Cmd+Q ile kapat, yeniden aç.")
