"""The opener. Runs inside a throwaway room Sprite and nowhere else.

It takes one suspicious thing (a photo, PDF, app file or plain text), pulls
out the plain facts, and answers with JSON. It has no internet, no connector
and no memory: the Sprite it runs on is deleted as soon as it has answered.

It never decides whether something is a scam. That happens in home/rules.py,
which treats everything this file returns as untrusted.
"""
import io
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
import zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer

MAX_BYTES = 15 * 1024 * 1024
MAX_TEXT = 12_000
MAX_MANIFEST = 4 * 1024 * 1024
MAX_PAGES = 5
OCR_LANGS = os.environ.get("OCR_LANGS", "eng+hin+kan+tel")

URL = re.compile(r"(?:https?://|upi://|www\.)[^\s<>\"'\u0964]+", re.I)
BARE = re.compile(
    r"(?<![@\w./-])(?:[a-z0-9-]+\.)+(?:com|in|org|net|co|info|xyz|top|site|online|shop|live|club|"
    r"icu|vip|cc|link|click|app|io|me|ly|buzz|work|loan|apk)(?:/[^\s<>\"']*)?(?![\w@])", re.I)


def run(args, timeout=40):
    """Run a helper program. A crash or hang just means we learned nothing."""
    try:
        done = subprocess.run(args, capture_output=True, timeout=timeout)
        return done.stdout.decode("utf-8", "replace")
    except (subprocess.TimeoutExpired, OSError):
        return ""


def kind_of(data, name):
    if data[:1024].find(b"%PDF-") >= 0:
        return "pdf"
    if data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n" or (
            data[:4] == b"RIFF" and data[8:12] == b"WEBP"):
        return "image"
    if data[:4] == b"PK\x03\x04":
        try:
            names = zipfile.ZipFile(io.BytesIO(data)).namelist()
        except (zipfile.BadZipFile, ValueError, NotImplementedError):
            return "app" if name.lower().endswith(".apk") else "unknown"
        return "app" if "AndroidManifest.xml" in names else "archive"
    try:
        data.decode("utf-8")
        return "text"
    except UnicodeDecodeError:
        return "unknown"


def links_in(text):
    found = [m.group(0) for m in URL.finditer(text)]
    rest = URL.sub(" ", text)
    found += [m.group(0) for m in BARE.finditer(rest)]
    return [u.rstrip(".,;:!?)]}*_") for u in found]


def ocr(path):
    return run(["tesseract", path, "-", "-l", OCR_LANGS, "--psm", "3"])


def qr_codes(path):
    out = run(["zbarimg", "--quiet", "--raw", "-Sdisable", "-Sqrcode.enable", path], timeout=20)
    return [line.strip() for line in out.splitlines() if line.strip()]


def open_image(path):
    return {"text": ocr(path), "qr": qr_codes(path)}


def open_pdf(path, folder, data):
    facts = {"text": run(["pdftotext", "-l", str(MAX_PAGES), "-layout", path, "-"]), "qr": []}
    listed = run(["pdfinfo", "-url", path])
    facts["hidden_links"] = [m.group(0) for m in URL.finditer(listed)]
    facts["pdf_script"] = bool(re.search(rb"/(JavaScript|JS|Launch)\b", data)) or \
        bool(run(["pdfinfo", "-js", path]).strip())
    # Pictures inside the PDF: photograph the first pages and look at them too.
    run(["pdftoppm", "-r", "150", "-l", "2", "-png", path, os.path.join(folder, "page")])
    for page in sorted(f for f in os.listdir(folder) if f.startswith("page")):
        page = os.path.join(folder, page)
        facts["qr"] += qr_codes(page)
        if len(facts["text"].strip()) < 40:
            facts["text"] += "\n" + ocr(page)
    return facts


def manifest_strings(blob):
    """Read the string pool of Android's binary AndroidManifest.xml."""
    if len(blob) < 36 or struct.unpack_from("<H", blob, 0)[0] != 0x0003:
        return []
    kind, head, size, count, _styles, flags, start, _ = struct.unpack_from("<HHIIIIII", blob, 8)
    if kind != 0x0001 or count > 50_000:
        return []
    utf8, out = bool(flags & 0x100), []
    for i in range(count):
        try:
            at = 8 + start + struct.unpack_from("<I", blob, 8 + head + 4 * i)[0]
            if utf8:
                at += 2 if blob[at] & 0x80 else 1
                length = blob[at]
                at += 1
                if length & 0x80:
                    length = ((length & 0x7F) << 8) | blob[at]
                    at += 1
                out.append(blob[at:at + length].decode("utf-8", "replace"))
            else:
                length = struct.unpack_from("<H", blob, at)[0]
                out.append(blob[at + 2:at + 2 + 2 * length].decode("utf-16-le", "replace"))
        except (struct.error, IndexError):
            break
    return out


def open_app(data):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            with z.open("AndroidManifest.xml") as f:
                strings = manifest_strings(f.read(MAX_MANIFEST))
    except (zipfile.BadZipFile, KeyError, RuntimeError, NotImplementedError, ValueError, OSError):
        strings = []
    allowed = sorted({s.rsplit(".", 1)[1] for s in strings
                      if re.fullmatch(r"android\.permission\.[A-Z_]{3,60}", s)})
    return {"text": "", "qr": [], "permissions": allowed}


def open_thing(data, name="", note=""):
    if len(data) > MAX_BYTES:
        return {"kind": "too_big"}
    kind = kind_of(data, name) if data else "text"
    facts = {"kind": kind, "text": "", "qr": []}
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "thing")
        with open(path, "wb") as f:
            f.write(data)
        if kind == "pdf":
            facts.update(open_pdf(path, folder, data))
        elif kind == "image":
            facts.update(open_image(path))
        elif kind == "app":
            facts.update(open_app(data))
        elif kind == "text":
            facts["text"] = data.decode("utf-8", "replace")
    facts["text"] = (note + "\n" + facts["text"]).strip()[:MAX_TEXT]
    facts["links"] = list(dict.fromkeys(links_in(facts["text"])))[:40]
    facts["hidden_links"] = [u for u in dict.fromkeys(facts.get("hidden_links", []))
                             if u not in facts["links"]][:40]
    facts["qr"] = list(dict.fromkeys(facts["qr"]))[:10]
    return facts


class Door(BaseHTTPRequestHandler):
    """POST / with a JSON line (name, note), a newline, then the raw bytes."""

    def do_GET(self):
        self.reply(200, {"ready": True})

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        if size > MAX_BYTES + 65536:
            return self.reply(413, {"kind": "too_big"})
        head, _, data = self.rfile.read(size).partition(b"\n")
        try:
            about = json.loads(head)
            facts = open_thing(data, str(about.get("name", "")), str(about.get("note", "")))
        except Exception:  # hostile input: any crash is just "could not read it"
            facts = {"kind": "unreadable", "text": "", "qr": [], "links": []}
        self.reply(200, facts)

    def reply(self, code, body):
        body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    HTTPServer(("0.0.0.0", port), Door).serve_forever()
