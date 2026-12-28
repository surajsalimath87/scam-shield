"""Rooms: one brand-new Sprite per message, deleted straight after.

"shield-room" is a clean Sprite that is never used directly. It is saved as a
checkpoint, has a deny-everything network policy and is on no connector's
access list. For each message we fork it, hand the thing in through the fork's
one door (the "open" service), read the answer and destroy the fork.

Forks copy the template's labels and network policy, so a new room is sealed
from its first second. Home may do this only because of three service grants
(see scripts/setup.sh); it holds no Fly.io token.
"""
import json
import secrets
import subprocess
import sys
import time
import urllib.request
from contextlib import contextmanager

MAX_ANSWER = 512 * 1024


def knock(url, body=None, timeout=60):
    request = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request, timeout=timeout) as response:
        return json.loads(response.read(MAX_ANSWER))


def wait_until_ready(url, seconds):
    end = time.time() + seconds
    while True:
        try:
            return knock(url, timeout=10)
        except Exception:
            if time.time() > end:
                raise
            time.sleep(0.3)


def platform(name, action, body=None):
    """Ask the platform, from inside home, to fork or destroy a Sprite.

    sprite.internal is this Sprite's own bridge to the platform. It allows only
    what the service grants allow. sprite-env uses the same addresses, but has
    no fork command yet.
    """
    return knock("http://sprite.internal/v1/sprites/%s/control/%s" % (name, action),
                 json.dumps(body or {}).encode(), timeout=120)


@contextmanager
def forked_room(settings, tell):
    name = "room-" + secrets.token_hex(4)
    try:
        platform(settings["room_template"], "fork", {
            "checkpoint_id": settings["room_checkpoint"], "new_sprite_name": name})
        tell("room", "New sealed Sprite %s created from a clean copy" % name)
        url = "http://open--%s.sprite.internal/" % name
        wait_until_ready(url, 60)
        yield url
    finally:
        for attempt in range(3):
            try:
                platform(name, "destroy")
                tell("gone", "Sprite %s deleted, with everything in it" % name)
                break
            except Exception as problem:
                if attempt == 2:
                    tell("warning", "Could not delete %s: %s" % (name, problem))
                time.sleep(1)


@contextmanager
def local_room(settings, tell):
    """For working on a laptop only. This is a separate process, not a sealed room."""
    port = 20_000 + secrets.randbelow(20_000)
    process = subprocess.Popen([sys.executable, "-m", "room.opener", str(port)])
    try:
        tell("room", "Local test room started (not a Sprite, not sealed)")
        url = "http://127.0.0.1:%d/" % port
        wait_until_ready(url, 10)
        yield url
    finally:
        process.kill()
        process.wait()
        tell("gone", "Local test room closed")


def open_in_room(settings, data, name, note, tell):
    room = {"fork": forked_room, "local": local_room}[settings["room"]]
    with room(settings, tell) as url:
        head = json.dumps({"name": name[:200], "note": note[:12_000]}).encode()
        facts = knock(url, head + b"\n" + data, timeout=120)
        tell("opened", "Opened inside the room. Only plain facts came out.")
        return facts
