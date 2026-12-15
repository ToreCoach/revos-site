#!/usr/bin/env python3
# REVOS-FUNZIONI: genera le pagine /it/funzioni/<slug>/, il menu a tendina e la griglia nella home.
# Si rilancia quando vuoi: parte sempre dalla home originale salvata in it/index.html.bak-funzioni.
import os, re, shutil, base64, json, datetime, html as H
ROOT = os.path.join(os.environ['HOME'], 'mnt', 'revos-site')
IT = os.path.join(ROOT, 'it')
SITE = 'https://revosanalyst.com'
BAK = os.path.join(IT, 'index.html.bak-funzioni')
if not os.path.exists(BAK):
    shutil.copy(os.path.join(IT, 'index.html'), BAK)
s = open(BAK, encoding='utf-8').read()
OGI = SITE + '/img/revos-home-hero-handball.jpg'

# ---------- materiale preso dalla home ----------
styles = re.findall(r'<style[^>]*>(.*?)</style>', s, re.S)
css_base = '\n'.join(styles)
m = re.search(r'<nav>.*?<img src="(data:image/png;base64,([^"]+))"', s, re.S)
LOGO_URI, LOGO_B64 = m.group(1), m.group(2)
os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
lp = os.path.join(ROOT, 'img', 'revos-logo.png')
if not os.path.exists(lp):
    open(lp, 'wb').write(base64.b64decode(LOGO_B64))
LOGO = '/img/revos-logo.png'
nav0 = s[s.index('<nav>'):s.index('</nav>') + 6].replace(LOGO_URI, LOGO)
foot0 = s[s.index('<footer>'):s.index('</footer>') + 9].replace(LOGO_URI, LOGO)
head_scripts = s[:s.index('<title>')]            # html lang, meta, consenso, tracker, natale, cloudflare
head_scripts = head_scripts.replace('<html lang="it">', '<!doctype html>\n<html lang="it">', 1)
icons = '\n'.join(re.findall(r'<link rel="(?:icon|apple-touch-icon)[^>]*>', s))
fonts = '\n'.join(re.findall(r'<link rel="(?:preconnect|stylesheet)" href="https://fonts[^>]*>', s))
navscript = re.search(r'<script>/\*REVOS-NAVDESIGN\*/.*?</script>', s, re.S).group(0)
fsscript = re.search(r'<script>\s*/\* schermo intero.*?</script>', s, re.S).group(0)

secs = {}
for mm in re.finditer(r'<section\b([^>]*)>(.*?)</section>', s, re.S):
    idm = re.search(r'id="([^"]+)"', mm.group(1))
    key = idm.group(1) if idm else ('tagging' if 'class="feat"' in mm.group(1) else None)
    if key and key not in secs:
        secs[key] = mm.group(0)

# ---------- elenco funzioni ----------
GRUPPI = ['Analisi e tagging', 'Scout e report', 'Live', 'Presentazioni e condivisione', 'Allenamento']
F = [
 dict(slug='tagging-video', key='tagging', g=0, label='Tagging video veloce', sub='Pannelli tag tuoi, a colonne, per taggare mentre si gioca',
      desc='Software di tagging video per pallamano, calcio, basket e futsal: pannelli tag personalizzabili, a colonne, per taggare ogni azione senza aprire menu.'),
 dict(slug='clip-playlist', key='clip', g=0, label='Clip e playlist', sub='Ogni azione taggata diventa video da cercare',
      desc='Ogni azione taggata diventa una clip: filtra per tag, giocatore e partita e rivedi solo i secondi che contano. Poi crea la playlist per la squadra.'),
 dict(slug='analisi-partite', key='analisi-video', g=0, label='Analisi delle partite', sub='Ogni video al suo posto, per categoria',
      desc='Analisi video delle partite: la tua squadra, avversari, scouting, didattica o analisi individuale, ognuna con il suo pannello e ritrovabile per categoria.'),
 dict(slug='scout-tiri', key='shot-scout', g=1, label='Scout dei tiri', sub='Movimento, posizione e zona della porta',
      desc='Scout di ogni tiro in pallamano: dove inizia il movimento, da dove si tira e in quale zona della porta arriva il pallone, con percentuali e PDF per giocatore.'),
 dict(slug='report-scouting', key='report', g=1, label='Report di scouting', sub='Note, clip e statistiche in un PDF',
      desc='Trasforma l’analisi video in un report professionale: note tecniche, clip collegate al momento esatto del video, statistiche dai tag ed esportazione in PDF.'),
 dict(slug='revos-live', key='live', g=2, label='Revos LIVE', sub='Tagga la partita mentre si gioca', beta=True,
      desc='Collega una videocamera o una diretta internet, tagga le azioni mentre accadono e rivedile subito. A fine partita video ed eventi sono già nel tuo archivio.'),
 dict(slug='modalita-ritardo', key=None, g=2, label='Modalità Ritardo', sub='Rivedi l’azione appena giocata, durante l’allenamento', nuovo=True,
      desc='Collega il telefono o una videocamera al computer e rivedi l’esercizio con un ritardo a tua scelta, da 5 a 300 secondi: pausa, replay, rallentatore e disegni.'),
 dict(slug='presentazioni-condivisione', key='condividi', g=3, label='Presenta e condividi', sub='Presentazioni, video MP4 e invio ai giocatori',
      desc='Monta le clip in una presentazione con disegni, testi e voce fuori campo, esportala in MP4 o inviala sul telefono dei giocatori con l’app REVOS Player.'),
 dict(slug='programmazione-allenamenti', key='programmazione', g=4, label='Pianificazione allenamenti', sub='Il calendario della tua squadra',
      desc='Calendario di allenamenti, partite, riunioni e analisi video per ogni categoria, con obiettivo, carico, durata e lista di esercizi per ogni seduta.'),
 dict(slug='esercizi', key='esercizi', g=4, label='Libreria esercizi', sub='La lavagna tattica nella tua libreria',
      desc='Disegna l’esercizio su una lavagna tattica con i campi e gli attrezzi di ogni sport, salvalo in una libreria a cartelle ed esportalo in PNG o PDF.'),
 dict(slug='esercizi-animati', key='esercizi-animati', g=4, label='Esercizi animati', sub='Disegna il movimento, non solo la posizione',
      desc='Costruisci l’esercizio a fotogrammi: REVOS anima giocatori e pallone da un fotogramma al successivo. Esporta in PDF, PNG o video MP4.'),
]
for f in F:
    f['url'] = '/it/funzioni/%s/' % f['slug']
BYSLUG = {f['slug']: f for f in F}

RIT = '''<section class="feat">
  <div class="txt">
    <span class="tag">Live · Allenamento · Beta</span>
    <h2>Modalità Ritardo: rivedi subito l’azione appena giocata</h2>
    <p>In allenamento il telefono o la videocamera riprendono in tempo reale, mentre sul computer REVOS mostra la stessa ripresa con un ritardo scelto da te. Chi ha appena finito l’esercizio si rivede subito, senza fermare il lavoro.</p>
    <ul>
      <li>Ritardo a scelta: 5, 10, 15, 20, 30, 45 o 60 secondi, oppure un valore tuo fino a 5 minuti</li>
      <li>Il telefono diventa una videocamera: inquadri il codice QR e la ripresa arriva al computer, senza installare nulla</li>
      <li>Funziona anche con videocamere USB, schede di acquisizione HDMI, webcam e iPhone come webcam su Mac</li>
      <li>Pausa e ripresa, «Ripeti azione» (torna indietro di 10 secondi), rallentatore 0,5× e 0,25×, fotogramma per fotogramma</li>
      <li>Barra per scorrere all’indietro nella ripresa e tornare al ritardo con un clic</li>
      <li>Zoom e rotazione dell’immagine, schermo intero per proiettare sul grande schermo</li>
      <li>Disegni sul fermo immagine: penna, frecce, cerchi e fascio di luce</li>
      <li>Salva le ultime clip (10, 20, 30 o 60 secondi) in MP4, scatta istantanee e registra la ripresa ritardata</li>
      <li>Vista doppia: due riprese affiancate, ognuna con il suo ritardo</li>
    </ul>
  </div>
  <div class="shot ritmock" aria-hidden="true">
    <div class="rt-screen"><span class="rt-live">● LIVE</span><span class="rt-badge">RITARDO 10 s</span>
      <div class="rt-court"><i class="p1"></i><i class="p2"></i><i class="p3"></i><i class="ball"></i></div>
    </div>
    <div class="rt-scrub"><i></i><b></b></div>
    <div class="rt-ctrl"><span>5 s</span><span class="on">10 s</span><span>15 s</span><span>30 s</span><span>60 s</span><em>Pausa</em><em>0,5×</em><em>Ripeti −10 s</em><em>Disegna</em><em>Salva clip</em></div>
  </div>
</section>'''

# ---------- menu ----------
def menu_html():
    cols = []
    for gi, gname in enumerate(GRUPPI):
        voci = ''
        for f in F:
            if f['g'] != gi: continue
            cls = ' class="nuovo"' if f.get('nuovo') else ''
            voci += '<a%s href="%s"><b>%s</b><span>%s</span></a>' % (cls, f['url'], H.escape(f['label']), H.escape(f['sub']))
        cols.append('<div class="nav-dd-g"><h4>%s</h4>%s</div>' % (H.escape(gname), voci))
    chev = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
    return ('<div class="nav-dd" id="funzDd"><button type="button" class="nav-dd-b" aria-haspopup="true" aria-expanded="false">Funzioni%s</button>'
            '<div class="nav-dd-p"><div class="nav-dd-in">%s<a class="nav-dd-all" href="/it/#funzioni">Vedi tutte le funzioni →</a></div></div></div>') % (chev, ''.join(cols))
MENU = menu_html()

def fix_nav(nav, pagina):
    n = nav
    for old, new in [('<a href="/it/#funzioni">Funzioni</a>', MENU),
                     ('<a href="/it/#live">LIVE</a>', '<a href="/it/funzioni/revos-live/">LIVE</a>'),
                     ('<a href="/it/#esercizi">Esercizi</a>', '<a href="/it/funzioni/esercizi/">Esercizi</a>')]:
        assert old in n, old
        n = n.replace(old, new)
    if pagina:
        n = n.replace('href="#download"', 'href="/it/#download"')
    return n
def fix_footer(f, pagina):
    if pagina:
        f = re.sub(r'href="#(come-funziona|funzioni|download)"', r'href="/it/#\1"', f)
    return f

# ---------- CSS aggiuntivo ----------
CSS = r'''/*REVOS-FUNZIONI* menu a tendina, griglia in home, pagine funzione */
.nav-dd { position: relative; }
.nav-dd-b { font: inherit; letter-spacing: inherit; text-transform: inherit; color: #b9c6e6; background: none; border: 0; padding: 8px 12px; border-radius: 8px; cursor: pointer; display: inline-flex; align-items: center; gap: 5px; transition: color .15s, background .15s; }
.nav-dd-b:hover, .nav-dd.open .nav-dd-b { color: #fff; background: rgba(255,255,255,.04); }
.nav-dd-b svg { width: 14px; height: 14px; transition: transform .2s; }
.nav-dd.open .nav-dd-b svg { transform: rotate(180deg); }
.nav-dd-p { display: none; position: fixed; top: 46px; left: 50%; transform: translateX(-50%); width: min(820px, 94vw); padding-top: 18px; z-index: 70; text-transform: none; letter-spacing: 0; font-family: var(--f-body); }
.nav-dd.open .nav-dd-p { display: block; }
.nav-dd-in { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 20px 22px; padding: 20px; border-radius: 16px; background: #0b1d3a; border: 1px solid rgba(139,252,3,.35); box-shadow: 0 26px 70px rgba(0,0,0,.6); }
.nav-dd-g h4 { font: 700 13px var(--f-disp); letter-spacing: .16em; text-transform: uppercase; color: var(--lime); margin: 0 0 6px 10px; }
.nav-dd-p a { display: block !important; padding: 8px 10px; border-radius: 9px; text-decoration: none; color: #dfe7ff !important; position: relative; }
.nav-dd-p a::after { display: none !important; }
.nav-dd-p a:hover { background: rgba(255,255,255,.07) !important; }
.nav-dd-p a b { display: block; font: 700 15px var(--f-body); color: #fff; letter-spacing: 0; text-transform: none; }
.nav-dd-p a span { display: block; font: 400 13px/1.35 var(--f-body); color: var(--muted); letter-spacing: 0; text-transform: none; margin-top: 2px; }
.nav-dd-p a.nuovo b::after { content: 'Nuovo'; margin-left: 8px; padding: 2px 7px; border-radius: 999px; font: 700 10px var(--f-disp); letter-spacing: .1em; text-transform: uppercase; background: var(--lime); color: var(--on-lime); vertical-align: 2px; }
.nav-dd-p a.nav-dd-all { grid-column: 1 / -1; text-align: center; font: 700 14px var(--f-disp); letter-spacing: .12em; text-transform: uppercase; color: var(--lime) !important; border-top: 1px solid var(--line); border-radius: 0 0 9px 9px; margin-top: 2px; padding-top: 12px; }
@media (max-width: 860px) { .nav-dd-in { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 720px) {
  .nav-dd-p { left: 8px; right: 8px; width: auto; transform: none; top: 52px; }
  .nav-dd-in { grid-template-columns: 1fr; max-height: 78vh; overflow-y: auto; }
}

/* griglia funzioni nella home */
.funz { padding-block: 72px 24px; }
.funz .head h2 { font-size: clamp(32px, 4.4vw, 60px); font-weight: 800; margin-top: 14px; max-width: none; }
.funz .fg-t { font: 700 15px var(--f-disp); letter-spacing: .16em; text-transform: uppercase; color: var(--cy); margin: 44px 0 14px; }
.funz .fgrid { margin-top: 34px; }
.fgrid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
@media (max-width: 860px) { .fgrid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 560px) { .fgrid { grid-template-columns: 1fr; } }
.fcard { display: grid; gap: 8px; align-content: start; padding: 22px 22px 20px; border-radius: 14px; border: 1px solid var(--line); background: var(--bg2); color: var(--fg); text-decoration: none; transition: border-color .2s, transform .2s; }
.fcard:hover { border-color: var(--lime); transform: translateY(-3px); }
.fcard h3 { font-size: 26px; font-weight: 800; line-height: 1.02; }
.fcard p { color: var(--muted); font-size: 16px; margin: 0; }
.fcard .go { color: var(--lime); font: 700 14px var(--f-disp); letter-spacing: .1em; text-transform: uppercase; margin-top: 4px; }
.fcard .go::after { content: ' →'; }
.fcard .ct { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 22px; }
.fcard .cg { font: 700 12px var(--f-disp); letter-spacing: .14em; text-transform: uppercase; color: var(--cy); }
.fcard .bd { padding: 2px 9px; border-radius: 999px; font: 700 11px var(--f-disp); letter-spacing: .1em; text-transform: uppercase; background: var(--lime); color: var(--on-lime); }
.fcard .bd.beta { background: rgba(34,211,238,.16); color: var(--cy); }

/* pagina di una funzione */
.crumb { padding-block: 26px 0; font-size: 14px; color: var(--muted); }
.crumb a { color: var(--muted); text-decoration: none; }
.crumb a:hover { color: var(--fg); }
.crumb span { margin-inline: 8px; opacity: .6; }
.fpage .feat h1 { font-size: clamp(32px, 4.4vw, 52px); font-weight: 800; margin-top: 14px; }
.fpage .clipsec h1 { font-size: clamp(34px, 5vw, 58px); font-weight: 800; margin-top: 14px; max-width: 24ch; }
.fpage .feat .cta, .fpage .clipsec .cta { margin-top: 28px; }
.fpage .feat, .fpage .clipsec { padding-top: 32px; }
.fcta { margin-block: 24px 8px; padding: 44px 36px; border-radius: 18px; border: 1px solid var(--line); background: linear-gradient(160deg, var(--panel), var(--bg2)); display: grid; gap: 14px; justify-items: start; }
.fcta h2 { font-size: clamp(30px, 4vw, 46px); font-weight: 800; }
.fcta p { color: var(--muted); max-width: 56ch; }
.altre { padding-block: 48px 8px; }
.altre h2 { font-size: clamp(28px, 3.6vw, 42px); font-weight: 800; margin-bottom: 18px; }

/* finto schermo della Modalità Ritardo */
.ritmock { padding: 18px; display: grid; gap: 14px; background: linear-gradient(160deg, #0b1d3a, #07142a); }
.rt-screen { position: relative; aspect-ratio: 16 / 9; border-radius: 10px; overflow: hidden; background: linear-gradient(180deg, #14325c, #0a1f3d); border: 1px solid var(--line); }
.rt-live { position: absolute; top: 12px; left: 14px; font: 700 13px var(--f-disp); letter-spacing: .14em; color: #fff; background: rgba(0,0,0,.45); padding: 4px 10px; border-radius: 6px; }
.rt-badge { position: absolute; top: 12px; right: 14px; font: 800 15px var(--f-disp); letter-spacing: .12em; color: var(--on-lime); background: var(--lime); padding: 5px 12px; border-radius: 6px; }
.rt-court { position: absolute; inset: 18% 6% 8%; border: 2px solid rgba(255,255,255,.35); border-radius: 6px; background: linear-gradient(90deg, transparent 49.7%, rgba(255,255,255,.35) 49.7% 50.3%, transparent 50.3%); }
.rt-court i { position: absolute; width: 16px; height: 16px; border-radius: 50%; background: #ff7a45; box-shadow: 0 0 0 3px rgba(255,255,255,.4); }
.rt-court .p1 { left: 22%; top: 38%; } .rt-court .p2 { left: 34%; top: 62%; } .rt-court .p3 { left: 58%; top: 30%; background: #22d3ee; }
.rt-court .ball { left: 40%; top: 48%; width: 10px; height: 10px; background: #fff; box-shadow: none; }
.rt-scrub { position: relative; height: 8px; border-radius: 6px; background: rgba(255,255,255,.12); }
.rt-scrub i { position: absolute; inset: 0 auto 0 0; width: 72%; border-radius: 6px; background: var(--cy); }
.rt-scrub b { position: absolute; top: -5px; left: 72%; width: 4px; height: 18px; border-radius: 2px; background: #fff; }
.rt-ctrl { display: flex; flex-wrap: wrap; gap: 8px; font: 700 14px var(--f-disp); letter-spacing: .06em; }
.rt-ctrl span, .rt-ctrl em { font-style: normal; padding: 8px 14px; border-radius: 8px; border: 1px solid var(--line); background: rgba(255,255,255,.05); color: #dfe7ff; }
.rt-ctrl span.on { background: var(--lime); color: var(--on-lime); border-color: transparent; }
'''
open(os.path.join(ROOT, 'revos-funzioni.css'), 'w', encoding='utf-8').write(CSS)
open(os.path.join(ROOT, 'revos-pagina.css'), 'w', encoding='utf-8').write(css_base)

# ---------- javascript del menu ----------
MAPPA = {'#clip': 'clip-playlist', '#shot-scout': 'scout-tiri', '#report': 'report-scouting', '#condividi': 'presentazioni-condivisione',
         '#programmazione': 'programmazione-allenamenti', '#esercizi': 'esercizi', '#esercizi-animati': 'esercizi-animati',
         '#analisi-video': 'analisi-partite', '#live': 'revos-live'}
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
  var MAP = %s;
  if (/^\\/it\\/?(index\\.html)?$/.test(location.pathname) && MAP[location.hash]) location.replace('/it/funzioni/' + MAP[location.hash] + '/');
})();
''' % json.dumps(MAPPA)
open(os.path.join(ROOT, 'revos-menu.js'), 'w', encoding='utf-8').write(JS)

# ---------- pagine ----------
def testo(htmlfrag):
    return H.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', htmlfrag))).strip()

def sezione_pagina(f):
    if f['key'] is None:
        sec = RIT
    else:
        sec = secs[f['key']]
        sec = re.sub(r'\s+id="[^"]+"', '', sec, count=1)
    sec = sec.replace('<h2>', '<h1>', 1)
    sec = sec.replace('</h2>', '</h1>', 1)
    cta = ('<div class="cta"><a class="btn btn-lime" href="/it/#download"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m0 0l-4-4m4 4l4-4M5 21h14"/></svg>Prova REVOS gratis per 30 giorni</a>'
           '<a class="btn" href="/it/#funzioni">Tutte le funzioni</a></div>')
    if '</ul>' in sec:
        i = sec.index('</ul>') + 5
        sec = sec[:i] + '\n    ' + cta + sec[i:]
    else:
        i = sec.index('<div class="pipe">')
        sec = sec[:i] + cta + '\n  ' + sec[i:]
    return sec

def card(f):
    bd = ''
    if f.get('nuovo'): bd = '<span class="bd">Nuovo</span>'
    elif f.get('beta'): bd = '<span class="bd beta">Beta</span>'
    return '<a class="fcard" href="%s"><span class="ct"><span class="cg">%s</span>%s</span><h3>%s</h3><p>%s</p><span class="go">Scopri di più</span></a>' % (f['url'], H.escape(GRUPPI[f['g']]), bd, H.escape(f['label']), H.escape(f['sub']))

def pagina(f):
    url = SITE + f['url']
    h1 = testo(re.search(r'<h2>(.*?)</h2>', RIT if f['key'] is None else secs[f['key']], re.S).group(1))
    title = '%s | REVOS' % h1
    if len(title) > 66: title = '%s | REVOS' % f['label']
    desc = f['desc']
    img = OGI
    if f['key']:
        mi = re.search(r'<img src="(/img/[^"]+)"', secs[f['key']])
        if mi: img = SITE + mi.group(1)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "REVOS", "item": SITE + "/it/"},
            {"@type": "ListItem", "position": 2, "name": "Funzioni", "item": SITE + "/it/#funzioni"},
            {"@type": "ListItem", "position": 3, "name": f['label'], "item": url}]},
        {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": "it",
         "isPartOf": {"@id": SITE + "/#website"},
         "about": {"@type": "SoftwareApplication", "name": "REVOS", "applicationCategory": "SportsApplication", "operatingSystem": "macOS, Windows, Linux"}}]}
    altre = [x for x in F if x is not f and x['g'] == f['g']]
    altre += [x for x in F if x is not f and x['g'] != f['g']]
    altre = altre[:6]
    body = '''<div class="wrap fpage">
%s
<div class="crumb"><a href="/it/">REVOS</a><span>›</span><a href="/it/#funzioni">Funzioni</a><span>›</span>%s</div>
<main>
%s

<section class="fcta">
  <h2>Provalo sulle tue partite</h2>
  <p>30 giorni di prova gratuita, per Mac, Windows e Linux. Importi il video, tagghi e vedi subito se fa per il tuo staff.</p>
  <div class="cta"><a class="btn btn-lime" href="/it/#download">Scarica REVOS</a><a class="btn" href="/it/#funzioni">Vedi tutte le funzioni</a></div>
</section>

<section class="altre">
  <h2>Altre funzioni</h2>
  <div class="fgrid">%s</div>
</section>
</main>
%s
</div>''' % (fix_nav(nav0, True), H.escape(f['label']), sezione_pagina(f), ''.join(card(x) for x in altre), fix_footer(foot0, True))
    return '''%s<title>%s</title>
<meta name="description" content="%s">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="%s">
%s
<link rel="alternate" hreflang="it" href="%s">
<link rel="alternate" hreflang="x-default" href="%s">
<meta property="og:type" content="website"><meta property="og:site_name" content="REVOS">
<meta property="og:title" content="%s"><meta property="og:description" content="%s">
<meta property="og:url" content="%s"><meta property="og:locale" content="it_IT">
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
  var CUR = 'it';
  function pathFor(l) { return l === 'en' ? '/' : '/' + l + '/'; }
  [].forEach.call(document.querySelectorAll('.lang button'), function (b) {
    b.setAttribute('aria-pressed', b.dataset.l === CUR ? 'true' : 'false');
    b.addEventListener('click', function () {
      try { localStorage.setItem('revos-lang', b.dataset.l); } catch (e) {}
      if (b.dataset.l !== CUR) location.href = pathFor(b.dataset.l);
    });
  });
})();
</script>
%s
''' % (head_scripts, H.escape(title), H.escape(desc, quote=True), url, icons, url, SITE + '/', H.escape(title, quote=True), H.escape(desc, quote=True), url, img,
       H.escape(title, quote=True), H.escape(desc, quote=True), img, json.dumps(ld, ensure_ascii=False), fonts, body, navscript, fsscript)

def pagina_ok(f):
    d = os.path.join(IT, 'funzioni', f['slug'])
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(pagina(f))

for f in F: pagina_ok(f)

# ---------- /it/funzioni/ rimanda alla griglia nella home ----------
open(os.path.join(IT, 'funzioni', 'index.html'), 'w', encoding='utf-8').write('<!doctype html><html lang="it"><meta charset="utf-8"><title>Funzioni | REVOS</title><meta name="robots" content="noindex"><link rel="canonical" href="https://revosanalyst.com/it/#funzioni"><meta http-equiv="refresh" content="0; url=/it/#funzioni"><a href="/it/#funzioni">Funzioni</a>')

def griglia_gruppi():
    return '<div class="fgrid">%s</div>' % ''.join(card(f) for f in F)

# ---------- home ----------
h = s
h = h.replace('<div id="funzioni"></div>', '@@FUNZ@@', 1)
a = h.index('@@FUNZ@@')
live_start = h.index('<section class="feat" id="live">')
live_end = h.index('</section>', live_start) + len('</section>')
grid = '''<section class="funz" id="funzioni">
  <div class="head">
    <span class="tag">Funzioni</span>
    <h2>Tutto quello che serve a uno staff</h2>
    <p class="sub">Scegli una funzione per vedere come funziona, con le immagini e tutti i dettagli.</p>
  </div>
  %s
</section>''' % griglia_gruppi()
h = h[:a] + grid + h[live_end:]
h = h.replace(nav0.replace(LOGO, LOGO_URI), fix_nav(nav0, False).replace(LOGO, LOGO_URI), 1) if False else h
# nav della home (con il logo incorporato)
nav_home_old = s[s.index('<nav>'):s.index('</nav>') + 6]
nav_home_new = fix_nav(nav_home_old.replace(LOGO_URI, LOGO), False).replace(LOGO, LOGO_URI)
assert nav_home_old in h
h = h.replace(nav_home_old, nav_home_new, 1)
last = h.rindex('</style>') + len('</style>')
h = h[:last] + '\n<link rel="stylesheet" href="/revos-funzioni.css"> <!--REVOS-FUNZIONI-->\n<script src="/revos-menu.js" defer></script> <!--REVOS-FUNZIONI-->' + h[last:]
open(os.path.join(IT, 'index.html'), 'w', encoding='utf-8').write(h)

# ---------- sitemap ----------
sm = os.path.join(ROOT, 'sitemap.xml')
x = open(sm, encoding='utf-8').read()
x = re.sub(r'\s*<!--FUNZ-->.*?<!--/FUNZ-->', '', x, flags=re.S)
oggi = datetime.date.today().isoformat()
blk = '\n  <!--FUNZ-->' + ''.join('\n  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n  </url>' % (SITE, f['url'], oggi) for f in F) + '\n  <!--/FUNZ-->'
x = x.replace('</urlset>', blk + '\n</urlset>')
open(sm, 'w', encoding='utf-8').write(x)
print('OK', len(F), 'pagine; home', len(h), 'byte')
