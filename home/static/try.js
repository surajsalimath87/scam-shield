const $ = id => document.getElementById(id);
const VERDICT = {danger: 'Looks like a scam', doubt: 'Not sure. Ask family first', nothing_found: 'No warning sign found (which is not the same as safe)'};
const YESNO = {en: ['Yes', 'No'], hi: ['हाँ', 'नहीं'], kn: ['ಹೌದು', 'ಇಲ್ಲ'], te: ['అవును', 'కాదు']};
const VOICE = {en: 'en-IN', hi: 'hi-IN', kn: 'kn-IN', te: 'te-IN'};
let lang = 'en', run = 0, current = null;

document.querySelectorAll('[data-lang]').forEach(b => b.onclick = () => {
  lang = b.dataset.lang;
  document.querySelectorAll('[data-lang]').forEach(o => o.setAttribute('aria-pressed', o === b));
});
document.querySelectorAll('[data-sample]').forEach(b => b.onclick = () => start({sample: b.dataset.sample}));
$('paste').onclick = () => $('text').value.trim() && start({text: $('text').value});

const pause = ms => new Promise(r => setTimeout(r, ms));

const player = new Audio();
let voices = {};

// Play the recorded line. Without a recording use the device's own voice, and
// without that show the line long enough to read.
function speak(text, code) {
  const reading = 900 + text.length * 45;
  if (voices[text]) return new Promise(done => {
    player.src = voices[text]; player.onended = player.onerror = done;
    player.play().catch(() => pause(reading).then(done));
  });
  const voice = window.speechSynthesis && speechSynthesis.getVoices().find(v => v.lang.replace('_', '-').startsWith(code.slice(0, 2)));
  if (!voice) return pause(reading);
  return new Promise(done => {
    const u = new SpeechSynthesisUtterance(text);
    u.voice = voice; u.lang = code; u.onend = u.onerror = done;
    speechSynthesis.speak(u);
    setTimeout(done, reading * 2.5);
  });
}

function hush() {
  player.pause(); player.onended?.();
  if (window.speechSynthesis) speechSynthesis.cancel();
}

async function say(texts, code, me) {
  for (const text of texts) {
    if (me !== run) return;
    document.querySelectorAll('.lines .now').forEach(p => p.classList.remove('now'));
    const p = document.createElement('p');
    p.textContent = text; p.lang = code; p.className = 'now';
    $('lines').append(p);
    p.scrollIntoView({block: 'nearest', behavior: 'smooth'});
    await speak(text, code);
  }
}

async function start(what) {
  const me = ++run, code = VOICE[lang], used = lang;
  hush();
  $('result').hidden = false; $('steps').textContent = ''; $('verdict').textContent = ''; $('proof').textContent = '';
  $('lines').textContent = ''; $('keys').hidden = true; $('who').textContent = "Lakshmi's phone"; $('state').textContent = 'Checking the message';
  const sent = await fetch('/try', {method: 'POST', body: JSON.stringify({...what, lang})});
  const reply = await sent.json();
  if (!sent.ok) { $('state').textContent = 'Waiting'; $('verdict').textContent = reply.error; return; }
  let c, shown = 0;
  do {
    await pause(400);
    if (me !== run) return;
    c = await (await fetch('/case/' + reply.id)).json();
    for (; shown < c.steps.length; shown++) {
      const s = c.steps[shown], li = document.createElement('li'), t = document.createElement('time'), d = document.createElement('span');
      t.textContent = s.t.toFixed(1) + ' s'; d.textContent = s.text; d.className = s.kind; li.append(t, d); $('steps').append(li);
    }
  } while (!c.verdict);
  voices = c.voice;
  current = {id: c.id, script: c.script, code, me};
  $('verdict').textContent = VERDICT[c.verdict]; $('verdict').className = 'verdict ' + c.verdict;
  for (const text of c.reasons.en) { const li = document.createElement('li'); li.textContent = text; $('proof').append(li); }
  $('who').textContent = 'Scam Shield'; $('state').textContent = 'Ringing';
  await pause(1500);
  if (me !== run) return;
  $('state').textContent = 'On the call';
  await say(c.script.lines, code, me);
  if (me !== run) return;
  if (!c.script.question) { $('state').textContent = 'Call ended'; return; }
  [$('yes').textContent, $('no').textContent] = YESNO[used];
  $('keys').hidden = false;
  await say([c.script.question], code, me);
}

document.querySelectorAll('[data-answer]').forEach(b => b.onclick = async () => {
  const {id, script, code, me} = current, answer = b.dataset.answer;
  $('keys').hidden = true;
  hush();
  const reply = await (await fetch('/case/' + id + '/answer', {method: 'POST', body: answer})).json();
  await say([script.answers[answer]], code, me);
  if (me !== run) return;
  $('state').textContent = 'Call ended';
  if (reply.family_script) {
    voices = reply.voice;
    $('who').textContent = "Ravi's phone"; $('state').textContent = 'Calling the family'; $('lines').textContent = '';
    await say(reply.family_script.lines, 'en-IN', me);
    if (me === run) $('state').textContent = 'Call ended';
  }
});
