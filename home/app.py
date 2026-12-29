"""Home: the web pages and the path each message takes through the shield."""
import email.parser
import email.policy
import html
import json
import re
import secrets
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import calls, config, judge, rooms, rules, voice, words

HERE = Path(__file__).parent
STATIC = HERE / "static"
SAMPLES = HERE.parent / "samples"
HISTORY = config.PATH.with_name(".scam-shield-history.json")
MAX_UPLOAD = 15 * 1024 * 1024
KEEP_CASES = 200

TRY = {  # the public samples: file or text, and what the page calls them
    "wedding": ("Wedding_Invitation.apk", None), "refund": ("refund-qr.png", None),
    "challan": ("traffic-challan.pdf", None), "power": ("electricity-hi.png", None),
    "bank": ("account-te.png", None), "sim": ("sim-kn.png", None), "notice": ("society-notice.pdf", None),
    "arrest": (None, "This is Inspector Sharma, CBI. A parcel in your name has drugs. You are under "
                     "digital arrest. Stay on video call and do not tell anyone."),
}
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript",
         ".png": "image/png", ".pdf": "application/pdf"}

settings = config.load()
cases, lock = {}, threading.Lock()
free_rooms = threading.Semaphore(settings["rooms_at_once"])
tries = []


def save():
    """Keep the family's list. Only signs are kept: never the message or file."""
    kept = [c for c in cases.values() if c["parent"]]
    HISTORY.write_text(json.dumps(kept[-KEEP_CASES:], ensure_ascii=False))


def restore():
    if HISTORY.exists():
        for case in json.loads(HISTORY.read_text()):
            cases[case["id"]] = case


def stay_awake():
    """The Sprite must not doze off if the parent closes the page mid-check."""
    try:
        subprocess.run(["sprite-env", "keep-awake", "--for", "10m"], capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        pass


def new_case(parent, lang, data, name, note):
    case = {"id": secrets.token_urlsafe(9), "at": time.time(), "lang": lang, "steps": [],
            "parent": parent["key"] if parent else None,
            "names": {"parent": parent["name"], "family": parent["family"]["name"]} if parent else voice.DEMO,
            "verdict": None, "signs": {}, "script": None, "call": None, "answer": None}
    with lock:
        cases[case["id"]] = case
        for old in [c["id"] for c in cases.values()
                    if not c["parent"] and time.time() - c["at"] > 3600]:
            del cases[old]
    threading.Thread(target=work, args=(case, parent, data, name, note), daemon=True).start()
    return case


def step(case, kind, text):
    case["steps"].append({"kind": kind, "text": text, "t": round(time.time() - case["at"], 1)})


def work(case, parent, data, name, note):
    def tell(kind, text):
        step(case, kind, text)

    if settings["room"] == "fork":
        stay_awake()
    unread, signs = False, {}
    try:
        with free_rooms:
            facts = rules.clean(rooms.open_in_room(settings, data, name, note, tell))
        unread = facts["kind"] in ("unreadable", "too_big", "archive") or (
            facts["kind"] in ("image", "pdf") and not (facts["text"].strip() or facts["qr"]))
        signs = rules.find_signs(facts)
        tell("rules", "Rules found %d warning sign%s" % (len(signs), "" if len(signs) == 1 else "s"))
        signs, note = judge.second_look(facts, signs, settings["ai_gateway"], settings["ai_model"])
        if note != "off":
            tell("ai", "AI reader: " + note)
    except Exception as problem:
        print("case %s: %r" % (case["id"], problem), file=sys.stderr)
        tell("warning", "The check did not finish")
        unread = True
    if signs:
        unread = False  # a file we could only half read can still be clearly bad
    verdict = rules.DOUBT if unread else rules.level(signs)
    case["signs"] = signs
    case["reasons"] = {lang: words.top_reasons(signs, lang, 6) for lang in words.LANGUAGES}
    case["script"] = words.parent_call(verdict, signs, case["lang"], names(case, case["lang"]), unread)
    script = case["script"]
    case["voice"] = voice.recorded([*script["lines"], script["question"] or "", *script["answers"].values()], case["lang"])
    case["verdict"] = verdict
    if parent:
        ring_parent(case, parent)
        with lock:
            save()


def names(case, lang):
    return {who: voice.name_in(name, lang) for who, name in case["names"].items()}


def ring(case, who, number, script, on_result):
    try:
        step(case, "call", "Calling " + names(case, "en")[who])
        case["call"] = "calling " + who
        calls.place(settings, number, script, on_result)
    except Exception as problem:
        print("call for case %s: %r" % (case["id"], problem), file=sys.stderr)
        case["call"] = "could not call " + who


def ring_parent(case, parent):
    def finished(result):
        case["call"] = "answered" if result.get("answered") else "not answered"
        answer, name = result.get("answer") or "none", names(case, "en")["parent"]
        if result.get("answered") and not case["script"]["question"]:
            return step(case, "call", name + " heard the call")
        step(case, "call", {"yes": name + " pressed 1: already opened it, paid or shared a code",
                            "no": name + " pressed 2: has not opened it"}.get(answer) or (
            name + (" gave no answer" if result.get("answered") else " did not pick up")))
        answered(case, answer)

    ring(case, "parent", parent["phone"], case["script"], finished)


def answered(case, answer):
    """The parent's yes or no. A yes means someone must act now."""
    with lock:
        if case["answer"] is not None or answer not in ("yes", "no", "none"):
            return
        case["answer"] = answer
    parent = next((p for p in settings["parents"] if p["key"] == case["parent"]), None)
    lang = parent["family"]["lang"] if parent else "en"
    if answer == "yes":
        case["family_script"] = words.family_call(lang, names(case, lang))
        if parent:
            ring(case, "family", parent["family"]["phone"], case["family_script"], lambda result: step(
                case, "call", names(case, "en")["family"] + (" has been told" if result.get("answered") else " did not pick up")))
    if parent:
        with lock:
            save()


def read_form(headers, body):
    """Parse a multipart form with the standard library's mail parser."""
    head = b"Content-Type: " + headers.get("Content-Type", "").encode("latin-1") + b"\r\n\r\n"
    message = email.parser.BytesParser(policy=email.policy.HTTP).parsebytes(head + body)
    fields, file = {}, (b"", "")
    for part in message.iter_parts() if message.is_multipart() else []:
        field = part.get_param("name", header="content-disposition")
        content = part.get_payload(decode=True) or b""
        if part.get_filename() is not None:
            if content and not file[0]:
                file = (content, part.get_filename())
        elif field:
            fields[field] = content.decode("utf-8", "replace")
    return fields, file


def manifest(key):
    """Installs the page as an app, so it appears in the phone's Share menu."""
    base = "/p/%s/" % key
    return {
        "name": "Scam Shield", "short_name": "Scam Shield", "id": base, "start_url": base, "scope": base,
        "display": "standalone", "background_color": "#f4f7f5", "theme_color": "#123c37",
        "icons": [{"src": "/static/icon-%d.png" % n, "sizes": "%dx%d" % (n, n), "type": "image/png"}
                  for n in (192, 512)],
        "share_target": {
            "action": base + "share", "method": "POST", "enctype": "multipart/form-data",
            "params": {"title": "title", "text": "text", "url": "url",
                       "files": [{"name": "file", "accept": [
                           "image/*", "application/pdf", ".pdf", "text/plain",
                           "application/vnd.android.package-archive", ".apk"]}]}}}


class Site(BaseHTTPRequestHandler):
    server_version, sys_version = "ScamShield", ""

    def send(self, code, body, kind="application/json", extra=()):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
        self.send_header("Cache-Control", "no-store" if "/static/" not in self.path else "max-age=600")
        for name, value in extra:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def page(self, template, **fill):
        text = (STATIC / template).read_text()
        for key, value in fill.items():
            text = text.replace("{{%s}}" % key, html.escape(str(value), quote=True))
        self.send(200, text.encode(), TYPES[".html"])

    def missing(self):
        self.send(404, {"error": "not found"})

    def parent(self, key):
        return next((p for p in settings["parents"] if secrets.compare_digest(
            p["key"].encode(), key.encode())), None)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/":
            return self.page("try.html")
        if m := re.fullmatch(r"/(static|samples)/([\w.-]+\.(?:png|css|js|pdf))", path):
            file = (STATIC if m[1] == "static" else SAMPLES) / m[2]
            return self.send(200, file.read_bytes(), TYPES[file.suffix]) if file.is_file() else self.missing()
        if m := re.fullmatch(r"/voice/([0-9a-f]{32}\.wav)", path):
            file = voice.FOLDER / m[1]
            return self.send(200, file.read_bytes(), "audio/wav") if file.is_file() else self.missing()
        if m := re.fullmatch(r"/case/([\w-]+)", path):
            case = cases.get(m[1])
            return self.send(200, {k: v for k, v in case.items() if k != "parent"}) if case else self.missing()
        if (m := re.fullmatch(r"/p/([\w-]+)/(manifest\.json)?", path)) and (parent := self.parent(m[1])):
            if m[2]:
                return self.send(200, manifest(m[1]), "application/manifest+json")
            return self.page("parent.html", lang=parent["lang"])
        if (m := re.fullmatch(r"/f/([\w-]+)/(list)?", path)) and settings["family_key"] and \
                secrets.compare_digest(m[1].encode(), settings["family_key"].encode()):
            if m[2]:
                mine = sorted((c for c in cases.values() if c["parent"]), key=lambda c: -c["at"])[:50]
                return self.send(200, [{**{k: c.get(k) for k in ("id", "at", "verdict", "reasons", "answer", "call", "steps")},
                                        "parent": names(c, "en")["parent"]} for c in mine])
            return self.page("family.html")
        self.missing()

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        if size > MAX_UPLOAD:
            self.close_connection = True
            return self.send(413, {"error": "That file is too big"})
        body = self.rfile.read(size)
        if self.path == "/try":
            return self.try_it(body)
        if m := re.fullmatch(r"/case/([\w-]+)/answer", self.path):
            case = cases.get(m[1])
            if not case:
                return self.missing()
            # On a real call the answer comes from the phone, never from the page.
            if not case["parent"] or settings["calls"] == "dry-run":
                answered(case, body.decode("utf-8", "replace"))
            script = case.get("family_script")
            return self.send(200, {"family_script": script, "voice": voice.recorded(
                script["lines"], script["lang"]) if script else {}})
        if (m := re.fullmatch(r"/p/([\w-]+)/share", self.path)) and (parent := self.parent(m[1])):
            fields, (data, name) = read_form(self.headers, body)
            note = "\n".join(v for k in ("title", "text", "url") if (v := fields.get(k, "").strip()))
            if not data and not note:
                return self.send(303, b"", extra=[("Location", "/p/%s/" % m[1])])
            case = new_case(parent, parent["lang"], data, name, note)
            return self.send(303, b"", extra=[("Location", "/p/%s/?c=%s" % (m[1], case["id"]))])
        self.missing()

    def try_it(self, body):
        """Public page: samples or pasted text. Nobody is ever phoned from here."""
        try:
            ask = json.loads(body)
            lang = ask["lang"] if ask.get("lang") in words.LANGUAGES else "en"
            text = str(ask.get("text") or "")[:3000].strip()
            sample = TRY.get(ask.get("sample"))
        except (ValueError, TypeError, AttributeError, KeyError):
            return self.send(400, {"error": "bad request"})
        if not sample and not text:
            return self.send(400, {"error": "Nothing to check"})
        now = time.time()
        with lock:
            tries[:] = [t for t in tries if now - t < 3600]
            if len(tries) >= settings["try_per_hour"]:
                return self.send(429, {"error": "Many people are trying this now. Please come back in an hour."})
            tries.append(now)
        data, name = b"", ""
        if sample:
            name, text = sample[0] or "", sample[1] or ""
            data = (SAMPLES / name).read_bytes() if name else b""
        self.send(200, {"id": new_case(None, lang, data, name, text)["id"]})

    def log_message(self, *args):
        pass  # addresses hold the family's secret keys, so they are not logged


def main():
    restore()
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    print("Scam Shield is on port %d (rooms: %s, calls: %s)" % (port, settings["room"], settings["calls"]))
    ThreadingHTTPServer(("0.0.0.0", port), Site).serve_forever()


if __name__ == "__main__":
    main()
