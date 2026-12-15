/* REVOS-NATALE \u2014 addobbi natalizi del sito. Si vede solo dal 1 dicembre al 7 gennaio (ogni anno).
   Per toglierlo: sed -i '/REVOS-NATALE/d' sulle pagine e cancellare questo file. */
(function () {
  try {
    var d = new Date(), m = d.getMonth() + 1, g = d.getDate();
    var q = /[?&]natale=(1|0)/.exec(location.search);
    var attivo = m === 12 || (m === 1 && g <= 7);
    if (q) attivo = q[1] === '1';
    if (!attivo || window.__rvNatale) return;
    window.__rvNatale = 1;

    var T = {
      it: 'Buon Natale e buone feste da REVOS', en: 'Merry Christmas and happy holidays from REVOS',
      es: 'Feliz Navidad y felices fiestas de REVOS', fr: 'Joyeux No\u00ebl et bonnes f\u00eates de la part de REVOS',
      de: 'Frohe Weihnachten und sch\u00f6ne Feiertage von REVOS', pt: 'Feliz Natal e boas festas da REVOS',
      hr: 'Sretan Bo\u017ei\u0107 i sretni blagdani od REVOS-a', pl: 'Weso\u0142ych \u015awi\u0105t od REVOS'
    };
    var l = (document.documentElement.lang || 'en').slice(0, 2).toLowerCase();
    var testo = T[l] || T.en;

    var css = document.createElement('style');
    css.textContent =
      '#rvNatBar{position:relative;z-index:50;display:flex;align-items:center;justify-content:center;gap:10px;padding:9px 44px 15px 16px;' +
      'background:linear-gradient(90deg,#7a1010,#b91c1c 50%,#7a1010);color:#fff;font:600 14px/1.3 Barlow,system-ui,sans-serif;text-align:center;letter-spacing:.2px}' +
      '#rvNatBar:after{content:"";position:absolute;left:0;right:0;bottom:0;height:6px;pointer-events:none;' +
      'background:radial-gradient(circle at 10px 0,#ffd23f 0 3px,transparent 3.5px) 0 0/40px 6px,radial-gradient(circle at 30px 0,#8bfc03 0 3px,transparent 3.5px) 0 0/40px 6px}' +
      '#rvNatBar button{position:absolute;right:10px;top:50%;transform:translateY(-50%);background:none;border:0;color:#fff;font-size:20px;line-height:1;cursor:pointer;opacity:.8;padding:4px 8px}' +
      '#rvNatBar button:hover{opacity:1}' +
      '.dl{--lime:#12843b;--lime-d:#0a6330;--on-lime:#fff;--muted:#ffe3e3;--line:rgba(255,255,255,.3);--cy:#7df0a5;border:1px solid rgba(255,210,63,.6) !important;background:radial-gradient(ellipse 700px 320px at 85% 0%,rgba(255,210,63,.2),transparent 70%),linear-gradient(135deg,#8f1218,#c41e24 55%,#8f1218) !important;box-shadow:0 0 44px rgba(212,36,38,.4)}' +
      '.dl .price .amt b{color:#12843b !important;-webkit-text-stroke:3px #fff;paint-order:stroke fill;text-shadow:none}' +
      '.dl .price .amt b small{-webkit-text-stroke:0 !important;color:#ffe3e3 !important}' +
      '.dl .incl li::before{color:#a8f0bf !important}' +
      '.dl .btn-lime{border:1px solid #ffd23f !important;box-shadow:0 0 22px rgba(18,132,59,.6) !important}' +
      '#rvNatRegalo{display:inline-block;margin:0 0 20px;padding:8px 18px;border-radius:999px;background:#12843b;color:#fff;border:1px solid #ffd23f;font:800 18px/1.3 "Barlow Condensed",Barlow,system-ui,sans-serif;letter-spacing:.05em;text-transform:uppercase}' +
      '#rvNatSnow{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:9999}';
    document.head.appendChild(css);

    var R = {
      it: 'Regala REVOS o fatti il tuo regalo di Natale!',
      en: 'Give REVOS, or make it your own Christmas gift!',
      es: '\u00a1Regala REVOS o hazte tu propio regalo de Navidad!',
      fr: 'Offrez REVOS ou faites-vous votre propre cadeau de No\u00ebl\u00a0!',
      de: 'Verschenke REVOS oder g\u00f6nn es dir selbst zu Weihnachten!',
      pt: 'Ofere\u00e7a REVOS ou fa\u00e7a o seu pr\u00f3prio presente de Natal!',
      hr: 'Pokloni REVOS ili budi svoj vlastiti bo\u017ei\u0107ni dar!',
      pl: 'Podaruj REVOS lub zr\u00f3b sobie prezent na \u015awi\u0119ta!'
    };
    var dl = document.getElementById('download');
    if (dl && !document.getElementById('rvNatRegalo')) {
      var rg = document.createElement('div'); rg.id = 'rvNatRegalo';
      rg.textContent = '\ud83c\udf81 ' + (R[l] || R.en);
      dl.insertBefore(rg, dl.firstChild);
    }
    var bar = document.createElement('div');
    bar.id = 'rvNatBar'; bar.setAttribute('role', 'note');
    var sp = document.createElement('span'); sp.textContent = '\ud83c\udf84 ' + testo + ' \ud83c\udf81';
    var b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', 'Close'); b.textContent = '\u00d7';
    b.onclick = function () { bar.remove(); };
    bar.appendChild(sp); bar.appendChild(b);
    document.body.insertBefore(bar, document.body.firstChild);

    var fermo = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
    var c = document.createElement('canvas'); c.id = 'rvNatSnow'; c.setAttribute('aria-hidden', 'true');
    document.body.appendChild(c);
    var x = c.getContext('2d'), W, H, dpr = Math.min(window.devicePixelRatio || 1, 2), F = [], N = innerWidth < 700 ? 35 : 70, run = true;
    function size() { W = innerWidth; H = innerHeight; c.width = W * dpr; c.height = H * dpr; x.setTransform(dpr, 0, 0, dpr, 0, 0); }
    size(); addEventListener('resize', function () { size(); if (fermo) tick(); });
    for (var i = 0; i < N; i++) F.push({ x: Math.random() * W, y: Math.random() * H, r: 1 + Math.random() * 2.6, v: .4 + Math.random() * .9, s: Math.random() * 6.28, a: .35 + Math.random() * .5 });
    function tick() {
      if (!run) return;
      if (fermo) { x.clearRect(0, 0, W, H); for (var j = 0; j < F.length; j++) { x.globalAlpha = F[j].a; x.fillStyle = '#fff'; x.beginPath(); x.arc(F[j].x, F[j].y, F[j].r, 0, 6.283); x.fill(); } return; }
      x.clearRect(0, 0, W, H);
      for (var i = 0; i < F.length; i++) {
        var f = F[i]; f.y += f.v; f.s += .012; f.x += Math.sin(f.s) * .4;
        if (f.y > H + 5) { f.y = -5; f.x = Math.random() * W; }
        x.globalAlpha = f.a; x.fillStyle = '#fff'; x.beginPath(); x.arc(f.x, f.y, f.r, 0, 6.283); x.fill();
      }
      requestAnimationFrame(tick);
    }
    document.addEventListener('visibilitychange', function () { run = !document.hidden; if (run) tick(); });
    tick();
  } catch (e) {}
})();
