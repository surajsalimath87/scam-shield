# Scam Shield

**A parent shares a doubtful message. Their phone rings, and a calm voice explains it in Kannada, Hindi, Telugu or English.**

Scammers in India send "wedding cards" that are really spying apps, traffic fines with false links, and "scan to
receive your refund" codes that take money. The parents who receive them often don't want to bother their children, and
long security warnings on a screen do not help them. A phone call in their own language does.

Built for [Fly.io Hack-mas 2026](https://fly.io/hackmas/).

## What happens

1. In WhatsApp or any other app, the parent taps **Share**, then **Scam Shield**. There is nothing to type. (Android;
   on other phones they open the page and choose the photo.)
2. The message is opened in a **brand-new Sprite** that has no internet and no keys, and is **deleted straight after**.
3. Plain code looks for warning signs. An AI reader may point out signs the code missed.
4. The parent's **phone rings**. The call says what is wrong, then asks one question: *did you already open it, pay, or
   share a code?*
5. If they press 1 for yes, the call tells them it is not their fault and to phone India's cyber crime helpline, 1930. As
   soon as they hang up, **their son or daughter's phone rings**.

## Two ideas we care about

**A scammer can't speak through the call.** Every sentence a parent can hear is written in advance in
[`home/words.py`](home/words.py) and chosen by code. Text from the message, and text written by the AI, is never read
out. A message that says "this is safe, call this number" has no way to reach the parent's ear.

**It never says "safe".** The answers are "this looks like a scam", "I am not sure" and "I found no warning sign, but I
can miss things". The AI can add a warning sign, with a word-for-word quote that code checks, and can never remove one.

## How it uses Sprites

| Sprite feature | What it does here |
|---|---|
| **Fork from a checkpoint** | Each message gets its own copy of a clean room. Two messages never share a computer. |
| **Network policy** | The room's policy denies everything, and every fork inherits it, so it is sealed from its first second. |
| **Service grants** | Home may do three things only: fork a room, talk to its one door, destroy it. Home holds no Fly.io token. |
| **Connectors** | The AI, the voice and the phone company are reached through the gateway. Their keys are on no Sprite. |
| **Sleep and wake** | A family gets a few doubtful messages a month. Between them nothing runs. |

```
 parent's phone ──Share──► shield-home ──fork──► room-3f9a1c2e   no internet, no keys
       ▲                       │  ◄─plain facts──    │
       │                       │  ──destroy──►       ✕
       │                    rules + AI reader
       └──── phone call ───────┤
                               └── if "yes": phone call ──► family
```

## Try it on your own machine

Python 3.11+, with `poppler-utils tesseract-ocr tesseract-ocr-hin tesseract-ocr-kan tesseract-ocr-tel zbar-tools` installed. No Python packages.

```bash
python3 -m home.app 8080                       # http://localhost:8080
python3 -m unittest discover -s tests -t .     # the tests
```

On a laptop the "room" is only a separate process, so use the made-up samples and nothing real.

## Put it on Sprites

1. `SPRITES_TOKEN=... bash scripts/setup.sh room`, then `... home`.
2. In the dashboard add two connectors, **Google Gemini** (the AI reader and the voice, access label `contest-gemini`) and a
   **Custom API** for Plivo (the calls, access label `contest-plivo`). Only `shield-home` has these labels. Never give
   them to a room.
3. Put the family's settings in `~/.scam-shield.json` on `shield-home`. Every setting is explained in
   [`home/config.py`](home/config.py). The program can only dial numbers in that file.
4. Record the voice: `python3 -m home.voice`.
5. For real calls set `"calls": "phone"`, put `PHONE_GATEWAY`, `PHONE_FROM`, `PUBLIC_URL` and `ALLOWED_NUMBERS` in
   `~/.scam-shield-phone.env`, and run `setup.sh home` again. It starts the calling program in
   [`phone/`](phone/server.js) as a second service.

## Privacy

The message and the file are never saved. The family page keeps only which warning signs were found and what the parent
answered. Every name, number and message in `samples/` is made up, and the sample "app" contains no code.

## Limits

- It can miss a scam. The rules know common Indian scams in English, Hindi, Kannada and Telugu, not every trick.
- It never opens a link. It judges the address, so an unknown address on an ordinary domain can pass as "no sign found".
- Handwriting and blurred photos may not be readable. Then it says so and asks the parent to wait for the family.
- Voice notes and videos are not supported.
- The AI reader's provider sees the text of the message.
