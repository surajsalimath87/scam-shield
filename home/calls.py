"""Phone calls. The script is made in words.py; this file only gets it spoken.

A backend is a function (settings, number, script, on_result). on_result gets
{"answered": bool, "answer": "yes" | "no" | "none"}.
"""
import json
import threading
import urllib.request

from . import voice
from .config import allowed_numbers

BACKENDS = {}


def backend(name):
    def keep(function):
        BACKENDS[name] = function
        return function
    return keep


@backend("dry-run")
def dry_run(settings, number, script, on_result):
    """No call. The script appears on the page and the answer is given there."""


@backend("phone")
def phone(settings, number, script, on_result):
    """A real call, through the small program in phone/ on this same Sprite."""
    ready = voice.recorded([*script["lines"], script["question"] or "", *script["answers"].values()], script["lang"])

    if script["lang"] in ("kn", "te"):
        # The phone company has no voice of its own for these two.
        missing = [t for t in [*script["lines"], script["question"], *script["answers"].values()] if t and t not in ready]
        if missing:
            raise RuntimeError("%d sentences are not recorded yet: run python3 -m home.voice" % len(missing))

    def line(text):
        return {"audio": settings["public_url"].rstrip("/") + ready[text]} if text in ready else text

    steps = {"say": [line(t) for t in script["lines"]]}
    if script["question"]:
        steps.update(keysOnly=True, ask=line(script["question"]), yes=line(script["answers"]["yes"]),
                     no=line(script["answers"]["no"]), giveUp=line(script["answers"]["none"]))
    body = json.dumps({"to": number, "language": "hi-IN" if script["lang"] == "hi" else "en-IN", "steps": steps}).encode()

    def wait():
        try:
            with urllib.request.urlopen("http://127.0.0.1:8082/", body, timeout=400) as response:
                result = json.load(response)
        except Exception as problem:
            result = {"answered": False, "answer": "none", "problem": repr(problem)}
        on_result(result)

    threading.Thread(target=wait, daemon=True).start()


def place(settings, number, script, on_result):
    if number not in allowed_numbers(settings):
        raise PermissionError("This number is not in the family's settings")
    BACKENDS[settings["calls"]](settings, number, script, on_result)
