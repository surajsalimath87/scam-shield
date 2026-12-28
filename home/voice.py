"""Voice: each fixed sentence is spoken once, saved, and reused on every call.

Because the sentences are fixed (see words.py) the whole vocabulary can be
recorded in advance, so a call never waits for speech to be made:

    python3 -m home.voice        # record whatever is still missing
"""
import base64
import hashlib
import io
import json
import os
import struct
import time
import urllib.request
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import config, rules, words

FOLDER = Path(os.environ.get("SHIELD_VOICES", Path.home() / ".scam-shield-voices"))
STYLE = "warm, calm and unhurried, speaking respectfully to an elderly parent on the phone"
DEMO = {"parent": {"en": "Lakshmi", "hi": "लक्ष्मी जी", "te": "లక్ష్మి గారు",
                   "kn": "ಲಕ್ಷ್ಮಿ"},
        "family": {"en": "Ravi", "hi": "रवि", "te": "రవి", "kn": "ರವಿ"}}


def name_in(name, lang):
    """A name is plain text, or one spelling per language."""
    return name.get(lang) or name["en"] if isinstance(name, dict) else name


def path_for(text, lang):
    return FOLDER / (hashlib.sha256((lang + "|" + text).encode()).hexdigest()[:32] + ".wav")


def recorded(texts, lang):
    """{sentence: web address} for the sentences that have a recording."""
    return {t: "/voice/" + path_for(t, lang).name for t in texts if path_for(t, lang).is_file()}


def wav(mulaw):
    """Telephone audio (G.711 mu-law, 8 kHz) as a WAV file that phones and browsers both play."""
    if len(mulaw) < 2000:
        raise ValueError("the recording is shorter than a quarter of a second")
    table = []
    for byte in range(256):
        flipped = ~byte & 0xFF
        size = (((flipped & 0x0F) << 3) + 0x84 << ((flipped >> 4) & 7)) - 0x84
        table.append(struct.pack("<h", -size if flipped & 0x80 else size))
    out = io.BytesIO()
    with wave.open(out, "wb") as sound:
        sound.setnchannels(1)
        sound.setsampwidth(2)
        sound.setframerate(8000)
        sound.writeframes(b"".join(table[b] for b in mulaw))
    return out.getvalue()


def record(text, lang, settings):
    """Gemini text-to-speech through a Sprites connector. No key here."""
    body = {"contents": [{"role": "user", "parts": [{"text": text, "speech_metadata": {"style": STYLE}}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "responseFormat": {"audio": {"mimeType": "AUDIO_MULAW", "sampleRate": 8000}},
                "speechConfig": {"voiceConfig": {"voice": settings["voice_name"]}}}}
    request = urllib.request.Request(
        "%s/models/%s:generateContent" % (settings["voice_gateway"].rstrip("/"), settings["voice_model"]),
        json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        answer = json.load(response)
    sound = answer["candidates"][0]["content"]["parts"][0]["inlineData"]
    if "mulaw" not in sound["mimeType"] or "rate=8000" not in sound["mimeType"]:
        raise ValueError("not telephone audio: " + sound["mimeType"])
    clip = wav(base64.b64decode(sound["data"]))
    FOLDER.mkdir(parents=True, exist_ok=True)
    target = path_for(text, lang)
    target.with_suffix(".part").write_bytes(clip)
    target.with_suffix(".part").rename(target)


def every_sentence(settings):
    """All (sentence, language) pairs that any call can use."""
    families = [(p["name"], p["family"]["name"], {p["lang"]}, {p["family"]["lang"]}) for p in settings["parents"]]
    families.append((DEMO["parent"], DEMO["family"], set(words.LANGUAGES), {"en"}))
    wanted = {}
    for parent, family, parent_langs, family_langs in families:
        for lang in parent_langs | family_langs:
            names = {"parent": name_in(parent, lang), "family": name_in(family, lang)}
            if lang in family_langs:
                wanted[words.SAY["family_urgent"][lang].format(**names), lang] = True
            if lang in parent_langs:
                for key in (rules.DANGER, rules.DOUBT, rules.NOTHING, "hello", "unread", "do_not",
                            "question", "yes", "no", "none"):
                    wanted[words.SAY[key][lang].format(**names), lang] = True
                for reason in words.REASONS.values():
                    wanted[reason[lang], lang] = True
    return list(wanted)


def main():
    settings = config.load()
    missing = [(t, lang) for t, lang in every_sentence(settings) if not path_for(t, lang).is_file()]
    print("%d sentences to record" % len(missing))

    def one(item):
        try:
            record(*item, settings)
        except Exception as problem:
            time.sleep(20)  # most likely a rate limit; run again for the rest
            return "not recorded (%s): %s" % (problem, item[0][:50])

    with ThreadPoolExecutor(4) as pool:
        for trouble in filter(None, pool.map(one, missing)):
            print(trouble)


if __name__ == "__main__":
    main()
