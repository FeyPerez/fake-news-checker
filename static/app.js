// ---- SETTINGS ----
// Normal: talks to the Flask server (/predict and /health).
// Add ?mock=1 to the address to see sample answers without a server.
const USE_MOCK = new URLSearchParams(window.location.search).get('mock') === '1';

const $ = id => document.getElementById(id);

// Sample answer in the agreed JSON format. These numbers are NOT real results.
const MOCK_ANSWER = {
  label: "fake",
  p_fake: 0.87,
  language: "Taglish",
  top_words: [
    { word: "breaking", weight: 0.31 },
    { word: "watch", weight: 0.22 },
    { word: "umano", weight: -0.18 },
    { word: "said", weight: -0.27 },
    { word: "spokesman", weight: -0.12 }
  ],
  explain_method: "gradient_x_input",
  model_version: "mock (not a real result)",
  time_ms: 12.3,
  warnings: ["Mixed language detected"]
};

// ---- GET AN ANSWER ----
async function getPrediction(text) {
  if (USE_MOCK) {
    await new Promise(r => setTimeout(r, 600)); // pretend to think
    return { ok: true, data: MOCK_ANSWER };
  }
  const res = await fetch('/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text })
  });
  return { ok: res.ok, data: await res.json() };
}

// ---- SMALL HELPERS ----
function animateNumber(el, to, ms) {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    el.textContent = to.toFixed(1) + '%';
    return;
  }
  const t0 = performance.now();
  (function tick(now) {
    const k = Math.min(1, (now - t0) / ms);
    const eased = 1 - Math.pow(1 - k, 3);
    el.textContent = (to * eased).toFixed(1) + '%';
    if (k < 1) requestAnimationFrame(tick);
  })(t0);
}

let lastSummary = '';
function setStatus(msg, isError) {
  const el = $('status');
  el.textContent = msg;
  el.classList.toggle('error', Boolean(isError && msg));
}

function updateCounter() {
  const t = $('text').value;
  const words = t.trim() ? t.trim().split(/\s+/).length : 0;
  $('counter').textContent = words + ' words, ' + t.length + ' characters';
}

function resetResult() {
  $('highlights').innerHTML = '';
  $('empty').hidden = false;
  $('resultBody').hidden = true;
  $('copyBtn').hidden = true;
  $('sheet').classList.remove('is-fake', 'is-real');
  $('kVerdict').textContent = 'None yet';
  $('kVerdict').className = '';
  $('kProb').textContent = 'N/A';
  $('kLang').textContent = 'N/A';
  $('kTime').textContent = 'N/A';
}

// ---- HIGHLIGHT WORDS INSIDE THE ARTICLE ----
// Whole words only, ignoring upper/lower case. Stronger color = bigger weight.
function renderHighlights(text, topWords) {
  const box = $('highlights');
  box.innerHTML = '';
  if (!text) return;

  const MAX = 20000;
  const shown = text.length > MAX ? text.slice(0, MAX) : text;
  const weights = new Map();
  let maxAbs = 0;
  topWords.forEach(t => {
    weights.set(String(t.word).toLowerCase(), Number(t.weight));
    maxAbs = Math.max(maxAbs, Math.abs(Number(t.weight)));
  });

  const title = document.createElement('h3');
  title.textContent = 'Your article with highlights';
  const legend = document.createElement('p');
  legend.className = 'legend';
  legend.textContent = 'Solid underline pushes toward fake. Dotted underline pushes toward real. A stronger color means a bigger push.';

  const body = document.createElement('div');
  body.className = 'hl-text';
  const re = /(\p{L}+)|([^\p{L}]+)/gu;
  let m;
  while ((m = re.exec(shown)) !== null) {
    const key = m[1] ? m[1].toLowerCase() : null;
    if (key && weights.has(key)) {
      const w = weights.get(key);
      const mark = document.createElement('mark');
      mark.className = w > 0 ? 'hl-fake' : 'hl-real';
      mark.style.setProperty('--s', (0.25 + 0.75 * Math.abs(w) / (maxAbs || 1)).toFixed(2));
      mark.textContent = m[0];
      body.appendChild(mark);
    } else {
      body.appendChild(document.createTextNode(m[0]));
    }
  }

  const note = document.createElement('p');
  note.className = 'note';
  note.textContent = 'These words influenced the model. They are not proof that the article is false.'
    + (text.length > MAX ? ' Only the first 20,000 characters are shown.' : '');

  box.append(title, legend, body, note);
}

// ---- SHOW AN ANSWER ----
function render(data, articleText) {
  const isFake = data.label === 'fake';
  const pct = Math.max(0, Math.min(100, Number(data.p_fake) * 100));
  const cls = isFake ? 'is-fake' : 'is-real';
  const verdict = isFake ? 'Fake' : 'Real';

  // Result sheet
  $('sheet').classList.remove('is-fake', 'is-real');
  $('sheet').classList.add(cls);
  $('verdict').className = 'verdict ' + cls;
  $('verdictIcon').textContent = isFake ? '!' : '\u2713';
  $('label').textContent = verdict;
  animateNumber($('pfake'), pct, 900);
  $('meter').setAttribute('aria-valuenow', pct.toFixed(1));
  $('meterFill').className = 'meter-fill ' + cls;
  $('meterFill').style.width = '0%';
  void $('meterFill').offsetWidth;
  $('meterFill').style.width = pct + '%';
  $('lang').textContent = data.language || 'Unknown';
  $('model').textContent = data.model_version || 'Unknown';
  $('time').textContent = data.time_ms != null ? Number(data.time_ms).toFixed(1) + ' ms' : 'N/A';

  // Summary strip
  $('kVerdict').textContent = verdict;
  $('kVerdict').className = cls;
  animateNumber($('kProb'), pct, 900);
  $('kLang').textContent = data.language || 'Unknown';
  $('kTime').textContent = data.time_ms != null ? Number(data.time_ms).toFixed(1) + ' ms' : 'N/A';

  // Warnings
  const wBox = $('warnings');
  wBox.innerHTML = '';
  (data.warnings || []).forEach(w => {
    const p = document.createElement('p');
    p.className = 'alert';
    p.textContent = w === 'Mixed language detected'
      ? 'Mixed language detected. Language detection is less certain for mixed text.'
      : w;
    wBox.appendChild(p);
  });

  // Word chips (arrows as well as colors, so it works for color-blind readers)
  const chips = $('words');
  chips.innerHTML = '';
  (data.top_words || [])
    .slice()
    .sort((a, b) => Math.abs(b.weight) - Math.abs(a.weight))
    .slice(0, 15)
    .forEach((item, i) => {
      const toFake = item.weight > 0;
      const chip = document.createElement('span');
      chip.className = 'chip ' + (toFake ? 'to-fake' : 'to-real');
      chip.style.animationDelay = (i * 70 + 300) + 'ms';
      chip.textContent = (toFake ? '\u25B2 ' : '\u25BC ') + item.word + ' ';
      const small = document.createElement('small');
      small.textContent = (toFake ? '+' : '') + Number(item.weight).toFixed(2);
      chip.appendChild(small);
      chips.appendChild(chip);
    });

  // "Why this result?" list
  const METHODS = {
    lr_weights: 'the model\u2019s own word weights',
    integrated_gradients: 'a gradient-based method that traces the answer back to words',
    gradient_x_input: 'gradient \u00d7 input, a fast method that traces the answer back to each word',
    lime: 'LIME, which tests small changes to the text'
  };
  const words = (data.top_words || []).slice().sort((a, b) => Math.abs(b.weight) - Math.abs(a.weight));
  const towardFake = words.filter(w => w.weight > 0).slice(0, 3).map(w => w.word);
  const towardReal = words.filter(w => w.weight < 0).slice(0, 3).map(w => w.word);
  const reasons = [
    'The model estimates a ' + pct.toFixed(1) + '% probability that this text is fake. The label comes from the model\u2019s decision cut-off, not from checking facts.',
    'It compares the writing with the real and fake articles it learned from. It cannot tell whether a claim is true.'
  ];
  if (towardFake.length) reasons.push('Words pushing toward fake: ' + towardFake.join(', ') + '.');
  if (towardReal.length) reasons.push('Words pushing toward real: ' + towardReal.join(', ') + '.');
  if (data.explain_method && METHODS[data.explain_method]) {
    reasons.push('The word list was produced with ' + METHODS[data.explain_method] + '.');
  }
  if (data.language === 'Taglish') {
    reasons.push('Mixed Filipino and English text is harder, so language detection is less certain.');
  }
  const why = $('whyList');
  why.innerHTML = '';
  reasons.forEach(r => {
    const li = document.createElement('li');
    li.textContent = r;
    why.appendChild(li);
  });

  // Copy summary
  lastSummary = 'Fake News Checker result: ' + verdict + '. Estimated probability of FAKE: ' + pct.toFixed(1) +
    '%. Language: ' + (data.language || 'Unknown') + '. Model: ' + (data.model_version || 'Unknown') + '.' +
    (words.length ? ' Key words: ' + words.slice(0, 8).map(w => w.word).join(', ') + '.' : '');
  $('copyBtn').hidden = false;
  $('copyBtn').textContent = 'Copy summary';
  renderHighlights(articleText, data.top_words || []);

  $('empty').hidden = true;
  $('resultBody').hidden = false;
  const body = $('resultBody');
  body.classList.remove('reveal');
  void body.offsetWidth;
  body.classList.add('reveal');
  document.dispatchEvent(new CustomEvent('checker:result', { detail: { label: data.label } }));
}

// ---- TEXT BOX ----
$('text').addEventListener('input', updateCounter);
$('text').addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') $('checkBtn').click();
});

// ---- UPLOAD BUTTON ----
$('uploadBtn').onclick = () => $('file').click();

$('file').onchange = e => {
  const f = e.target.files[0];
  if (!f) return;
  if (!f.name.toLowerCase().endsWith('.txt')) {
    setStatus('Only .txt files can be uploaded. Choose a .txt file or paste the text instead.', true);
    e.target.value = '';
    return;
  }
  if (f.size > 200 * 1024) {
    setStatus('That file is too large. The limit is about 200 KB.', true);
    e.target.value = '';
    return;
  }
  const reader = new FileReader();
  reader.onload = () => {
    $('text').value = reader.result;
    updateCounter();
    setStatus('');
  };
  reader.readAsText(f);
  e.target.value = '';
};

// ---- COPY BUTTON ----
$('copyBtn').onclick = async () => {
  try {
    await navigator.clipboard.writeText(lastSummary);
    $('copyBtn').textContent = 'Copied';
  } catch (err) {
    $('copyBtn').textContent = 'Copy not available';
  }
  setTimeout(() => { $('copyBtn').textContent = 'Copy summary'; }, 1800);
};

// ---- CLEAR BUTTON ----
$('clearBtn').onclick = () => {
  $('text').value = '';
  updateCounter();
  setStatus('');
  resetResult();
  document.dispatchEvent(new CustomEvent('checker:reset'));
  $('text').focus();
};

// ---- CHECK BUTTON ----
$('checkBtn').onclick = async () => {
  const text = $('text').value.trim();
  if (!text) {
    setStatus('Add some text first. Paste an article or upload a .txt file.', true);
    return;
  }
  setStatus('Checking...');
  $('checkBtn').disabled = true;
  $('checkBtn').classList.add('busy');
  document.dispatchEvent(new CustomEvent('checker:start'));

  try {
    const { ok, data } = await getPrediction(text);
    if (!ok) {
      setStatus(data.error || 'Something went wrong. Please try again.', true);
      return;
    }
    render(data, text);
    setStatus('');
  } catch (err) {
    setStatus('Could not reach the server. Check your connection and try again.', true);
  } finally {
    $('checkBtn').disabled = false;
    $('checkBtn').classList.remove('busy');
    document.dispatchEvent(new CustomEvent('checker:stop'));
  }
};

// ---- MODEL LABEL (top right) ----
async function showModelName() {
  const pill = $('modelPill');
  if (!pill) return;
  if (USE_MOCK) {
    pill.textContent = 'Demo mode: sample answers';
    return;
  }
  try {
    const res = await fetch('/health');
    const info = await res.json();
    pill.textContent = 'Model: ' + (info.model_version || 'unknown');
  } catch (err) {
    pill.textContent = 'Server not reachable';
  }
}

updateCounter();
showModelName();
