"""
Check every photo-AI service that has a key in .env, with a real (tiny) image.
Run:  python check_ai.py
Shows which service and model answers right now. Keys are never printed.
"""
import base64
import io
import os
import time

import photo_ai
import speech_ai

BASE = os.path.dirname(os.path.abspath(__file__))
photo_ai.load_env(os.path.join(BASE, ".env"))

# a 64x64 grey test image (some models need at least 32 px), made without any extra library
PNG = base64.b64encode(bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000040000000400802000000250be6890000004b4944415478daedcf310d00000c03a04aaff44ad8bd041c903e170101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010181cb001f3e0169e67d4c9c0000000049454e44ae426082")).decode()
PROMPT = 'Look at the image. Reply with JSON only: {"relevant": false, "seen": "what you see in 5 words", "reason": "test"}'

# ---- ElevenLabs speech to text: send 1.5 s of a quiet tone (no words, so "no speech" is a PASS)
if speech_ai.enabled():
    import math, struct, wave
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
        w.writeframes(b"".join(struct.pack("<h", int(800 * math.sin(2 * math.pi * 440 * i / 16000))) for i in range(24000)))
    print(f"ElevenLabs speech to text: key loaded ({len(os.environ['ELEVENLABS_API_KEY'])} characters), model {speech_ai.model()}")
    try:
        speech_ai.transcribe(buf.getvalue(), "test.wav", "audio/wav", "en")
        print("   OK      key works")
    except speech_ai.SpeechError as e:
        print("   OK      key works (test tone has no words)" if "No speech" in str(e) else f"   FAIL    {e}")
else:
    print("ElevenLabs speech to text: no ELEVENLABS_API_KEY in .env (voice uses the browser instead)")

names = photo_ai.configured()
if not names:
    raise SystemExit("\nPhoto AI: no key found in .env. Add GEMINI_API_KEY=..., GROQ_API_KEY=... or OPENROUTER_API_KEY=...")

working = []
for name in names:
    key = os.environ[photo_ai.SERVICES[name]["key"]]
    print(f"\n{name}: key loaded ({len(key)} characters)")
    for model in photo_ai.models_for(name):
        try:
            text = photo_ai.ASK[name](model, key, PNG, "image/png", PROMPT, 20)
            photo_ai._parse(text)
            print(f"   OK      {model}")
            working.append((name, model))
        except photo_ai.urllib.error.HTTPError as e:
            print(f"   {e.code:<7} {model}: {photo_ai._error_message(e)[:110]}")
        except Exception as e:
            print(f"   FAIL    {model}: {str(e)[:110]}")
        time.sleep(0.5)

print()
if working:
    print("Working now:", ", ".join(f"{n} ({m})" for n, m in working))
    n, m = working[0]
    print(f"The app will use these automatically. To pin the first one, add to .env:  "
          f"{photo_ai.SERVICES[n]['model_env']}={m}")
else:
    print("Nothing answered. 503 = busy (try later). 429 = quota used up. 401/403 = key wrong.")
