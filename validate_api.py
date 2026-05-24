"""
Dry run — API key + SDK + bağlantı doğrulaması.

Ekran görüntüsü almaz, mouse'a dokunmaz, computer use tool'u kullanmaz.
Sadece "hello world" tarzı bir API çağrısı yapar.

Bu geçerse: API key + Anthropic SDK + ağ bağlantısı tamam demektir.
Computer use beta header'ı wrong_way.py / right_way.py ile doğrulanacak.
"""
import sys

from dotenv import load_dotenv

load_dotenv()

try:
    import anthropic
except ImportError:
    print("[fail] anthropic SDK yüklü değil. pip install -r requirements.txt")
    sys.exit(1)

print("[1/2] Anthropic istemcisi oluşturuluyor...")
try:
    client = anthropic.Anthropic()
except Exception as e:
    print(f"[fail] istemci kurulamadı: {e}")
    print("       .env dosyasında ANTHROPIC_API_KEY var mı?")
    sys.exit(1)

print("[2/2] Test çağrısı yapılıyor (model: claude-sonnet-4-6)...")
try:
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=64,
        messages=[{"role": "user", "content": "Say 'API works' and nothing else."}],
    )
except anthropic.AuthenticationError:
    print("[fail] API key geçersiz. .env içindeki key'i kontrol et.")
    sys.exit(1)
except anthropic.NotFoundError as e:
    print(f"[fail] model bulunamadı: {e}")
    print("       'claude-sonnet-4-6' yerine güncel model ID kullan.")
    sys.exit(1)
except Exception as e:
    print(f"[fail] beklenmedik hata: {type(e).__name__}: {e}")
    sys.exit(1)

text = response.content[0].text if response.content else "(boş)"
print(f"\n  Claude diyor ki: {text!r}")
print(f"  model: {response.model}")
print(f"  tokens: in={response.usage.input_tokens}, out={response.usage.output_tokens}")
print(f"  stop_reason: {response.stop_reason}")

print("\n✓ API key + SDK + bağlantı: ÇALIŞIYOR")
print("  → Sıradaki adım: wrong_way.py'ı çalıştır (mouse demosu)")
