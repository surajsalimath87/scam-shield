// Plivo, reached through a Sprites connector. `gateway` is the connector's
// gateway_base_url, so no Plivo key exists in this process.

const escapeXml = (s) =>
  String(s).replace(/[<>&"']/g, (c) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;', "'": '&apos;' })[c]);

const VOICES = { 'en-IN': 'Polly.Aditi', 'hi-IN': 'Polly.Aditi', 'en-US': 'Polly.Joanna' };

function line(item, language) {
  if (item && typeof item === 'object' && item.audio) return `<Play>${escapeXml(item.audio)}</Play>`;
  const voice = VOICES[language];
  if (!voice) throw new Error(`No built-in voice for ${language}: pass { audio: url } lines instead`);
  return `<Speak voice="${voice}" language="${language}">${escapeXml(item)}</Speak>`;
}

export function plivo({ gateway, from, fetchImpl = fetch }) {
  return {
    name: 'plivo',

    async dial({ to, urls, ringSeconds, maxSeconds }) {
      const response = await fetchImpl(`${gateway.replace(/\/$/, '')}/Call/`, {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({
          from: from.replace('+', ''),
          to: to.replace('+', ''),
          answer_url: urls.answer,
          answer_method: 'POST',
          hangup_url: urls.ended,
          hangup_method: 'POST',
          ring_timeout: ringSeconds,
          time_limit: maxSeconds
        }),
        signal: AbortSignal.timeout(20_000)
      });
      const text = await response.text();
      if (!response.ok) throw new Error(`Plivo refused the call (${response.status}): ${text.slice(0, 300)}`);
      return { id: JSON.parse(text).request_uuid };
    },

    // What the phone company posts to us, in one common shape.
    readEvent(form) {
      return {
        digits: form.get('Digits') || '',
        speech: form.get('Speech') || '',
        cause: form.get('HangupCauseName') || form.get('HangupCause') || '',
        seconds: Number(form.get('Duration') || 0)
      };
    },

    render({ lines, ask, hangup }, { language, answerUrl, silentUrl, hints = [], keysOnly }) {
      // With keys only, listen from the question on, so a long opening cannot use up the waiting time.
      const early = ask && keysOnly ? lines.slice(0, -1) : [];
      const opening = early.map((item) => line(item, language)).join('');
      const spoken = lines.slice(early.length).map((item) => line(item, language)).join('');
      const body = ask
        ? `${opening}<GetInput${hints.length ? ` hints="${escapeXml(hints.join(','))}"` : ''} action="${escapeXml(answerUrl)}" method="POST" inputType="${keysOnly ? 'dtmf' : 'dtmf speech'}" ` +
          `numDigits="1" language="${language}" executionTimeout="20" speechEndTimeout="2">${spoken}</GetInput>` +
          `<Redirect method="POST">${escapeXml(silentUrl)}</Redirect>`
        : spoken;
      return {
        type: 'text/xml; charset=utf-8',
        body: `<?xml version="1.0" encoding="UTF-8"?><Response>${body}${hangup ? '<Hangup/>' : ''}</Response>`
      };
    }
  };
}
