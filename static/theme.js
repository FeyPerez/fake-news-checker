// Light/dark mode and color palettes (every palette now has a light AND a dark version).
// Default is "Auto": the page slowly drifts through four palettes by itself.
// Clicking a color dot pins that palette. The Auto dot starts the drift again.
(function () {
  var root = document.documentElement;
  var HOLD = 8000;   // how long each palette stays (ms)
  var FADE = 3500;   // how long the slow change takes (ms)
  var ORDER = ['blush', 'lavender', 'sage', 'sand'];

  var LIGHT = {
    blush:    { bg: '#faf6f2', surface: '#ffffff', s2: '#f5ede7', line: '#e9ddd5', ink: '#3a2a2f', muted: '#76666b', accent: '#a3455c', accentInk: '#ffffff', accentSoft: '#f7e6e8', band: '#5b1f35', p1: '#e0607e', p2: '#f29d6b', p3: '#f4c95d' },
    lavender: { bg: '#f6f3fa', surface: '#ffffff', s2: '#ece6f4', line: '#e1d9ec', ink: '#2f2a3d', muted: '#6c6580', accent: '#7a5aa6', accentInk: '#ffffff', accentSoft: '#eae1f5', band: '#382660', p1: '#9b7bd1', p2: '#e58fb5', p3: '#f4c95d' },
    sage:     { bg: '#f3f6f1', surface: '#ffffff', s2: '#e8efe5', line: '#dbe4d6', ink: '#26332b', muted: '#637367', accent: '#4f7a5c', accentInk: '#ffffff', accentSoft: '#e1eedf', band: '#1f4030', p1: '#4fae7c', p2: '#a8d08d', p3: '#f2c94c' },
    sand:     { bg: '#f7f1e8', surface: '#ffffff', s2: '#efe5d6', line: '#e5d8c6', ink: '#3b2f22', muted: '#75685a', accent: '#9a6a3a', accentInk: '#ffffff', accentSoft: '#f3e5d2', band: '#4b3320', p1: '#c98a4b', p2: '#e6b17e', p3: '#d9a441' }
  };
  var DARK = {
    blush:    { bg: '#1d1618', surface: '#281e21', s2: '#33262a', line: '#433238', ink: '#f4eae6', muted: '#b3a2a6', accent: '#e8a0b3', accentInk: '#2b1118', accentSoft: '#3f252c', band: '#2b1822', p1: '#e8a0b3', p2: '#f6b46a', p3: '#f1d472' },
    lavender: { bg: '#17141f', surface: '#211c2e', s2: '#2b2540', line: '#3a3256', ink: '#efeaf8', muted: '#a9a1c2', accent: '#b79af0', accentInk: '#1a1030', accentSoft: '#33294f', band: '#261c45', p1: '#b79af0', p2: '#f0a1c8', p3: '#f1d472' },
    sage:     { bg: '#121a16', surface: '#1a251f', s2: '#223229', line: '#2f4538', ink: '#e9f1eb', muted: '#9db3a5', accent: '#7fd0a0', accentInk: '#0d2417', accentSoft: '#1f3a2b', band: '#163024', p1: '#7fd0a0', p2: '#c3e6a6', p3: '#f1d472' },
    sand:     { bg: '#1b1610', surface: '#261f17', s2: '#31281d', line: '#46392a', ink: '#f5ede1', muted: '#b8a994', accent: '#e0a867', accentInk: '#2a1a08', accentSoft: '#3d2e1b', band: '#3a2a14', p1: '#e0a867', p2: '#f0c79a', p3: '#e9c25a' }
  };
  var VARS = { bg: '--bg', surface: '--surface', s2: '--surface-2', line: '--line', ink: '--ink', muted: '--muted',
               accent: '--accent', accentInk: '--accent-ink', accentSoft: '--accent-soft', band: '--band',
               p1: '--pop-1', p2: '--pop-2', p3: '--pop-3' };

  function hex(h) { h = h.replace('#', ''); return [parseInt(h.substr(0, 2), 16), parseInt(h.substr(2, 2), 16), parseInt(h.substr(4, 2), 16)]; }
  function toRgb(set) {
    var out = {};
    Object.keys(set).forEach(function (n) {
      out[n] = {};
      Object.keys(VARS).forEach(function (k) { out[n][k] = hex(set[n][k]); });
    });
    return out;
  }
  var RGB = { light: toRgb(LIGHT), dark: toRgb(DARK) };

  function blend(from, to, t) {
    var set = root.dataset.theme === 'dark' ? RGB.dark : RGB.light;
    Object.keys(VARS).forEach(function (k) {
      var a = set[from][k], b = set[to][k];
      root.style.setProperty(VARS[k], 'rgb(' +
        Math.round(a[0] + (b[0] - a[0]) * t) + ',' +
        Math.round(a[1] + (b[1] - a[1]) * t) + ',' +
        Math.round(a[2] + (b[2] - a[2]) * t) + ')');
    });
  }
  function clearInline() { Object.keys(VARS).forEach(function (k) { root.style.removeProperty(VARS[k]); }); }
  function ease(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }

  var theme = null, mode = null;
  try { theme = localStorage.getItem('theme'); mode = localStorage.getItem('palette'); } catch (e) {}
  root.dataset.theme = theme === 'dark' ? 'dark' : 'light';
  if (mode !== 'auto' && ORDER.indexOf(mode) < 0) mode = 'auto';

  var raf = null, t0 = 0, lastKey = '', baseIdx = 0, curIdx = 0;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function stop() { if (raf) cancelAnimationFrame(raf); raf = null; t0 = 0; lastKey = ''; baseIdx = curIdx; }

  function loop(now) {
    if (!t0) t0 = now;
    var el = now - t0, cycle = HOLD + FADE, pos = el % cycle, n = Math.floor(el / cycle);
    curIdx = (baseIdx + n) % ORDER.length;
    var from = ORDER[curIdx], to = ORDER[(curIdx + 1) % ORDER.length];
    var t = pos < HOLD ? 0 : ease((pos - HOLD) / FADE);
    var key = from + to + t.toFixed(3) + root.dataset.theme;
    if (key !== lastKey) { blend(from, to, t); lastKey = key; }
    raf = requestAnimationFrame(loop);
  }

  function apply() {
    stop();
    root.dataset.palette = mode;
    if (mode === 'auto') {
      if (reduce) { clearInline(); root.dataset.palette = 'blush'; return; }
      raf = requestAnimationFrame(loop);
    } else {
      clearInline();     // the CSS rules for this palette (light or dark) take over
    }
  }
  apply();

  document.addEventListener('DOMContentLoaded', function () {
    var btn = document.getElementById('themeBtn');
    if (btn) {
      var label = function () { btn.textContent = root.dataset.theme === 'dark' ? 'Light mode' : 'Dark mode'; };
      label();
      btn.addEventListener('click', function () {
        root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
        try { localStorage.setItem('theme', root.dataset.theme); } catch (e) {}
        label();
        apply();
      });
    }

    var swatches = document.querySelectorAll('.swatch');
    function mark() {
      swatches.forEach(function (s) {
        s.setAttribute('aria-pressed', s.dataset.palette === mode ? 'true' : 'false');
      });
    }
    swatches.forEach(function (s) {
      s.addEventListener('click', function () {
        mode = s.dataset.palette;
        try { localStorage.setItem('palette', mode); } catch (e) {}
        apply();
        mark();
      });
    });
    mark();
  });
})();
