"""Settings. The family's names and numbers live in one file on the home
Sprite (~/.scam-shield.json) and are never part of the code.
"""
import json
import os
from pathlib import Path

PATH = Path(os.environ.get("SHIELD_CONFIG", Path.home() / ".scam-shield.json"))
DEFAULTS = {
    # One entry per parent. key = the secret part of that parent's own web address.
    "parents": [],
    # {"key": "...", "name": "Lakshmi", "phone": "+91...", "lang": "te",
    #  "family": {"name": "Ravi", "phone": "+91...", "lang": "en"}}
    # A name can also be spelt per language: {"en": "Ravi", "te": "రవి"}
    "family_key": "",         # the secret part of the family page address
    "ai_gateway": "",         # e.g. http://sprite.internal/v1/gateway/gemini/<id>/v1beta
    "ai_model": "",
    "voice_gateway": "",      # e.g. http://sprite.internal/v1/gateway/gemini/<id>/v1beta
    "voice_model": "gemini-3.8-flash-tts",
    "voice_name": "Kore",
    "public_url": "",         # home's own address, so the phone company can fetch recordings
    "room": "local",          # "fork" on Sprites, "local" on a laptop
    "room_template": "shield-room",
    "room_checkpoint": "clean-2",  # change it whenever the room changes: names are used once
    "calls": "dry-run",       # "phone" makes real calls; "dry-run" only shows them
    "rooms_at_once": 1,       # the Free plan allows 3 Sprites: home, the template, one room
    "try_per_hour": 60,       # limit for the public "try a sample" page
}


def load():
    settings = dict(DEFAULTS)
    if PATH.exists():
        settings.update(json.loads(PATH.read_text()))
    return settings


def allowed_numbers(settings):
    """The only numbers this program can ever dial."""
    numbers = set()
    for parent in settings["parents"]:
        numbers |= {parent.get("phone"), parent.get("family", {}).get("phone")}
    return numbers - {None, ""}
