// Turns what the person pressed or said into yes / no / other / none.
// "Yes" is deliberately strict: it needs key 1, or a reply made up only of
// words that mean yes. Anything unclear is never treated as permission.

const YES = [
  'yes', 'yeah', 'yep', 'yes please', 'approve', 'approved', 'allow', 'allow it', 'go ahead', 'do it',
  'yes go ahead', 'yes do it', 'yes allow it', 'yes approve',
  'हाँ', 'हां', 'जी', 'जी हाँ', 'जी हां', 'haan', 'ha', 'ji haan', 'ji',
  'అవును', 'అవునండి', 'సరే', 'avunu', 'avunandi', 'sare'
];
const NO_WORDS = [
  'no', 'nope', 'not', 'dont', 'stop', 'never', 'cancel', 'deny', 'reject', 'refuse', 'block', 'wait',
  'नहीं', 'नही', 'मत', 'रुको', 'ना', 'nahi', 'nahin', 'mat', 'ruko',
  'వద్దు', 'కాదు', 'లేదు', 'ఆపు', 'vaddu', 'kaadu', 'aapu'
];

export function normalise(text) {
  return String(text || '')
    .normalize('NFC')
    .toLowerCase()
    .replace(/['’]/g, '')
    .replace(/[^\p{L}\p{M}\p{N}\s]/gu, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

const YES_SET = new Set(YES.map(normalise));
const NO_SET = new Set(NO_WORDS.map(normalise));

export function readAnswer({ digits = '', speech = '' } = {}) {
  if (digits) {
    if (digits === '1') return 'yes';
    if (digits === '2') return 'no';
    return 'other';
  }
  const text = normalise(speech);
  if (!text) return 'none';
  if (text.split(' ').some((word) => NO_SET.has(word))) return 'no';
  // "yes yes" and "haan haan" are common on the phone.
  const words = text.split(' ');
  const once = words.every((w) => w === words[0]) ? words[0] : text;
  return YES_SET.has(once) ? 'yes' : 'other';
}
