"""Plain-code rules: which warning signs are present, and how bad is it?

The rules read the facts that came out of the sealed room. Those facts are
treated as hostile: sizes and types are checked again in clean().

Every sign has a weight. 3 = a scam sign on its own. 1 or 2 = needs company.
"""
import re
from urllib.parse import parse_qs, urlsplit

DANGER, DOUBT, NOTHING = "danger", "doubt", "nothing_found"

# Domains that only the real organisation can hold. RBI reserves .bank.in for
# banks, and the government of India controls .gov.in and .nic.in.
OFFICIAL_ENDINGS = (".bank.in", ".gov.in", ".nic.in")
BRANDS = {
    "sbi": ("sbi.co.in", "onlinesbi.sbi"), "hdfc": ("hdfcbank.com", "hdfc.com"),
    "icici": ("icicibank.com",), "axisbank": ("axisbank.com",), "kotak": ("kotak.com",),
    "parivahan": (), "echallan": (), "e-challan": (), "uidai": (), "aadhaar": (), "aadhar": (),
    "incometax": (), "pmkisan": (), "epfo": (), "indiapost": (), "india-post": (),
    "paytm": ("paytm.com",), "phonepe": ("phonepe.com",), "amazon": ("amazon.in", "amazon.com"),
    "flipkart": ("flipkart.com",), "irctc": ("irctc.co.in",), "jio": ("jio.com",),
    "airtel": ("airtel.in",), "whatsapp": ("whatsapp.com",), "kyc": (),
}
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "is.gd", "rb.gy", "shorturl.at",
              "goo.gl", "ow.ly", "tiny.cc", "rebrand.ly", "t.ly", "s.id"}
CHEAP_ENDINGS = (".xyz", ".top", ".icu", ".buzz", ".vip", ".click", ".loan", ".shop", ".live",
                 ".site", ".online", ".cc", ".club", ".work")
SPY_PERMISSIONS = {"READ_SMS", "RECEIVE_SMS", "SEND_SMS", "BIND_ACCESSIBILITY_SERVICE",
                   "BIND_NOTIFICATION_LISTENER_SERVICE", "SYSTEM_ALERT_WINDOW",
                   "REQUEST_INSTALL_PACKAGES", "BIND_DEVICE_ADMIN"}

# (sign, weight, pattern). Text is lower-cased first.
WORDS = [
    ("fake_arrest", 3, r"digital(?:ly)? arrest|video call.{0,60}(?:police|cbi|court|judge)|"
                       r"डिजिटल अरेस्ट|డిజిటల్ అరెస్ట్|"
                r"ಡಿಜಿಟಲ್ ಅರೆಸ್ಟ್"),
    ("police_threat", 2, r"arrest warrant|(?:legal|police|court) action|fir (?:has been|is|will be)|"
                         r"\b(?:cbi|narcotics|customs|enforcement directorate)\b.{0,80}"
                         r"(?:case|parcel|parsal|illegal|drugs|arrest)|money laundering|"
                         r"गिरफ्तार|गिरफ़्तार|कानूनी कार्रवाई|అరెస్ట్|చట్టపరమైన చర్య|"
                r"ಅರೆಸ್ಟ್ ಮಾಡ|ಬಂಧಿಸ|ಕಾನೂನು ಕ್ರಮ"),
    ("keep_secret", 2, r"do(?:n't| not) (?:tell|inform) (?:anyone|anybody|your family|family)|"
                       r"किसी को (?:मत|न|ना|नहीं) बता|ఎవరికీ చెప్ప(?:కండి|వద్దు|కు)|"
                r"ಯಾರಿಗೂ ಹೇಳಬೇಡಿ"),
    ("remote_app", 3, r"\b(?:anydesk|any desk|teamviewer|quick ?support|rustdesk|airdroid)\b"),
    ("account_threat", 1, r"\bkyc\b|(?:account|card|sim|number|yono).{0,40}(?:block|suspend|deactivat|expir|freez)|"
                          r"(?:खाता|अकाउंट|सिम|कार्ड).{0,30}(?:बंद|ब्लॉक)|केवाईसी|"
                          r"(?:ఖాతా|అకౌంట్|సిమ్|కార్డ్).{0,30}(?:బ్లాక్|నిలిపి|మూసి)|కేవైసీ|"
                r"(?:ಖಾತೆ|ಅಕೌಂಟ್|ಸಿಮ್|ಕಾರ್ಡ್).{0,30}(?:ಬ್ಲಾಕ್|ಬಂದ್|ಸ್ಥಗಿತ)|ಕೆವೈಸಿ"),
    ("power_cut", 2, r"(?:electricity|power|bijli).{0,60}(?:disconnect|cut)|बिजली.{0,40}(?:काट|कट)|"
                     r"(?:విద్యుత్|కరెంట్|కరెంటు).{0,40}(?:కట్|నిలిపి|తొలగి)|"
                r"(?:ವಿದ್ಯುತ್|ಕರೆಂಟ್).{0,40}(?:ಕಟ್|ಕಡಿತ|ನಿಲ್ಲಿಸ)"),
    ("prize", 2, r"\blottery\b|lucky (?:draw|winner)|you(?: have|'ve)? won\b|\bkbc\b|"
                 r"लॉटरी|इनाम|जीत लिया|లాటరీ|బహుమతి గెలు|"
                r"ಲಾಟರಿ|ಬಹುಮಾನ ಗೆದ್ದ"),
    ("fee_first", 2, r"(?:processing|registration|delivery|customs|clearance|activation|refundable) "
                     r"(?:fee|charge|deposit)|(?:प्रोसेसिंग|रजिस्ट्रेशन) (?:फीस|शुल्क)|ప్రాసెసింగ్ ఫీజు|"
                r"(?:ಪ್ರೊಸೆಸಿಂಗ್|ನೋಂದಣಿ) (?:ಫೀ|ಶುಲ್ಕ)"),
    ("easy_job", 2, r"(?:earn|kama[oe]|salary).{0,50}(?:daily|per day|a day|from home|roz)|"
                    r"part.?time job|like youtube videos|"
                    r"घर बैठे.{0,40}कमा|ఇంటి నుండి.{0,40}సంపాది|"
                r"ಮನೆಯಿಂದಲೇ.{0,40}(?:ಗಳಿಸ|ಸಂಪಾದ)"),
    ("family_stranger", 2, r"(?:this is|it'?s) my new number|new number.{0,60}(?:urgent|money|send)|"
                           r"नया नंबर.{0,80}(?:पैसे|भेज)|కొత్త నంబర్.{0,80}(?:డబ్బు|పంప)|"
                r"ಹೊಸ ನಂಬರ್.{0,80}(?:ಹಣ|ದುಡ್ಡು|ಕಳುಹಿಸ)"),
    ("rush", 1, r"\btonight\b|\bimmediately\b|\burgent(?:ly)?\b|within \d+ ?(?:hour|hr|minute|min)|last (?:warning|chance)|"
                r"तुरंत|आज रात|जल्दी|వెంటనే|ఈ రాత్రి|అర్జెంట్|"
                r"ತಕ್ಷಣ|ಇಂದು ರಾತ್ರಿ|ಕೂಡಲೇ|ಅರ್ಜೆಂಟ್"),
]
ASK_SECRET = re.compile(
    r"(?:share|send|tell|give|forward|enter|provide|confirm|bata|bhej).{0,40}\b(?:otp|cvv|upi pin|atm pin|pin|password)\b|"
    r"\b(?:otp|cvv|pin)\b.{0,20}(?:batao|bataiye|bhejo|bhejiye|share karo)|"
    r"(?:ओटीपी|otp|पिन).{0,30}(?:बताएं|बताइए|बताओ|भेजें|भेजिए|शेयर करें)|"
    r"(?:ఓటీపీ|otp|పిన్).{0,30}(?:చెప్పండి|పంపండి|షేర్ చేయండి)|"
    r"(?:ಓಟಿಪಿ|ಒಟಿಪಿ|otp|ಪಿನ್).{0,30}(?:ಹೇಳಿ|ಕಳುಹಿಸಿ|ಕೊಡಿ|ಶೇರ್ ಮಾಡಿ)")
SECRET = re.compile(r"\b(?:otp|pin|cvv|password)\b|ओटीपी|पिन|పిన్|ఓటీపీ|ಪಿನ್|ಓಟಿಪಿ|ಒಟಿಪಿ")
NEGATED = re.compile(r" न |\b(?:never|not|don't|dont|no one|nobody|avoid|mat|na)\b|न करें|ना करें|नहीं|कभी|मत |"
                     r"వద్దు|కండి|చేయకండి|ఎప్పుడూ|ಬೇಡಿ|ಬಾರದು|ಎಂದಿಗೂ|ಯಾರಿಗೂ")
NAMES = set(BRANDS) | {d.split(".")[0] for owned in BRANDS.values() for d in owned}
APK_LINK = re.compile(r"\.apk(?:$|[?#])", re.I)


def clean(facts):
    """Trust nothing about the shape of what the room sent back."""
    facts = facts if isinstance(facts, dict) else {}

    def strings(key, most, longest):
        got = facts.get(key)
        got = got if isinstance(got, list) else []
        return [s[:longest] for s in got if isinstance(s, str)][:most]

    text = facts.get("text")
    kind = facts.get("kind")
    return {
        "kind": kind if kind in ("text", "image", "pdf", "app", "archive", "too_big") else "unreadable",
        "text": text[:12_000] if isinstance(text, str) else "",
        "links": strings("links", 40, 500), "hidden_links": strings("hidden_links", 40, 500),
        "qr": strings("qr", 10, 500), "permissions": strings("permissions", 200, 60),
        "pdf_script": facts.get("pdf_script") is True,
    }


def host_of(link):
    link = link if "://" in link else "http://" + link
    try:
        return (urlsplit(link).hostname or "").lower().rstrip(".")
    except ValueError:
        return ""


def within(host, domain):
    return host == domain or host.endswith("." + domain)


def is_official(host):
    return host.endswith(OFFICIAL_ENDINGS) or host == "wa.me" or any(
        within(host, d) for owned in BRANDS.values() for d in owned)


def check_link(link):
    """Yield (sign, weight) for one link. The link is never opened."""
    host = host_of(link)
    if not host:
        return
    if APK_LINK.search(link.split("#")[0]):
        yield "app_link", 3
    if is_official(host):
        return
    if re.fullmatch(r"[\d.]+", host) or "xn--" in host or "@" in urlsplit(
            link if "://" in link else "http://" + link).netloc:
        yield "disguised_link", 3
    tokens = re.split(r"[.-]", host)
    for brand in NAMES:
        if brand in tokens or (len(brand) > 4 and brand in host):
            yield "copycat_link", 3
            break
    if host in SHORTENERS:
        yield "short_link", 1
    elif host.endswith(CHEAP_ENDINGS):
        yield "odd_link", 1


def find_signs(facts):
    """Return {sign: {"weight": n, "proof": str}}."""
    signs = {}

    def add(sign, weight, proof):
        if sign not in signs or signs[sign]["weight"] < weight:
            signs[sign] = {"weight": weight, "proof": " ".join(proof.split())[:160]}

    text = facts["text"].lower().replace("’", "'")
    flat = re.sub(r"\s+", " ", text)
    for sign, weight, pattern in WORDS:
        hit = re.search(pattern, flat)
        if hit and sign == "keep_secret" and SECRET.search(flat[max(0, hit.start() - 40):hit.end() + 30]):
            continue  # "do not tell anyone your OTP" is good advice, not a scam
        if hit:
            add(sign, weight, hit.group(0))
    for hit in ASK_SECRET.finditer(flat):
        nearby = flat[max(0, hit.start() - 25):hit.end() + 12]
        if not NEGATED.search(nearby):
            add("asks_secret", 3, hit.group(0))
            break

    for link in facts["links"] + facts["hidden_links"]:
        if link.lower().startswith("upi:"):
            add("pay_request", 2, link)
            continue
        for sign, weight in check_link(link):
            add(sign, weight, link)
    for code in facts["qr"]:
        if code.lower().startswith("upi:"):
            payee = parse_qs(urlsplit(code).query).get("pa", ["?"])[0]
            receive = re.search(r"receive|refund|cashback|credit|prize|won|पाने|प्राप्त|इनाम|రీఫండ్|బహుమతి|పొంద|ಬಹುಮಾನ|ರೀಫಂಡ್|ಪಡೆಯ", flat)
            add("qr_takes_money" if receive else "pay_request", 3 if receive else 2, "UPI: " + payee)
        else:
            for sign, weight in check_link(code):
                add(sign, weight, code)

    if facts["kind"] == "app":
        spying = sorted(SPY_PERMISSIONS & set(facts["permissions"]))
        add("spy_app" if spying else "app_file", 3, ", ".join(spying) or "APK file")
    if facts["pdf_script"]:
        add("pdf_script", 2, "program inside the PDF")
    return signs


def level(signs):
    """Turn signs into one of three answers. "Safe" is not one of them."""
    weights = [s["weight"] for s in signs.values()]
    if not weights:
        return NOTHING
    if max(weights) >= 3 or sum(weights) >= 3:
        return DANGER
    return DOUBT if sum(weights) >= 2 else NOTHING
