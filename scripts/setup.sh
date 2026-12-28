#!/usr/bin/env bash
# Builds Scam Shield on Fly.io Sprites 2, from your own machine.
#   SPRITES_TOKEN=... bash scripts/setup.sh room     the sealed template
#   SPRITES_TOKEN=... bash scripts/setup.sh home     the app (run again to update it)
# Afterwards add the connectors in the dashboard (see README) and allow them
# for shield-home only, never for shield-room.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${SPRITES_TOKEN:?Set SPRITES_TOKEN}"
API=${SPRITES_API:-https://api.sprites.dev/v1}

api() { # method path [curl options]
  local method=$1 path=$2; shift 2
  curl -sS --fail-with-body -X "$method" "$API$path" -H "Authorization: Bearer $SPRITES_TOKEN" \
    -H "Sprites-Api-Version: 2026-12-01" "$@"
}
json() { api "$1" "$2" -H "Content-Type: application/json" -d "$3" && echo; }
make_sprite() { api GET "/sprites/$1" >/dev/null 2>&1 || json POST /sprites "{\"name\":\"$1\",\"labels\":[\"$1\"]}"; }
put() { api PUT "/sprites/$1/fs/write?path=$3" -H "Content-Type: application/octet-stream" --data-binary @"$2" >/dev/null; }
run() { # sprite command. Shows the output and fails if the command failed.
  json POST "/sprites/$1/exec" "$(python3 -c 'import json,sys; print(json.dumps({"command": sys.argv[1], "timeout_ms": 600000}))' "$2")" |
    python3 -c 'import json,sys
last = [json.loads(l) for l in sys.stdin if l.strip()][-1]
print(last.get("stdout", ""), last.get("stderr", ""), sep="", end="")
sys.exit(0 if last.get("exit_status") == 0 else "command failed: %s" % last.get("error", last.get("exit_status")))'
}
grant() { # id service source target why
  api GET "/service-grants/$2/$1" >/dev/null 2>&1 || json POST /service-grants "{\"id\":\"$1\",\"service_name\":\"$2\",\"source\":{\"labels_all\":[\"$3\"]},\"target\":{\"labels_all\":[\"$4\"]},\"description\":\"$5\"}"
}

room() {
  local checkpoint; checkpoint=$(sed -n 's/.*"room_checkpoint": "\([^"]*\)".*/\1/p' home/config.py)
  make_sprite shield-room
  # Open the network while the empty template is being built. Rooms made meanwhile
  # would not be sealed, so do not update the room while people are using it.
  api DELETE /sprites/shield-room/policy/network >/dev/null 2>&1 || true
  run shield-room 'sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3 poppler-utils tesseract-ocr tesseract-ocr-hin tesseract-ocr-kan tesseract-ocr-tel zbar-tools >/dev/null && sudo mkdir -p /opt/room'
  put shield-room room/opener.py /opt/room/opener.py
  json PUT /sprites/shield-room/services/open '{"endpoint":{"port":8080,"protocol":"http"},"process":{"argv":["python3","/opt/room/opener.py","8080"]}}'
  # Seal it, then save the clean copy that every message gets a fork of.
  json POST /sprites/shield-room/policy/network '{"rules":[{"domain":"*","action":"deny"}]}'
  run shield-room 'if curl -sS -m 5 https://example.com >/dev/null 2>&1; then echo NOT SEALED; exit 1; else echo sealed; fi'
  json POST /sprites/shield-room/checkpoint "{\"id\":\"$checkpoint\",\"comment\":\"sealed and empty\"}"
}

home() {
  make_sprite shield-home
  # The labels our Gemini and Plivo connectors ask for. Never give them to a room.
  json PUT /sprites/shield-home '{"labels":["shield-home","contest-gemini","contest-plivo"]}'
  tar --exclude='__pycache__' -czf /tmp/shield.tgz home phone samples
  put shield-home /tmp/shield.tgz /tmp/shield.tgz
  run shield-home 'mkdir -p ~/scam-shield && tar -xzf /tmp/shield.tgz -C ~/scam-shield && { [ -f ~/.scam-shield.json ] || echo "{\"room\": \"fork\"}" > ~/.scam-shield.json; }'
  json PUT /sprites/shield-home/services/http '{"endpoint":{"port":8080,"protocol":"http"},"process":{"argv":["/bin/sh","-lc","cd ~/scam-shield && exec python3 -m home.app 8080"]}}'
  json PUT /sprites/shield-home '{"url_settings":{"auth":"public"}}'
  json POST /sprites/shield-home/services/http/restart '{}'
  # The calls, only when the settings ask for them. This service is public because
  # the phone company reports to it; it answers on secret addresses only.
  if run shield-home 'grep -q "\"calls\": *\"phone\"" ~/.scam-shield.json'; then
    json PUT /sprites/shield-home/services/phone '{"endpoint":{"port":8081,"protocol":"http"},"process":{"argv":["/bin/sh","-lc","set -a; . ~/.scam-shield-phone.env; cd ~/scam-shield/phone && exec node server.js"]}}'
    json PUT /sprites/shield-home '{"url_settings":{"auth":"public","services":{"phone":{"auth":"public"}}}}'
    json POST /sprites/shield-home/services/phone/restart '{}'
  fi
  # Everything home may do to a room. It holds no Fly.io token.
  grant home-opens-door open shield-home shield-room "Hand a message to a room and read the facts"
  grant home-forks-room sprite.fork shield-home shield-room "Make a room for one message"
  grant home-ends-room sprite.destroy shield-home shield-room "Delete the room afterwards"
}

case ${1:-} in room) room ;; home) home ;; *) sed -n '2,7p' "$0"; exit 1 ;; esac
