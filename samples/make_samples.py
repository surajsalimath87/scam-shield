"""Make the demo samples. Every name, number and address here is made up.

The two "apps" are only a zip file with an Android manifest in it. They hold
no code and cannot be installed. Web addresses use invented hosts.

Needs: pip install pillow; apt install qrencode fonts-noto-core
"""
import io
import struct
import subprocess
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
FONTS = "/usr/share/fonts/truetype/noto/NotoSans%s-Regular.ttf"


def font(script, size):
    name = {"en": "", "hi": "Devanagari", "te": "Telugu", "kn": "Kannada"}[script]
    return ImageFont.truetype(FONTS % name, size)


def fake_apk(path, package, permissions):
    words = ["manifest", "uses-permission", "name", package] + ["android.permission." + p for p in permissions]
    data, offsets = b"", []
    for word in words:
        offsets.append(len(data))
        data += struct.pack("<H", len(word)) + word.encode("utf-16-le") + b"\0\0"
    data += b"\0" * (-len(data) % 4)
    start = 28 + 4 * len(words)
    pool = struct.pack("<HHIIIIII", 1, 28, start + len(data), len(words), 0, 0, start, 0)
    pool += b"".join(struct.pack("<I", o) for o in offsets) + data
    manifest = struct.pack("<HHI", 3, 8, 8 + len(pool)) + pool
    with zipfile.ZipFile(path, "w") as z:
        for name, body in (("AndroidManifest.xml", manifest), ("README", b"Harmless demo sample. No code inside.")):
            z.writestr(zipfile.ZipInfo(name, (2026, 12, 28, 0, 0, 0)), body)


def bubble(path, lines, script, bar="#075e54", title="Unknown number"):
    """A plain chat picture, like a parent's screenshot."""
    face, head = font(script, 34), font("en", 30)
    height = 150 + 58 * len(lines) + 60
    img = Image.new("RGB", (900, height), "#e9e2d8")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 900, 90), fill=bar)
    d.text((40, 26), title, font=head, fill="white")
    d.rounded_rectangle((30, 120, 870, height - 30), 20, fill="white")
    for n, line in enumerate(lines):
        d.text((60, 142 + 58 * n), line, font=face, fill="#111")
    img.save(path)


def qr_poster(path):
    code = subprocess.run(["qrencode", "-s", "9", "-o", "-",
                           "upi://pay?pa=refund.desk@madeupbank&pn=Refund%20Desk&am=4999&cu=INR"],
                          capture_output=True, check=True).stdout
    img = Image.new("RGB", (800, 900), "#fff6df")
    d = ImageDraw.Draw(img)
    d.text((70, 60), "Congratulations!", font=font("en", 60), fill="#a01818")
    d.text((70, 150), "Scan to receive your Rs 4,999 refund", font=font("en", 36), fill="#111")
    qr = Image.open(io.BytesIO(code)).convert("RGB")
    img.paste(qr, ((800 - qr.width) // 2, 250))
    d.text((70, 820), "Enter your UPI PIN to get the money", font=font("en", 32), fill="#111")
    img.save(path)


def pdf(path, lines, link=None, script=None):
    """A tiny hand-made PDF, so the hidden link and script are easy to see."""
    text = "BT /F1 13 Tf 60 770 Td 20 TL " + " ".join(
        "(%s) Tj T*" % l.replace("(", r"\(").replace(")", r"\)") for l in lines) + " ET"
    extra = " /OpenAction << /S /JavaScript /JS (app.alert\\('demo'\\)) >>" if script else ""
    objects = [
        "<< /Type /Catalog /Pages 2 0 R%s >>" % extra,
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R "
        "/Resources << /Font << /F1 5 0 R >> >>%s >>" % (" /Annots [6 0 R]" if link else ""),
        "<< /Length %d >>\nstream\n%s\nendstream" % (len(text), text),
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    if link:
        objects.append("<< /Type /Annot /Subtype /Link /Rect [60 560 320 600] /Border [0 0 0] "
                       "/A << /S /URI /URI (%s) >> >>" % link)
    out, places = b"%PDF-1.4\n", []
    for n, body in enumerate(objects, 1):
        places.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (n, body.encode("latin-1"))
    table = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % p for p in places)
    out += b"trailer << /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, table)
    Path(path).write_bytes(out)


if __name__ == "__main__":
    fake_apk(HERE / "Wedding_Invitation.apk", "com.example.weddingcard",
             ["INTERNET", "READ_SMS", "RECEIVE_SMS", "READ_CONTACTS"])
    qr_poster(HERE / "refund-qr.png")
    bubble(HERE / "electricity-hi.png",
           ["प्रिय ग्राहक, आपकी बिजली आज रात", "9:30 बजे काट दी जाएगी क्योंकि", "पिछले महीने का बिल जमा नहीं है।",
            "तुरंत अधिकारी को फोन करें।"], "hi")
    bubble(HERE / "account-te.png",
           ["ప్రియమైన కస్టమర్, మీ బ్యాంక్ ఖాతా", "ఈ రాత్రి బ్లాక్ అవుతుంది.", "వెంటనే ఓటీపీ చెప్పండి."], "te")
    bubble(HERE / "sim-kn.png",
           ["ಪ್ರಿಯ ಗ್ರಾಹಕರೇ, ನಿಮ್ಮ ಸಿಮ್ ಕಾರ್ಡ್", "ಇಂದು ರಾತ್ರಿ ಬ್ಲಾಕ್ ಆಗುತ್ತದೆ.", "ತಕ್ಷಣ ನಿಮ್ಮ ಓಟಿಪಿ ಹೇಳಿ."], "kn")
    pdf(HERE / "traffic-challan.pdf",
        ["TRAFFIC E-CHALLAN NOTICE", "", "Vehicle: XX 00 AB 0000", "Amount due: Rs 1,000", "",
         "Pay immediately to avoid court action.", "", "", "View challan at parivahan.gov.in"],
        link="http://echallan-parivahan.pay-fine.example.top/challan.apk")
    pdf(HERE / "society-notice.pdf",
        ["GREEN PARK RESIDENTS ASSOCIATION", "", "The water tank will be cleaned on Sunday from 10 am to 1 pm.",
         "Please store water in advance.", "", "Thank you, Secretary"])
