"""
Photo check: does the attached photo actually show the problem the citizen described?

Works with several vision AI services. Put ONE OR MORE keys in the .env file (see README):
    GEMINI_API_KEY=...       Google Gemini      (free tier)   https://aistudio.google.com/apikey
    GROQ_API_KEY=...         Groq               (free tier)   https://console.groq.com/keys
    OPENROUTER_API_KEY=...   OpenRouter         (free models) https://openrouter.ai/settings/keys
    ANTHROPIC_API_KEY=...    Anthropic Claude   (paid)        https://console.anthropic.com
If one service is busy, the next one with a key is tried automatically (order above).
Optional: PHOTO_AI_ORDER=Groq,Gemini (which service to try first)
Optional per service: GEMINI_MODEL=..., GROQ_MODEL=..., OPENROUTER_MODEL=..., CLAUDE_MODEL=...

Results:
    relevant     photo shows the reported problem      -> complaint accepted
    irrelevant   selfie, screenshot, food, other issue -> complaint marked Invalid and returned
    not_checked  no key, or every service busy/unreachable -> complaint accepted, flagged for officials
"""
import base64
import io
import json
import os
import re
import socket
import time
import urllib.error
import urllib.request

MEDIA = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp", "gif": "image/gif"}
TIME_BUDGET = 55          # seconds the citizen may wait in total, across all services
RETRY_CODES = {429, 500, 502, 503, 504}

# Models tried in order for each service. A model that does not exist is skipped.
# Run "python check_ai.py" to see which ones answer right now.
SERVICES = {
    "Gemini": {"key": "GEMINI_API_KEY", "model_env": "GEMINI_MODEL",
               "models": ["gemini-3.6-flash", "gemini-3-flash-preview", "gemini-3.5-flash-lite", "gemini-3.8-flash"]},
    "Groq": {"key": "GROQ_API_KEY", "model_env": "GROQ_MODEL", "base": "https://api.groq.com/openai/v1",
             "models": ["qwen/qwen3.8-27b", "meta-models/muse-spark-open"]},
    "OpenRouter": {"key": "OPENROUTER_API_KEY", "model_env": "OPENROUTER_MODEL", "base": "https://openrouter.ai/api/v1",
                   "models": ["openrouter/free"]},
    "Claude": {"key": "ANTHROPIC_API_KEY", "model_env": "CLAUDE_MODEL",
               "models": ["claude-haiku-5-5", "claude-sonnet-5-5"]},
}

PROMPT = """You are checking a photo attached to a civic complaint filed with a city corporation in Coimbatore, India.

Complaint text (may be English, Tamil, Tanglish, Hindi or Hinglish): "{text}"
Category detected from the text: {category}

Decide whether the photo shows a real-world civic problem that matches this complaint
(for example: pothole or damaged road, garbage pile or overflowing bin, broken or dark street light,
fallen or sparking electric wire, water leak or burst pipe, overflowing drain or sewage, fallen tree,
stray animals, mosquito breeding water).

NOT relevant: selfies or portraits, screenshots, memes, documents, food, indoor rooms unrelated to the issue,
blank or black images, cartoons, or a photo of a clearly different problem than the one described.
Be lenient with blurry, dark or night photos if the problem can still be seen.

Reply with JSON only, no other text:
{{"relevant": true or false, "seen": "what the photo shows in at most 12 words", "reason": "one short sentence"}}"""

# legacy names some older notes refer to
GEMINI_MODELS = SERVICES["Gemini"]["models"]


class Busy(Exception):
    """This service/model cannot answer right now; try the next one."""


def configured():
    """Services that have a key, in fallback order. PHOTO_AI_ORDER=Groq,Gemini in .env changes the order."""
    names = [name for name, s in SERVICES.items() if os.environ.get(s["key"])]
    wanted = [w.strip().lower() for w in os.environ.get("PHOTO_AI_ORDER", "").split(",") if w.strip()]
    first = [n for w in wanted for n in names if n.lower() == w]
    return first + [n for n in names if n not in first]


def provider():
    names = configured()
    return " > ".join(names) if names else None


def models_for(name):
    s = SERVICES[name]
    chosen = os.environ.get(s["model_env"]) or (os.environ.get("PHOTO_AI_MODEL") if name == "Gemini" else None)
    return [chosen] + [m for m in s["models"] if m != chosen] if chosen else list(s["models"])


# Some APIs sit behind Cloudflare, which blocks Python's default "Python-urllib" identity with HTTP 403.
USER_AGENT = "SmartPublicComplaint/1.0 (+https://github.com; Python)"


def _post(url, headers, body, timeout=20):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Accept": "application/json",
                                          "User-Agent": USER_AGENT, **headers})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def _error_message(e):
    try:
        body = e.read().decode(errors="ignore")
    except Exception:
        return ""
    try:
        data = json.loads(body)
        err = data.get("error", data)
        return (err.get("message") if isinstance(err, dict) else str(err))[:140]
    except Exception:
        if "cloudflare" in body.lower() or "error code: 10" in body.lower():
            return "blocked by the service's firewall (Cloudflare)"
        return body.strip()[:140]


# ---- one request to one model of one service; returns the reply text -------------------------
def _gemini(model, key, b64, mime, prompt, timeout):
    data = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                 {"x-goog-api-key": key},
                 {"contents": [{"parts": [{"inline_data": {"mime_type": mime, "data": b64}}, {"text": prompt}]}],
                  "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}, timeout)
    cand = (data.get("candidates") or [{}])[0]
    text = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []))
    if not text:
        raise Busy(f"no answer ({cand.get('finishReason') or data.get('promptFeedback', {}).get('blockReason') or 'empty'})")
    return text


def _openai_style(base, extra_headers):
    def ask(model, key, b64, mime, prompt, timeout):
        data = _post(f"{base}/chat/completions", {"Authorization": f"Bearer {key}", **extra_headers},
                     {"model": model, "temperature": 0, "max_tokens": 600,
                      "messages": [{"role": "user", "content": [
                          {"type": "text", "text": prompt},
                          {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}]}]}, timeout)
        text = ((data.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
        if isinstance(text, list):
            text = "".join(p.get("text", "") for p in text if isinstance(p, dict))
        if not text:
            raise Busy("empty reply")
        return text
    return ask


def _claude(model, key, b64, mime, prompt, timeout):
    data = _post("https://api.anthropic.com/v1/messages",
                 {"x-api-key": key, "anthropic-version": "2023-06-01"},
                 {"model": model, "max_tokens": 300, "messages": [{"role": "user", "content": [
                     {"type": "image", "source": {"type": "base64", "media_type": mime, "data": b64}},
                     {"type": "text", "text": prompt}]}]}, timeout)
    return "".join(p.get("text", "") for p in data.get("content", []))


ASK = {
    "Gemini": _gemini,
    "Groq": _openai_style(SERVICES["Groq"]["base"], {}),
    "OpenRouter": _openai_style(SERVICES["OpenRouter"]["base"], {"X-Title": "Smart Public Complaint Management"}),
    "Claude": _claude,
}


def ask_service(name, b64, mime, prompt, deadline):
    """Try every model of one service. Returns (text, model) or raises Busy."""
    key, last = os.environ[SERVICES[name]["key"]], "no model tried"
    for model in models_for(name):
        for attempt in range(2):
            left = deadline - time.monotonic()
            if left < 4:
                raise Busy(f"out of time ({last})")
            try:
                return ASK[name](model, key, b64, mime, prompt, min(20, left)), model
            except urllib.error.HTTPError as e:
                last = f"{model} HTTP {e.code}"
                why = _error_message(e)
                if e.code in (401, 403):
                    print(f"[photo AI] {name}: key rejected (HTTP {e.code}) {why}")
                    raise Busy(f"key rejected (HTTP {e.code})")
                if e.code in RETRY_CODES and e.code != 429 and attempt == 0:
                    print(f"[photo AI] {name} {last}: busy, retrying")
                    time.sleep(1.5)
                    continue
                print(f"[photo AI] {name} {last}: {why or 'not available'} -> next model")
                break
            except urllib.error.URLError as e:
                if isinstance(e.reason, (socket.timeout, TimeoutError)):
                    last = f"{model} timed out"
                    print(f"[photo AI] {name} {last} -> next model")
                    break
                raise Busy(f"cannot connect ({e.reason})")
            except (socket.timeout, TimeoutError):
                last = f"{model} timed out"
                print(f"[photo AI] {name} {last} -> next model")
                break
            except Busy as e:
                last = f"{model} {e}"
                print(f"[photo AI] {name} {last} -> next model")
                break
    raise Busy(last)


def _parse(raw):
    """Pull the JSON verdict out of the reply, even if the model added extra words or thinking."""
    raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.S)
    found = re.findall(r"\{[^{}]*\"relevant\"[^{}]*\}", raw, re.S)
    return json.loads(found[-1] if found else raw)


def _image_b64(path, ext):
    """Large phone photos are shrunk to 1024 px (needs Pillow: pip install pillow). Smaller = faster, fewer timeouts."""
    raw = open(path, "rb").read()
    try:
        from PIL import Image
        img = Image.open(io.BytesIO(raw))
        if max(img.size) > 1024 or len(raw) > 700_000:
            img.thumbnail((1024, 1024))
            buf = io.BytesIO()
            img.convert("RGB").save(buf, "JPEG", quality=82)
            return base64.b64encode(buf.getvalue()).decode(), "image/jpeg"
    except Exception:
        pass  # Pillow not installed or unreadable image: send the original
    return base64.b64encode(raw).decode(), MEDIA.get(ext, "image/jpeg")


def check_photo(path, complaint_text, category):
    """Returns {"result": relevant|irrelevant|not_checked, "note": str}."""
    services = configured()
    if not services:
        return {"result": "not_checked", "note": "Photo AI is off (no API key set)."}
    b64, mime = _image_b64(path, path.rsplit(".", 1)[-1].lower())
    prompt = PROMPT.format(text=complaint_text.replace('"', "'")[:600], category=category)
    deadline = time.monotonic() + TIME_BUDGET
    for name in services:
        try:
            raw, model = ask_service(name, b64, mime, prompt, deadline)
            ans = _parse(raw)
        except Busy as e:
            print(f"[photo AI] {name} unavailable: {e}")
            continue
        except Exception as e:  # network down, unexpected reply
            print(f"[photo AI] {name} failed: {e}")
            continue
        print(f"[photo AI] answered by {name} ({model})")
        seen, reason = str(ans.get("seen", "")).strip(), str(ans.get("reason", "")).strip()
        if ans.get("relevant") is True:
            return {"result": "relevant", "note": f"AI saw: {seen}" if seen else "Photo matches the complaint."}
        return {"result": "irrelevant", "note": f"Photo does not show the reported problem. AI saw: {seen}. {reason}".strip()}
    return {"result": "not_checked", "note": "Photo AI is busy right now. Officials will check the photo."}


# ---- .env reader -----------------------------------------------------------------------------------
def _read_text(path):
    """Read .env whatever encoding Notepad used (UTF-8, UTF-8 with BOM, UTF-16)."""
    raw = open(path, "rb").read()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16")
    return raw.decode("utf-8-sig", errors="ignore")


def load_env(path):
    """
    Tiny .env reader: KEY=VALUE lines. Values already set in the environment win.
    Prints a short diagnosis at startup (key names only, never the key itself).
    """
    folder = os.path.dirname(path)
    if not os.path.exists(path):
        for wrong in (".env.txt", "env", "env.txt", ".env.example.txt"):
            if os.path.exists(os.path.join(folder, wrong)):
                print(f"[photo AI] Found '{wrong}' but not '.env'. Rename it to exactly .env")
                return
        return
    found = []
    for line in _read_text(path).splitlines():
        line = line.strip().replace("​", "")
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.lower().startswith("export "):
            line = line[7:]
        k, v = line.split("=", 1)
        k, v = k.strip().upper(), v.strip().strip('"').strip("'").strip()
        if v:
            found.append(k)
            if not os.environ.get(k):
                os.environ[k] = v
    keys = [s["key"] for s in SERVICES.values()]
    if not found:
        print("[photo AI] .env was found, but it has no line like GEMINI_API_KEY=... "
              "(check: key on the SAME line, no # in front, file saved)")
    elif not any(k in found for k in keys):
        print(f"[photo AI] .env has {', '.join(found)} but no API key name it knows ({', '.join(keys)}).")
