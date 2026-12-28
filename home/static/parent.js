const $ = id => document.getElementById(id), box = document.querySelector('main');
const T = {
  en: {title: 'Got a strange message?', how: 'Share it here before you tap it. I will check it and phone you.', photo: 'Choose photo or file', send: 'Check it', wait: 'Checking. Your phone will ring soon.'},
  hi: {title: 'कोई अजीब मैसेज आया है?', how: 'उसे दबाने से पहले यहाँ भेजिए। मैं जाँचकर आपको फ़ोन करूँगा।', photo: 'फ़ोटो या फ़ाइल चुनिए', send: 'जाँच कीजिए', wait: 'जाँच हो रही है। अभी आपके पास फ़ोन आएगा।'},
  kn: {title: 'ವಿಚಿತ್ರ ಮೆಸೇಜ್ ಬಂದಿದೆಯಾ?', how: 'ಅದನ್ನು ಒತ್ತುವ ಮೊದಲು ಇಲ್ಲಿ ಕಳುಹಿಸಿ. ನಾನು ಪರಿಶೀಲಿಸಿ ನಿಮಗೆ ಫೋನ್ ಮಾಡುತ್ತೇನೆ.', photo: 'ಫೋಟೋ ಅಥವಾ ಫೈಲ್ ಆರಿಸಿ', send: 'ಪರಿಶೀಲಿಸಿ', wait: 'ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೇನೆ. ಈಗ ನಿಮಗೆ ಫೋನ್ ಬರುತ್ತದೆ.'},
  te: {title: 'వింత మెసేజ్ వచ్చిందా?', how: 'దాన్ని నొక్కే ముందు ఇక్కడ పంపండి. నేను పరిశీలించి మీకు ఫోన్ చేస్తాను.', photo: 'ఫోటో లేదా ఫైల్ ఎంచుకోండి', send: 'పరిశీలించండి', wait: 'పరిశీలిస్తున్నాను. ఇప్పుడే మీకు ఫోన్ వస్తుంది.'},
}[box.dataset.lang];
for (const id of ['title', 'how', 'photo', 'send']) $(id).textContent = T[id];
$('photo').onclick = () => $('file').click();
$('file').onchange = () => { if ($('file').files.length) $('photo').textContent = $('file').files[0].name; };

const id = new URLSearchParams(location.search).get('c');
async function look() {
  const reply = await fetch('/case/' + encodeURIComponent(id));
  if (!reply.ok) { $('wait').hidden = true; $('ask').hidden = false; return; }
  const c = await reply.json();
  if (!c.verdict) return setTimeout(look, 700);
  $('status').textContent = c.script.lines[1]; $('status').className = c.verdict;
  for (const line of c.script.lines.slice(2)) { const li = document.createElement('li'); li.textContent = line; $('why').append(li); }
}
if (id) { $('ask').hidden = true; $('wait').hidden = false; $('status').textContent = T.wait; look(); }
