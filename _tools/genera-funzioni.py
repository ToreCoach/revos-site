#!/usr/bin/env python3
# REVOS-FUNZIONI (multilingua): genera menu "Funzioni", griglia in home e pagine per funzione in 8 lingue.
# Si rilancia quando vuoi: parte sempre dalle home originali salvate in _tools/bak/<lingua>.html. Testi in funzioni_testi.py
import os, re, shutil, base64, json, datetime, sys, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from funzioni_testi import T, ORDER, KEYS, GROUP, HASH, LANGS, LOCALE, DIR

ROOT = os.path.join(os.environ['HOME'], 'mnt', 'revos-site')
SITE = 'https://revosanalyst.com'
BAKD = os.path.join(ROOT, '_tools', 'bak')
os.makedirs(BAKD, exist_ok=True)
OGI = SITE + '/img/revos-hero-handball.jpg'
OGI = SITE + '/img/revos-home-hero-handball.jpg'

def home_file(l): return os.path.join(ROOT, 'index.html') if l == 'en' else os.path.join(ROOT, l, 'index.html')
def home_url(l): return '/' if l == 'en' else '/%s/' % l
def fn_dir(l): return os.path.join(ROOT, DIR[l]) if l == 'en' else os.path.join(ROOT, l, DIR[l])
def fn_base(l): return ('/' if l == 'en' else '/%s/' % l) + DIR[l] + '/'

# slug per lingua e chiave
SLUG = {l: {k: T[l]['f'][k][0] for k in ORDER} for l in LANGS}
def fn_url(l, k): return fn_base(l) + SLUG[l][k] + '/'

# backup delle home originali
old_it = os.path.join(ROOT, 'it', 'index.html.bak-funzioni')
for l in LANGS:
    b = os.path.join(BAKD, l + '.html')
    if os.path.exists(b): continue
    if l == 'it' and os.path.exists(old_it):
        shutil.move(old_it, b); continue
    src = open(home_file(l), encoding='utf-8').read()
    assert 'REVOS-FUNZIONI' not in src, 'home %s gia modificata e senza backup' % l
    shutil.copy(home_file(l), b)

# materiale comune (identico in tutte le lingue): stili, logo
s_it = open(os.path.join(BAKD, 'it.html'), encoding='utf-8').read()
css_base = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', s_it, re.S))
m = re.search(r'<nav>.*?<img src="(data:image/png;base64,([^"]+))"', s_it, re.S)
LOGO_URI, LOGO_B64 = m.group(1), m.group(2)
os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
lp = os.path.join(ROOT, 'img', 'revos-logo.png')
if not os.path.exists(lp): open(lp, 'wb').write(base64.b64decode(LOGO_B64))
LOGO = '/img/revos-logo.png'

CHEV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'

def testo(frag):
    return H.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', frag))).strip()

def rit_section(l):
    r = T[l]['rit']
    lis = '\n'.join('      <li>%s</li>' % H.escape(x, quote=False) for x in r['li'])
    b = r['btn']
    return '''<section class="feat">
  <div class="txt">
    <span class="tag">%s</span>
    <h2>%s</h2>
    <p>%s</p>
    <ul>
%s
    </ul>
  </div>
  <div class="shot ritmock" aria-hidden="true">
    <div class="rt-screen"><span class="rt-live">● LIVE</span><span class="rt-badge">%s</span>
      <div class="rt-court"><i class="p1"></i><i class="p2"></i><i class="p3"></i><i class="ball"></i></div>
    </div>
    <div class="rt-scrub"><i></i><b></b></div>
    <div class="rt-ctrl"><span>5 s</span><span class="on">10 s</span><span>15 s</span><span>30 s</span><span>60 s</span><em>%s</em><em>%s</em><em>%s</em><em>%s</em><em>%s</em></div>
  </div>
</section>''' % (H.escape(r['tag']), H.escape(r['h2'], quote=False), H.escape(r['p'], quote=False), lis, H.escape(r['badge']), *[H.escape(x) for x in b])

# ---------- CSS e JS condivisi ----------
CSS = open(os.path.join(ROOT, '_tools', 'funzioni.css'), encoding='utf-8').read()
open(os.path.join(ROOT, 'revos-funzioni.css'), 'w', encoding='utf-8').write(CSS)
open(os.path.join(ROOT, 'revos-pagina.css'), 'w', encoding='utf-8').write(css_base)

HOMEMAP = {home_url(l): {h: fn_url(l, k) for k, h in HASH.items()} for l in LANGS}
JS = '''/* REVOS-FUNZIONI: menu a tendina "Funzioni" + vecchie ancore della home che ora sono pagine */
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
  var MAPS = %s;
  var p = location.pathname.replace(/index\\.html$/, ''); if (p.slice(-1) !== '/') p += '/';
  var M = MAPS[p];
  if (M && M[location.hash]) location.replace(M[location.hash]);
})();
''' % json.dumps(HOMEMAP, ensure_ascii=False)
open(os.path.join(ROOT, 'revos-menu.js'), 'w', encoding='utf-8').write(JS)

summary = []
sitemap_entries = []

def build_lang(l):
    t = T[l]; ui = t['ui']
    s = open(os.path.join(BAKD, l + '.html'), encoding='utf-8').read()
    HP = home_url(l)
    # funzioni
    F = []
    for k in ORDER:
        slug, label, sub, desc = t['f'][k]
        F.append(dict(k=k, key=KEYS[k], g=GROUP[k], slug=slug, label=label, sub=sub, desc=desc, url=fn_url(l, k),
                      beta=(k == 'live'), nuovo=(k == 'delay')))
    # materiale della home
    head_scripts = s[:s.index('<title>')]
    assert 'canonical' not in head_scripts and 'hreflang' not in head_scripts
    head_scripts = re.sub(r'^(\s*)<html lang="([^"]+)">', r'<!doctype html>\n<html lang="\2">', head_scripts, count=1)
    assert head_scripts.startswith('<!doctype html>'), l
    icons = '\n'.join(re.findall(r'<link rel="(?:icon|apple-touch-icon)[^>]*>', s))
    fonts = '\n'.join(re.findall(r'<link rel="(?:preconnect|stylesheet)" href="https://fonts[^>]*>', s))
    navscript = re.search(r'<script>/\*REVOS-NAVDESIGN\*/.*?</script>', s, re.S).group(0)
    fsscript = re.search(r'<script>\s*/\* schermo intero.*?</script>', s, re.S).group(0)
    nav_home_old = s[s.index('<nav>'):s.index('</nav>') + 6]
    nav0 = nav_home_old.replace(LOGO_URI, LOGO)
    foot0 = s[s.index('<footer>'):s.index('</footer>') + 9].replace(LOGO_URI, LOGO)
    secs = {}
    for mm in re.finditer(r'<section\b([^>]*)>(.*?)</section>', s, re.S):
        idm = re.search(r'id="([^"]+)"', mm.group(1))
        key = idm.group(1) if idm else ('tagging' if 'class="feat"' in mm.group(1) else None)
        if key and key not in secs: secs[key] = mm.group(0)
    hmap = HOMEMAP[HP]

    def anchors(frag, pagina):
        def r(mo):
            h = mo.group(1)
            if h in hmap: return 'href="%s"' % hmap[h]
            return 'href="%s%s"' % (HP, h) if pagina else mo.group(0)
        return re.sub(r'href="(#[\w-]+)"', r, frag)

    # menu
    def menu_html(label):
        cols = []
        for gi, gname in enumerate(t['gruppi']):
            voci = ''
            for f in F:
                if f['g'] != gi: continue
                new = ' class="nuovo"' if f['nuovo'] else ''
                bnew = ' data-new="%s"' % H.escape(ui['new']) if f['nuovo'] else ''
                voci += '<a%s href="%s"><b%s>%s</b><span>%s</span></a>' % (new, f['url'], bnew, H.escape(f['label']), H.escape(f['sub']))
            cols.append('<div class="nav-dd-g"><h4>%s</h4>%s</div>' % (H.escape(gname), voci))
        return ('<div class="nav-dd" id="funzDd"><button type="button" class="nav-dd-b" aria-haspopup="true" aria-expanded="false">%s%s</button>'
                '<div class="nav-dd-p"><div class="nav-dd-in">%s<a class="nav-dd-all" href="%s#funzioni">%s</a></div></div></div>') % (
                    H.escape(label), CHEV, ''.join(cols), HP, H.escape(ui['menu_all']))

    def fix_nav(nav, pagina):
        n = nav
        mf = re.search(r'<a href="%s#funzioni">([^<]*)</a>' % re.escape(HP), n); assert mf, (l, 'nav funzioni')
        n = n.replace(mf.group(0), menu_html(mf.group(1)))
        ml = re.search(r'<a href="%s#live">([^<]*)</a>' % re.escape(HP), n); assert ml, (l, 'nav live')
        n = n.replace(ml.group(0), '<a href="%s">%s</a>' % (fn_url(l, 'live'), ml.group(1)))
        me = re.search(r'<a href="%s#esercizi">([^<]*)</a>' % re.escape(HP), n); assert me, (l, 'nav esercizi')
        n = n.replace(me.group(0), '<a href="%s">%s</a>' % (fn_url(l, 'drills'), me.group(1)))
        return anchors(n, pagina)

    def fix_footer(f, pagina):
        return anchors(f, pagina)

    def sezione_pagina(f):
        sec = rit_section(l) if f['key'] is None else secs[f['key']]
        if f['key'] is not None:  # toglie l'id dal tag di apertura della sezione
            mo = re.match(r'<section\b[^>]*>', sec)
            sec = re.sub(r'\s+id="[^"]+"', '', mo.group(0), count=1) + sec[mo.end():]
        sec = anchors(sec, True)
        sec = sec.replace('<h2>', '<h1>', 1).replace('</h2>', '</h1>', 1)
        cta = ('<div class="cta"><a class="btn btn-lime" href="%s#download"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m0 0l-4-4m4 4l4-4M5 21h14"/></svg>%s</a>'
               '<a class="btn" href="%s#funzioni">%s</a></div>') % (HP, H.escape(ui['trial']), HP, H.escape(ui['all']))
        if '</ul>' in sec:
            i = sec.index('</ul>') + 5
            sec = sec[:i] + '\n    ' + cta + sec[i:]
        else:
            i = sec.index('<div class="pipe">')
            sec = sec[:i] + cta + '\n  ' + sec[i:]
        return sec

    def card(f):
        bd = ''
        if f['nuovo']: bd = '<span class="bd">%s</span>' % H.escape(ui['new'])
        elif f['beta']: bd = '<span class="bd beta">Beta</span>'
        return '<a class="fcard" href="%s"><span class="ct"><span class="cg">%s</span>%s</span><h3>%s</h3><p>%s</p><span class="go">%s</span></a>' % (
            f['url'], H.escape(t['gruppi'][f['g']]), bd, H.escape(f['label']), H.escape(f['sub']), H.escape(ui['go']))

    def pagina(f):
        url = SITE + f['url']
        src = rit_section(l) if f['key'] is None else secs[f['key']]
        h1 = testo(re.search(r'<h2>(.*?)</h2>', src, re.S).group(1))
        title = '%s | REVOS' % h1
        if len(title) > 66: title = '%s | REVOS' % f['label']
        desc = f['desc']
        img = OGI
        if f['key']:
            mi = re.search(r'<img src="(/img/[^"]+)"', secs[f['key']])
            if mi: img = SITE + mi.group(1)
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "REVOS", "item": SITE + HP},
                {"@type": "ListItem", "position": 2, "name": ui['crumb'], "item": SITE + HP + '#funzioni'},
                {"@type": "ListItem", "position": 3, "name": f['label'], "item": url}]},
            {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": l,
             "isPartOf": {"@id": SITE + "/#website"},
             "about": {"@type": "SoftwareApplication", "name": "REVOS", "applicationCategory": "SportsApplication", "operatingSystem": "macOS, Windows, Linux"}}]}
        altre = [x for x in F if x is not f and x['g'] == f['g']] + [x for x in F if x is not f and x['g'] != f['g']]
        altre = altre[:6]
        alt = ''.join('<link rel="alternate" hreflang="%s" href="%s">\n' % (l2, SITE + fn_url(l2, f['k'])) for l2 in LANGS)
        alt += '<link rel="alternate" hreflang="x-default" href="%s">' % (SITE + fn_url('en', f['k']))
        fnmap = {l2: fn_url(l2, f['k']) for l2 in LANGS}
        body = '''<div class="wrap fpage">
%s
<div class="crumb"><a href="%s">REVOS</a><span>›</span><a href="%s#funzioni">%s</a><span>›</span>%s</div>
<main>
%s

<section class="fcta">
  <h2>%s</h2>
  <p>%s</p>
  <div class="cta"><a class="btn btn-lime" href="%s#download">%s</a><a class="btn" href="%s#funzioni">%s</a></div>
</section>

<section class="altre">
  <h2>%s</h2>
  <div class="fgrid">%s</div>
</section>
</main>
%s
</div>''' % (fix_nav(nav0, True), HP, HP, H.escape(ui['crumb']), H.escape(f['label']), sezione_pagina(f),
             H.escape(ui['fcta_h']), H.escape(ui['fcta_p']), HP, H.escape(ui['dl']), HP, H.escape(ui['all']),
             H.escape(ui['others']), ''.join(card(x) for x in altre), fix_footer(foot0, True))
        return '''%s<title>%s</title>
<meta name="description" content="%s">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="%s">
%s
%s
<meta property="og:type" content="website"><meta property="og:site_name" content="REVOS">
<meta property="og:title" content="%s"><meta property="og:description" content="%s">
<meta property="og:url" content="%s"><meta property="og:locale" content="%s">
<meta property="og:image" content="%s">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s">
<meta name="twitter:image" content="%s">
<script type="application/ld+json">%s</script>
%s
<link rel="stylesheet" href="/revos-pagina.css">
<link rel="stylesheet" href="/revos-funzioni.css">
%s
<script src="/revos-menu.js" defer></script>
%s
<script>
(function () {
  var CUR = '%s', FN = %s;
  [].forEach.call(document.querySelectorAll('.lang button'), function (b) {
    b.setAttribute('aria-pressed', b.dataset.l === CUR ? 'true' : 'false');
    b.addEventListener('click', function () {
      try { localStorage.setItem('revos-lang', b.dataset.l); } catch (e) {}
      if (b.dataset.l !== CUR && FN[b.dataset.l]) location.href = FN[b.dataset.l];
    });
  });
})();
</script>
%s
''' % (head_scripts, H.escape(title), H.escape(desc, quote=True), url, icons, alt, H.escape(title, quote=True), H.escape(desc, quote=True), url, LOCALE[l], img,
           H.escape(title, quote=True), H.escape(desc, quote=True), img, json.dumps(ld, ensure_ascii=False), fonts, body, navscript, l,
           json.dumps(fnmap), fsscript)

    # scrive le pagine
    for f in F:
        d = os.path.join(fn_dir(l), f['slug'])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(pagina(f))
    # indice /<dir>/ -> griglia nella home
    open(os.path.join(fn_dir(l), 'index.html'), 'w', encoding='utf-8').write(
        '<!doctype html><html lang="%s"><meta charset="utf-8"><title>%s | REVOS</title><meta name="robots" content="noindex"><link rel="canonical" href="%s%s#funzioni"><meta http-equiv="refresh" content="0; url=%s#funzioni"><a href="%s#funzioni">%s</a>' % (
            l, H.escape(ui['crumb']), SITE, HP, HP, HP, H.escape(ui['crumb'])))

    # home
    h = s.replace('<div id="funzioni"></div>', '@@FUNZ@@', 1)
    a = h.index('@@FUNZ@@')
    live_start = h.index('<section class="feat" id="live">')
    live_end = h.index('</section>', live_start) + len('</section>')
    grid = '''<section class="funz" id="funzioni">
  <div class="head">
    <span class="tag">%s</span>
    <h2>%s</h2>
    <p class="sub">%s</p>
  </div>
  <div class="fgrid">%s</div>
</section>''' % (H.escape(ui['crumb']), H.escape(ui['grid_h']), H.escape(ui['grid_sub']), ''.join(card(f) for f in F))
    h = h[:a] + grid + h[live_end:]
    nav_home_new = fix_nav(nav0, False).replace(LOGO, LOGO_URI)
    assert nav_home_old in h
    h = h.replace(nav_home_old, nav_home_new, 1)
    last = h.rindex('</style>') + len('</style>')
    h = h[:last] + '\n<link rel="stylesheet" href="/revos-funzioni.css"> <!--REVOS-FUNZIONI-->\n<script src="/revos-menu.js" defer></script> <!--REVOS-FUNZIONI-->' + h[last:]
    open(home_file(l), 'w', encoding='utf-8').write(h)
    summary.append((l, len(F), len(h)))

for l in LANGS: build_lang(l)

# ---------- sitemap con alternate per ogni lingua ----------
sm = os.path.join(ROOT, 'sitemap.xml')
x = open(sm, encoding='utf-8').read()
x = re.sub(r'\s*<!--FUNZ-->.*?<!--/FUNZ-->', '', x, flags=re.S)
oggi = datetime.date.today().isoformat()
blk = '\n  <!--FUNZ-->'
for k in ORDER:
    for l in LANGS:
        blk += '\n  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n' % (SITE, fn_url(l, k), oggi)
        blk += '    <xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>\n' % (SITE, fn_url('en', k))
        for l2 in LANGS:
            blk += '    <xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>\n' % (l2, SITE, fn_url(l2, k))
        blk += '  </url>'
blk += '\n  <!--/FUNZ-->'
x = x.replace('</urlset>', blk + '\n</urlset>')
open(sm, 'w', encoding='utf-8').write(x)
print('OK', summary)
