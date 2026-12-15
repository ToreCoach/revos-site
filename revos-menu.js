/* REVOS-FUNZIONI: menu a tendina "Funzioni" + vecchie ancore della home che ora sono pagine */
(function () {
  function init() {
    var dd = document.getElementById('funzDd'); if (!dd) return;
    var b = dd.querySelector('.nav-dd-b');
    function set(o) { dd.classList.toggle('open', o); b.setAttribute('aria-expanded', o ? 'true' : 'false'); }
    var hov = function () { return window.matchMedia && matchMedia('(hover: hover)').matches; };
    b.addEventListener('click', function (e) { e.stopPropagation(); set(!dd.classList.contains('open')); });
    dd.addEventListener('mouseenter', function () { if (hov()) set(true); });
    dd.addEventListener('mouseleave', function () { if (hov()) set(false); });
    document.addEventListener('click', function (e) { if (!dd.contains(e.target)) set(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
  var MAP = {"#clip": "clip-playlist", "#shot-scout": "scout-tiri", "#report": "report-scouting", "#condividi": "presentazioni-condivisione", "#programmazione": "programmazione-allenamenti", "#esercizi": "esercizi", "#esercizi-animati": "esercizi-animati", "#analisi-video": "analisi-partite", "#live": "revos-live"};
  if (/^\/it\/?(index\.html)?$/.test(location.pathname) && MAP[location.hash]) location.replace('/it/funzioni/' + MAP[location.hash] + '/');
})();
