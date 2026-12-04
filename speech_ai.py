"""
Speech to text with ElevenLabs Scribe.

The citizen's browser records their voice and sends the audio to our Flask server;
the server forwards it to ElevenLabs, so the API key never reaches the browser.

Put the key in .env:
    ELEVENLABS_API_KEY=...        https://elevenlabs.io/app/settings/api-keys
Optional:
    ELEVENLABS_MODEL=scribe_v2    (default)

API used:
    Create transcript  POST https://api.elevenlabs.io/v1/speech-to-text  (multipart: file, model_id, language_code)
    Get transcript     GET  https://api.elevenlabs.io/v1/speech-to-text/transcripts/{transcription_id}
"""
import json
import os
import socket
import urllib.error
import urllib.parse
import urllib.request
import uuid

URL = "https://api.elevenlabs.io/v1/speech-to-text"
USER_AGENT = "SmartPublicComplaint/1.0 (Python)"
LANGS = {"ta": "ta", "en": "en", "hi": "hi", "auto": None}   # ISO-639-1; None = ElevenLabs detects the language
NAMES = {"ta": "Tamil", "tam": "Tamil", "en": "English", "eng": "English", "hi": "Hindi", "hin": "Hindi"}


class SpeechError(Exception):
    pass


def enabled():
    return bool(os.environ.get("ELEVENLABS_API_KEY"))


def model():
    return os.environ.get("ELEVENLABS_MODEL", "scribe_v2")


def _multipart(fields, file_field, filename, content, mime):
    """Build a multipart/form-data body with the standard library only."""
    boundary = "----pgs" + uuid.uuid4().hex
    out = []
    for name, value in fields.items():
        out.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    out.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{filename}"\r\n'
               f"Content-Type: {mime}\r\n\r\n".encode())
    out.append(content)
    out.append(f"\r\n--{boundary}--\r\n".encode())
    return b"".join(out), f"multipart/form-data; boundary={boundary}"


def transcribe(audio, filename="voice.webm", mime="audio/webm", lang="auto", timeout=45):
    """Returns {"text", "language", "confidence"} or raises SpeechError with a message for the citizen."""
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise SpeechError("ElevenLabs is not set up (no ELEVENLABS_API_KEY in .env).")
    if len(audio) < 1000:
        raise SpeechError("The recording is too short. Hold the button and speak for a few seconds.")
    fields = {"model_id": model(), "tag_audio_events": "false", "diarize": "false"}
    if LANGS.get(lang):
        fields["language_code"] = LANGS[lang]
    body, ctype = _multipart(fields, "file", filename, audio, mime or "application/octet-stream")
    req = urllib.request.Request(URL, data=body, method="POST",
                                 headers={"xi-api-key": key, "Content-Type": ctype,
                                          "Accept": "application/json", "User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            detail = json.loads(e.read().decode()).get("detail", "")
            detail = detail.get("message", str(detail)) if isinstance(detail, dict) else str(detail)
        except Exception:
            detail = ""
        print(f"[speech] ElevenLabs HTTP {e.code}: {detail[:200]}")
        hint = {401: "API key not valid", 403: "API key not allowed to use speech to text",
                422: "audio or settings not accepted", 429: "too many requests or credits used up"}.get(e.code, "service error")
        raise SpeechError(f"ElevenLabs: {hint} (HTTP {e.code}).")
    except (socket.timeout, TimeoutError):
        raise SpeechError("ElevenLabs took too long. Try a shorter recording.")
    except urllib.error.URLError as e:
        print(f"[speech] cannot reach ElevenLabs: {e.reason}")
        raise SpeechError("Cannot reach ElevenLabs. Check the internet connection.")

    text = (data.get("text") or "").strip()
    code = data.get("language_code") or ""
    if not text:
        raise SpeechError("No speech was heard. Speak closer to the microphone and try again.")
    return {"text": text, "language": NAMES.get(code, code), "confidence": data.get("language_probability"),
            "transcription_id": data.get("transcription_id")}


def get_transcript(transcription_id, timeout=20):
    """Officials: fetch the original transcript from ElevenLabs by its ID."""
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise SpeechError("ElevenLabs is not set up (no ELEVENLABS_API_KEY in .env).")
    req = urllib.request.Request(f"{URL}/transcripts/{urllib.parse.quote(transcription_id)}",
                                 headers={"xi-api-key": key, "Accept": "application/json", "User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        print(f"[speech] ElevenLabs get transcript HTTP {e.code}")
        raise SpeechError({404: "Transcript not found at ElevenLabs (it may have been deleted).",
                           422: "ElevenLabs could not read that transcript ID."}.get(e.code, f"ElevenLabs error (HTTP {e.code})."))
    except (socket.timeout, TimeoutError, urllib.error.URLError):
        raise SpeechError("Cannot reach ElevenLabs right now.")
    words = [w for w in data.get("words", []) if w.get("type") == "word"]
    code = data.get("language_code") or ""
    return {"text": data.get("text", ""), "language": NAMES.get(code, code),
            "confidence": data.get("language_probability"), "words": len(words),
            "seconds": round(words[-1]["end"], 1) if words and "end" in words[-1] else None}
