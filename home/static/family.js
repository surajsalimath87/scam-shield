const NAME = {danger: 'Looks like a scam', doubt: 'Not sure', nothing_found: 'No warning sign found'};
const ANSWER = {yes: 'already opened it, paid or shared a code. Call now, and phone 1930 together.', no: 'has not opened it, paid or shared a code.', none: 'did not answer the question. Please call.'};
async function load() {
  const list = document.getElementById('list'), rows = await (await fetch('list')).json();
  list.textContent = rows.length ? '' : 'Nothing yet.';
  for (const c of rows) {
    const a = document.createElement('article'), h = document.createElement('h2'), p = document.createElement('p'), u = document.createElement('ul');
    h.textContent = c.verdict ? NAME[c.verdict] : 'Checking'; h.className = c.verdict || '';
    p.textContent = c.parent + ', ' + new Date(c.at * 1000).toLocaleString() + '. ' + (c.answer ? c.parent + ' ' + ANSWER[c.answer] : (c.call ? 'Call: ' + c.call + '.' : ''));
    if (c.answer === 'yes') p.className = 'danger';
    for (const r of (c.reasons || {en: []}).en) { const li = document.createElement('li'); li.textContent = r; u.append(li); }
    const steps = document.createElement('ol'); steps.className = 'steps';
    for (const s of c.steps) {
      const li = document.createElement('li'), t = document.createElement('time'), d = document.createElement('span');
      t.textContent = s.t.toFixed(1) + ' s'; d.textContent = s.text; d.className = s.kind; li.append(t, d); steps.append(li);
    }
    a.append(h, p, u, steps); list.append(a);
  }
  setTimeout(load, 1000);
}
load();
