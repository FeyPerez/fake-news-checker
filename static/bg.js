// Animated background: slow rows of drifting words, like a text stream being mined.
// It speeds up while the checker is working and tints toward the verdict color afterward.
(function () {
  var WORDS = ['said', 'balita', 'report', 'source', 'ayon', 'claim', 'headline', 'sinabi', 'news', 'fact',
               'datos', 'article', 'verify', 'pahayag', 'story', 'truth', 'opinion', 'isyu', 'quote', 'editor',
               'ulat', 'witness', 'sabi', 'update', 'analysis', 'mamamayan', 'press', 'evidence', 'tanong', 'record'];
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var canvas, ctx, w, h, dpr, rows = [], colors = {};
  var speedMul = 1, targetMul = 1, tint = 0, tintColor = 'fake', last = 0;
  var FONT = 'italic 600 26px "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif';
  var ROW_H = 74;

  function readColors() {
    var cs = getComputedStyle(root);
    colors.ink = cs.getPropertyValue('--ink').trim() || '#3a2a2f';
    colors.fake = cs.getPropertyValue('--fake').trim() || '#a8480a';
    colors.real = cs.getPropertyValue('--real').trim() || '#2b5b8c';
    colors.base = root.dataset.theme === 'dark' ? 0.075 : 0.042;
  }

  function pick() { return WORDS[Math.floor(Math.random() * WORDS.length)]; }

  function build() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = window.innerWidth; h = window.innerHeight;
    canvas.width = w * dpr; canvas.height = h * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.font = FONT; ctx.textBaseline = 'middle';
    rows = [];
    var n = Math.ceil(h / ROW_H) + 1;
    for (var i = 0; i < n; i++) {
      var text = '';
      do { text += pick() + '          '; } while (ctx.measureText(text).width < w * 1.3);
      rows.push({
        text: text, width: ctx.measureText(text).width, y: i * ROW_H + ROW_H / 2,
        speed: 9 + Math.random() * 16, dir: i % 2 ? -1 : 1,
        offset: Math.random() * 2000, a: 0.55 + Math.random() * 0.45
      });
    }
    draw();
  }

  function draw() {
    ctx.clearRect(0, 0, w, h);
    ctx.font = FONT; ctx.textBaseline = 'middle';
    rows.forEach(function (r) {
      var o = ((r.offset % r.width) + r.width) % r.width;
      for (var x = -o; x < w; x += r.width) {
        ctx.globalAlpha = colors.base * r.a * (1 - tint);
        ctx.fillStyle = colors.ink;
        ctx.fillText(r.text, x, r.y);
        if (tint > 0.01) {
          ctx.globalAlpha = (colors.base + 0.035) * r.a * tint;
          ctx.fillStyle = colors[tintColor];
          ctx.fillText(r.text, x, r.y);
        }
      }
    });
    ctx.globalAlpha = 1;
  }

  function frame(now) {
    var dt = Math.min(0.05, (now - last) / 1000 || 0);
    last = now;
    speedMul += (targetMul - speedMul) * Math.min(1, dt * 3);
    tint = Math.max(0, tint - dt * 0.12);
    rows.forEach(function (r) { r.offset += r.dir * r.speed * speedMul * dt; });
    draw();
    requestAnimationFrame(frame);
  }

  function start() {
    canvas = document.createElement('canvas');
    canvas.setAttribute('aria-hidden', 'true');
    canvas.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;z-index:0;pointer-events:none';
    document.body.insertBefore(canvas, document.body.firstChild);
    ctx = canvas.getContext('2d');
    readColors();
    build();

    var timer;
    window.addEventListener('resize', function () { clearTimeout(timer); timer = setTimeout(build, 150); });
    new MutationObserver(function () { readColors(); draw(); })
      .observe(root, { attributes: true, attributeFilter: ['data-theme', 'data-palette', 'style'] });

    document.addEventListener('checker:start', function () { targetMul = 6; });
    document.addEventListener('checker:stop', function () { targetMul = 1; });
    document.addEventListener('checker:reset', function () { targetMul = 1; tint = 0; draw(); });
    document.addEventListener('checker:result', function (e) {
      targetMul = 1;
      tintColor = e.detail && e.detail.label === 'fake' ? 'fake' : 'real';
      tint = 1;
      if (reduce) draw();
    });

    if (!reduce) requestAnimationFrame(frame);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
