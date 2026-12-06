/* Menu del sito "Milano in dati": barra in cima a ogni pagina, con il link alla home
   e l'elenco di tutte le sezioni. Nessuna dipendenza.
   Ogni pagina lo carica con:  <script src="../menu.js" defer></script>  (sulla home: menu.js).

   >>> QUANDO SI AGGIUNGE (O SI RINOMINA) UNA SEZIONE: aggiornare l'elenco SEZIONI qui sotto,
   >>> nello stesso ordine e con le stesse etichette dell'elenco numerato di docs/index.html.
   >>> Vedi strumenti/MENU_README.md. */
(function () {
  'use strict';

  // Testo statico per chi non ha JavaScript (strumenti/statico.py): con JavaScript la pagina lo ridisegna da sola, quindi si toglie.
  Array.prototype.forEach.call(document.querySelectorAll('.statico'), function (x) { if (x.parentNode) x.parentNode.removeChild(x); });

  // Articoli davanti ai numeri che si leggono con una vocale (otto, undici, ottanta, ottocento):
  // "il 8%" -> "l'8%", "del 11" -> "dell'11". Vale anche per i testi che le pagine scrivono dopo, nei grafici.
  var RX_ART = /(^|[^A-Za-zÀ-ÿ'’])(il|Il|del|Del|al|Al|dal|Dal|nel|Nel|sul|Sul) ((?:8\d{0,2}|11)(?:\.\d{3})*(?:,\d+)?)(?![\d])/g;
  function articolo(m, pre, a, n) { return pre + (a === 'il' ? 'l’' : a === 'Il' ? 'L’' : a + 'l’') + n; }
  function sistemaArticoli(radice) {
    if (!radice || !document.createTreeWalker) return;
    var w = document.createTreeWalker(radice, NodeFilter.SHOW_TEXT, null, false), t;
    while ((t = w.nextNode())) {
      var v = t.nodeValue;
      if (v && /\d/.test(v) && /(il|el|al|ul) (8|11)/i.test(v)) {
        var nv = v.replace(RX_ART, articolo);
        if (nv !== v) t.nodeValue = nv;
      }
    }
  }
  function avviaArticoli() {
    sistemaArticoli(document.body);
    if (!window.MutationObserver) return;
    var attesa = false;
    new MutationObserver(function () {
      if (attesa) return; attesa = true;
      (window.requestAnimationFrame || setTimeout)(function () { attesa = false; sistemaArticoli(document.body); });
    }).observe(document.body, { childList: true, subtree: true, characterData: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', avviaArticoli); else avviaArticoli();

  // path = cartella della sezione, relativa a docs/ (con la barra finale)
  var SEZIONI = [
    { path: 'temperature/',       label: 'Temperature' },
    { path: 'vie/',               label: 'Donne nelle vie' },
    { path: 'beni-culturali/',    label: 'Beni culturali' },
    { path: 'elezioni/',          label: 'Elezioni' },
    { path: 'aria/',              label: 'Aria' },
    { path: 'area-c/',            label: 'Area C' },
    { path: 'bici-auto-mezzi/',   label: 'Bici, auto o mezzi' },
    { path: 'scala/',             label: 'La Scala' },
    { path: 'citta-15-minuti/',   label: 'La città dei 15 minuti' },
    { path: 'violenza-politica/', label: 'Violenza politica' },
    { path: 'milano-raccontata/', label: 'Milano raccontata' },
    { path: 'neve-e-nebbia/',     label: 'Neve e nebbia' },
    { path: 'derby/',             label: 'Il derby' },
    { path: 'nomi-fermate/',      label: 'Nomi delle fermate' },
    { path: 'cinema-spariti/',    label: 'Cinema spariti' },
    { path: 'acqua-del-sindaco/', label: 'Acqua del sindaco' },
    { path: 'fogne/', label: 'Acqua e fogne' },
    { path: 'censimenti/',       label: 'Censimenti' },
    { path: 'prezzi-case/',      label: 'Prezzi delle case' },
    { path: 'bilancio-comune/',  label: 'Bilancio del Comune' },
    { path: 'spesa-sociale/', label: 'La spesa sociale del Comune' },
    { path: 'appalti/',          label: 'Appalti pubblici' },
    { path: 'affitti-brevi/',    label: 'Affitti brevi' },
    { path: 'case-servizi-reddito/', label: 'Servizi e prezzi delle case' },
    { path: 'alberi/',           label: 'Alberi della città' },
    { path: 'cani/',             label: 'Cani di Milano' },
    { path: 'morti/',            label: 'Morti giorno per giorno' },
    { path: 'matrimoni/',        label: 'Matrimoni e separazioni' },
    { path: 'biblioteche/',      label: 'Biblioteche' },
    { path: 'redditi/',          label: 'Redditi dal 2000' },
    { path: 'scuole/',           label: 'Scuole' },
    { path: 'pioggia/',          label: 'Quanto piove' },
    { path: 'caldo/',            label: 'Isola di calore' },
    { path: 'costo-vita/',       label: 'Quanto costa vivere' },
    { path: 'metro/',            label: 'Il metrò' },
    { path: 'ristoranti/',       label: 'Cosa si mangia' },
    { path: 'turisti/',          label: 'Turisti' },
    { path: 'pietre-inciampo/',  label: "Pietre d'inciampo" },
    { path: 'luoghi-cercati/',   label: 'Luoghi più cercati' },
    { path: 'scuole-domani/', label: 'Scuole di domani' },
    { path: 'quartieri-che-cambiano/', label: 'Quartieri che cambiano' },
    { path: 'pollini/', label: 'Pollini' },
    { path: 'case-popolari/', label: 'Case popolari vuote' },
    { path: 'beni-confiscati/', label: 'Beni confiscati' },
    { path: 'voto-reddito/', label: 'Voto e reddito' },
    { path: 'antenne/', label: 'Antenne dei cellulari' },
    { path: 'costruzioni/', label: 'Dove si costruisce' },
    { path: 'arrivi-partenze/', label: 'Chi arriva e chi lascia' },
    { path: 'comunita/', label: 'Le comunità' },
    { path: 'eta/', label: 'Età e centenari' },
    { path: 'benessere/', label: 'Benessere ISTAT' },
    { path: 'come-stanno/', label: 'Come stanno i milanesi' },
    { path: 'statue/', label: 'Statue e monumenti' },
    { path: 'incroci/', label: 'Incroci e incidenti' },
    { path: 'amministratori/', label: 'Chi governa Milano' },
    { path: 'botteghe/', label: 'Botteghe storiche' },
    { path: 'suolo/', label: 'Quanto suolo si consuma' },
    { path: 'pendolari/', label: 'Pendolari' },
    { path: 'reati/', label: 'Reati denunciati' },
    { path: 'dati-importanti/', label: 'Milano nei dati più importanti' },
    { path: 'il-sito/', label: 'Il sito: numeri e autore' },
    { path: 'quartiere/', label: 'Il tuo quartiere' },
    { path: 'permettersi/', label: 'Chi può permettersi dove' },
    { path: 'viaggio-linea/', label: 'Un viaggio in tram' },
    { path: 'speranza-vita/', label: 'Quanto si vive' },
    { path: 'case-vuote/', label: 'Case senza residenti' },
    { path: 'fondi-quartieri/', label: 'Soldi per i quartieri popolari' },
    { path: 'quartiere-ideale/', label: 'Il mio quartiere ideale' },
    { path: 'divisa/', label: 'Quanto è divisa Milano' },
    { path: 'sfratti/', label: 'Gli sfratti' },
    { path: 'lavoro/', label: 'Il lavoro per quartiere' },
    { path: 'rigenerazione/', label: 'Progetti di rigenerazione' },
    { path: 'rifiuti/', label: 'Rifiuti e differenziata' },
    { path: 'poverta-educativa/', label: 'Povertà educativa' },
    { path: 'parcheggi/', label: 'Parcheggi' },
    { path: 'targhe/', label: 'Lapidi e targhe' },
    { path: 'palazzi/', label: 'Età dei palazzi' },
    { path: 'eta-palazzi/', label: "L'età di ogni palazzo" },
    { path: 'reati-citta/', label: 'Reati e sicurezza in città' },
    { path: 'omicidi/', label: 'Gli omicidi' },
    { path: 'il-tuo-giorno/', label: 'Il tuo giorno a Milano' },
    { path: 'milano-trema/', label: 'Quante volte Milano ha tremato' },
    { path: 'indovina-quartiere/', label: 'Indovina il quartiere' },
    { path: 'attesa-fermata/', label: 'Quanto aspetti alla fermata' },
    { path: 'chilometri-duomo/', label: 'Milano per chilometri dal Duomo' },
    { path: 'storia-centro/', label: 'Il centro cambia' },
    { path: 'storia-case/', label: 'Le case vuote' },
    { path: 'anno-covid/', label: 'L’anno del Covid' },
    { path: 'nascite/', label: 'Nascite e mamme' },
    { path: 'tribunale/', label: 'Il tribunale di Milano' },
    { path: 'auto/', label: 'Le auto dei milanesi' },
    { path: 'taxi/', label: 'Taxi e NCC' },
    { path: 'carceri/', label: 'Le carceri di Milano' },
    { path: 'musei/', label: 'Musei' },
    { path: 'aeroporti/', label: 'Aeroporti' },
    { path: 'bici/', label: 'BikeMi e bici' },
    { path: 'medici-farmacie/', label: 'Medici e farmacie' },
    { path: 'consiglio/', label: 'Consiglio comunale' },
    { path: 'aula/', label: "Chi c'è in aula a Palazzo Marino" },
    { path: 'verde/', label: 'Parchi e verde' },
    { path: 'sport/', label: 'Impianti sportivi' },
    { path: 'violenza-donne/', label: 'Violenza contro le donne' },
    { path: 'terzo-settore/', label: 'Associazioni e terzo settore' },
    { path: 'cinque-per-mille/', label: 'Dove va il 5 per mille' },
    { path: 'imprese/', label: 'Imprese che nascono e muoiono' },
    { path: 'elenco/', label: 'Elenco di tutte le pagine' },
    { path: 'fonti/', label: 'Fonti e metodo' },
    { path: 'oltre-il-reddito/', label: 'Oltre il reddito' },
    { path: 'hinterland/', label: 'Hinterland' },
    { path: 'telefoni-pubblici/', label: 'Telefoni pubblici' },
    { path: 'tasse/', label: 'Tasse' },
    { path: 'vibrazioni/', label: 'Il respiro di Milano' },
    { path: 'consumi/', label: 'Quanta corrente, quanta acqua' },
    { path: 'universita/', label: 'Università' },
    { path: 'fuori-sede/', label: 'Fuori sede' },
    { path: 'ospedali/', label: 'Ospedali' },
    { path: 'ivg/', label: 'Interruzioni di gravidanza' },
    { path: 'catasto/', label: 'Il catasto' },
    { path: 'il-tuo-anno/', label: 'Il tuo anno' },
    { path: 'proverbi/', label: 'I proverbi alla prova' },
    { path: 'economia/', label: 'Milano in Italia e in Europa' },
    { path: 'occupazione/', label: 'Il lavoro che c’è' },
    { path: 'olimpiadi/', label: 'Le Olimpiadi, a cose fatte' },
    { path: 'case-energia/', label: 'Quanto consumano le case' },
    { path: 'negozi/', label: 'I negozi di Milano' },
    { path: 'voli/', label: 'Dove si vola da Milano' },
    { path: 'altezze/', label: 'Quanto è alta Milano' },
    { path: 'velocita/', label: 'Quanto vanno veloci tram e bus' },
    { path: 'sharing/', label: 'Monopattini, scooter e auto in condivisione' },
    { path: 'senza-dimora/', label: 'Senza dimora' },
    { path: 'anziani/', label: 'Chi si prende cura degli anziani' },
    { path: 'quiz/', label: 'Quante ne sai di Milano?' },
    { path: 'milanese/', label: 'Il milanese' },
    { path: 'peste/', label: 'La peste del 1630' },
    { path: 'stazioni/', label: 'I treni e le stazioni' },
    { path: 'bombardamenti/', label: 'Agosto 1943: la Milano bombardata' },
    { path: 'ambrogini/', label: 'Tutti gli Ambrogini' },
    { path: 'rumore/', label: 'Il rumore di Milano' },
    { path: 'cause-morte/', label: 'Di cosa si muore a Milano' },
    { path: 'infortuni/', label: 'Chi si fa male al lavoro' },
    { path: 'dopo-il-2019/', label: 'Milano dopo il 2019' }
  ];

  if (document.getElementById('mid-menu')) return; // già inserito

  // Radice del sito = cartella in cui sta menu.js (funziona anche se il sito è in una sottocartella)
  var script = document.currentScript;
  if (!script) {
    var all = document.getElementsByTagName('script');
    for (var i = 0; i < all.length; i++) {
      if (/(^|\/)menu\.js(\?|#|$)/.test(all[i].getAttribute('src') || '')) { script = all[i]; break; }
    }
  }
  var rootUrl = script ? new URL('./', script.src) : new URL('./', location.href);
  // Favicon (Duomo rosso nella ciambella delle linee): la aggiunge se la pagina non ce l'ha
  if (!document.querySelector('link[rel="icon"][href*="favicon.svg"]')) {
    [['icon', 'favicon.svg', 'image/svg+xml'], ['apple-touch-icon', 'apple-touch-icon.png', '']].forEach(function (f) {
      var l = document.createElement('link'); l.rel = f[0]; l.href = new URL(f[1], rootUrl).href; if (f[2]) l.type = f[2];
      document.head.appendChild(l);
    });
  }
  var rootPath = rootUrl.pathname;

  // Sezione corrente: il percorso della pagina, senza "index.html", confrontato con quello di ogni sezione
  var here = location.pathname.replace(/index\.html$/, '');
  // le anteprime (anteprima/<pagina>/) si comportano come la pagina vera: stessi capitoli, stessa voce accesa
  if (here.indexOf(rootPath + 'anteprima/') === 0) here = rootPath + here.slice((rootPath + 'anteprima/').length);
  var current = null;
  var isHome = (here === rootPath);
  for (var j = 0; j < SEZIONI.length; j++) {
    // la pagina e' nella sezione se il suo percorso comincia con quello della sezione (vale anche per le sottopagine, es. scala/prime/)
    if (here === rootPath + SEZIONI[j].path || here.indexOf(rootPath + SEZIONI[j].path) === 0) { current = SEZIONI[j].path; break; }
  }

  var css =
    '#mid-menu{font:15px/1.4 system-ui,"Segoe UI",Arial,sans-serif;color:#000;background:#fff;' +
    'border-bottom:1px solid #000;margin:0;padding:0;box-sizing:border-box;text-align:left;' +
    'position:sticky;top:0;z-index:1500;box-shadow:0 2px 6px rgba(0,0,0,.12)}' +
    '#mid-menu *{box-sizing:border-box}' +
    '#mid-menu .mid-bar{display:flex;flex-wrap:nowrap;align-items:center;justify-content:space-between;' +
    'gap:4px 12px;max-width:1100px;margin:0 auto;padding:6px 16px}' +
    '#mid-menu .mid-b{flex:none;display:inline-flex;align-items:center;gap:5px;font:inherit;font-size:14px;line-height:1.2;' +
    'color:#000;background:#fff;border:1.5px solid #000;border-radius:18px;padding:5px 11px;margin:0;min-height:34px;' +
    'white-space:nowrap;cursor:pointer;text-decoration:none}' +
    '#mid-menu .mid-b:hover{background:#eee;text-decoration:none}' +
    '#mid-menu .mid-home{background:#000;color:#fff;font-weight:700}' +
    '#mid-menu .mid-home:hover{background:#333}' +
    '#mid-menu .mid-lnk[aria-current]{background:#ffe1d6;border-color:#ff5a36}' +
    '#mid-menu .mid-lnks{display:flex;gap:8px;flex:1 1 auto;min-width:0;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;' +
    '-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 18px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 18px),transparent);padding-right:14px}' +
    '#mid-menu .mid-lnks::-webkit-scrollbar{display:none}' +
    '@media (min-width:640px){#mid-menu .mid-lnks{-webkit-mask-image:none;mask-image:none;padding-right:0}}' +
    '#mid-menu .mid-toggle{margin-left:auto}' +
    '#mid-menu .mid-toggle[aria-expanded=true]{background:#000;color:#fff}' +
    '@media (max-width:480px){#mid-menu .mid-home span{display:none}#mid-menu .mid-lnks{gap:5px}}' +
    '@media (max-width:400px){#mid-menu .mid-bar{padding:6px 10px;gap:5px}#mid-menu .mid-b{font-size:13px;padding:5px 9px}#mid-menu .mid-tx{display:none}#mid-menu .mid-toggle{padding:5px 9px}}' +
    '@media (max-width:360px){#mid-menu .mid-home span{display:none}#mid-menu .mid-b{font-size:12.5px;padding:5px 7px}}' +
    '#mid-menu .mid-panel{max-height:calc(100vh - 120px);overflow-y:auto}' +
    '#mid-menu .mid-cap{display:flex;gap:6px;overflow-x:auto;max-width:1100px;margin:0 auto;padding:6px 16px 8px;' +
    'border-top:1px solid #ddd;scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
    '#mid-menu .mid-cap::-webkit-scrollbar{display:none}' +
    '#mid-menu .mid-cap a{flex:none;max-width:240px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;' +
    'font-size:13px;line-height:1.3;border:1px solid #000;border-radius:14px;padding:4px 10px;color:#000;text-decoration:none}' +
    '#mid-menu .mid-cap a:hover{text-decoration:none;background:#eee}' +
    '#mid-menu .mid-cap a.on{background:#000;color:#fff}' +
    '#mid-menu .mid-prog{height:3px;width:0;background:#ff5a36}' +
    '#mid-menu a{color:#000;text-decoration:none}' +
    '#mid-menu a:hover{text-decoration:underline}' +
    '#mid-menu a:focus-visible,#mid-menu button:focus-visible{outline:2px solid #000;outline-offset:2px}' +
    '#mid-menu .mid-panel{max-width:1100px;margin:0 auto;padding:0 16px 8px}' +
    '#mid-menu .mid-panel[hidden]{display:none}' +
    '#mid-menu ul{list-style:none;margin:0;padding:0;columns:1}' +
    '#mid-menu li{margin:0;padding:0;break-inside:avoid}' +
    '#mid-menu li a{display:block;padding:7px 0;border-top:1px solid #ddd}' +
    '#mid-menu li a[aria-current]{font-weight:700;text-decoration:underline;text-underline-offset:3px}' +
    '#mid-menu .mid-q{display:block;width:100%;font:inherit;color:#000;background:#fff;border:1px solid #000;border-radius:0;padding:6px 10px;margin:0 0 8px;min-height:36px}' +
    '#mid-menu .mid-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 8px;padding:0}' +
    '#mid-menu .mid-chip{font:inherit;font-size:14px;color:#000;background:#fff;border:2px solid var(--c);border-radius:0;padding:3px 10px;margin:0;cursor:pointer;min-height:32px}' +
    '#mid-menu .mid-chip[aria-pressed=true]{background:var(--c);color:var(--tc);font-weight:700}' +
    '#mid-menu .mid-chip small{font-size:12px;opacity:.8}' +
    '#mid-menu .mid-vuoto{margin:8px 0;color:#555}' +
    '#mid-menu li[hidden],#mid-menu ul[hidden]{display:none}' +
    '@media (min-width:600px){#mid-menu ul{columns:2;column-gap:32px}}' +
    '@media (min-width:900px){#mid-menu ul{columns:3}}' +
    // risultati della ricerca nei contenuti: una colonna sola, righe alte abbastanza per il dito
    '#mid-menu ul.mid-ris{columns:1;max-width:760px}' +
    '#mid-menu .mid-ris a{padding:9px 0;min-height:40px}' +
    '#mid-menu .mid-ris .mid-da{color:#555}' +
    // 16px: sotto, l\'iPhone ingrandisce la pagina quando si tocca la casella
    '@media (max-width:599px){#mid-menu .mid-q{font-size:16px}}' +
    '@media print{#mid-menu{display:none}}';

  var style = document.createElement('style');
  style.id = 'mid-menu-style';
  style.textContent = css;
  document.head.appendChild(style);

  var nav = document.createElement('nav');
  nav.id = 'mid-menu';
  nav.setAttribute('aria-label', 'Sezioni');

  var bar = document.createElement('div');
  bar.className = 'mid-bar';

  // Barra: Home, i due strumenti sui quartieri, Cerca (apre l'elenco di tutte le pagine con la ricerca)
  var ICO_HOME = '<svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><path d="M8 1.5 1 7.5h2v7h4v-4.5h2v4.5h4v-7h2z" fill="currentColor"/></svg>';
  var ICO_CERCA = '<svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><circle cx="6.8" cy="6.8" r="4.8" fill="none" stroke="currentColor" stroke-width="2"/><path d="m10.4 10.4 4.1 4.1" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>';
  var home = document.createElement('a');
  home.className = 'mid-b mid-home';
  home.href = rootUrl.href;
  home.innerHTML = ICO_HOME + '<span>Home</span>';
  home.title = 'Milano in dati: la pagina iniziale';
  if (isHome) home.setAttribute('aria-current', 'page');
  bar.appendChild(home);
  // I collegamenti stanno in una fila che, sui telefoni stretti, scorre di lato (Home e Cerca restano ferme)
  var lnks = document.createElement('div');
  lnks.className = 'mid-lnks';
  [['dati-importanti/', 'Dati importanti'], ['quiz/', 'Quante ne sai?'], ['quartiere/', 'Il tuo quartiere'], ['quartiere-ideale/', 'Quartiere ideale'], ['il-sito/', 'Il sito']].forEach(function (x) {
    var a = document.createElement('a');
    a.className = 'mid-b mid-lnk';
    a.href = new URL(x[0], rootUrl).href;
    a.textContent = x[1];
    if (current === x[0]) a.setAttribute('aria-current', 'page');
    lnks.appendChild(a);
  });
  bar.appendChild(lnks);

  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'mid-b mid-toggle';
  btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-controls', 'mid-panel');
  btn.setAttribute('aria-label', 'Cerca una pagina');
  btn.innerHTML = ICO_CERCA + '<span class="mid-tx">Cerca</span>';
  bar.appendChild(btn);

  var panel = document.createElement('div');
  panel.className = 'mid-panel';
  panel.id = 'mid-panel';
  panel.hidden = true;

  var ul = document.createElement('ul');
  SEZIONI.forEach(function (s) {
    var li = document.createElement('li');
    var a = document.createElement('a');
    a.href = new URL(s.path, rootUrl).href;
    a.textContent = s.label;
    if (s.path === current) a.setAttribute('aria-current', 'page');
    li.appendChild(a);
    ul.appendChild(li);
  });
  var lis = ul.children;
  var q = document.createElement('input');
  q.type = 'search'; q.className = 'mid-q'; q.placeholder = 'Cerca pagine e capitoli (es. tso, affitti)'; q.setAttribute('aria-label', 'Cerca pagine e capitoli');
  q.setAttribute('autocomplete', 'off'); q.setAttribute('enterkeyhint', 'go');
  var chipBox = document.createElement('div');
  chipBox.className = 'mid-chips'; chipBox.setAttribute('role', 'group'); chipBox.setAttribute('aria-label', 'Filtra per tema'); chipBox.hidden = true;
  // risultati della ricerca nei contenuti (pagine e capitoli): al posto dell'elenco quando si scrive qualcosa
  var ris = document.createElement('ul');
  ris.className = 'mid-ris'; ris.hidden = true; ris.setAttribute('aria-label', 'Risultati della ricerca');
  var vuoto = document.createElement('p');
  vuoto.className = 'mid-vuoto'; vuoto.hidden = true; vuoto.textContent = 'Nessuna sezione corrisponde.';
  vuoto.setAttribute('aria-live', 'polite');
  panel.appendChild(q);
  panel.appendChild(chipBox);
  panel.appendChild(ul);
  panel.appendChild(ris);
  panel.appendChild(vuoto);

  // temi.json (letto una sola volta, da tutti): se manca, il menu funziona senza pulsanti dei temi
  var temiP = null;
  function getTemi() {
    if (!temiP) {
      temiP = window.fetch ? fetch(new URL('temi.json', rootUrl).href, { cache: 'no-cache' })
        .then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }) : Promise.resolve(null);
    }
    return temiP;
  }
  function norm(x) { return String(x || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
  var temaDi = {}, descDi = {}, nomeTemaDi = {}, filtroTema = '';
  // Ricerca tollerante, senza librerie: ignora maiuscole e accenti, singolare/plurale (aeroporto/aeroporti, scuola/scuole),
  // parole in qualsiasi ordine; cerca anche nella descrizione e nel nome del tema. Prima le pagine col nome che corrisponde.
  function radice(w) { return w.length > 3 ? w.replace(/[aeiou]+$/, '') : w; }
  function parole(x) { return norm(x).split(/[^a-z0-9]+/).filter(Boolean); }
  var lisFisse = null, dati = [];
  // ricerca per titolo (quella di sempre): si usa con la casella vuota, finché l'indice non è arrivato e se non arriva
  function filtraTitoli() {
    vuoto.textContent = 'Nessuna sezione corrisponde.';
    if (!lisFisse) lisFisse = Array.prototype.slice.call(ul.children);
    var w = parole(q.value), n = 0, punti = [];
    for (var m = 0; m < SEZIONI.length; m++) {
      var pt = 0, ok = !filtroTema || temaDi[SEZIONI[m].path] === filtroTema;
      if (ok && w.length) {
        if (!dati[m]) {
          var eti = parole(SEZIONI[m].label), alt = parole((descDi[SEZIONI[m].path] || '') + ' ' + (nomeTemaDi[SEZIONI[m].path] || ''));
          dati[m] = { e: eti, er: eti.map(radice), a: alt, ar: alt.map(radice) };
        }
        var d = dati[m];
        for (var k = 0; k < w.length && ok; k++) {
          var r = radice(w[k]), p = 0;
          for (var j = 0; j < d.e.length && p < 3; j++) {
            if (d.er[j] === r) p = 3; else if (d.e[j].indexOf(w[k]) === 0 || d.er[j].indexOf(r) === 0) p = Math.max(p, 2);
          }
          for (j = 0; j < d.a.length && p < 1; j++) {
            if (d.ar[j] === r || d.a[j].indexOf(w[k]) === 0 || d.ar[j].indexOf(r) === 0) p = 1;
          }
          if (!p) ok = false; else pt += p;
        }
      }
      lisFisse[m].hidden = !ok; if (ok) n++;
      punti.push(ok ? pt : -1);
    }
    // con qualcosa scritto: prima le corrispondenze migliori; senza: l'ordine di sempre
    var ordine = lisFisse.map(function (_, i) { return i; });
    if (w.length) ordine.sort(function (a, b) { return (punti[b] - punti[a]) || (a - b); });
    ordine.forEach(function (i) { ul.appendChild(lisFisse[i]); });
    vuoto.hidden = n !== 0;
    Array.prototype.forEach.call(chipBox.children, function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-tema') === filtroTema ? 'true' : 'false'); });
  }
  // ---- Ricerca nei contenuti: titoli dei capitoli e dei grafici, "Parole usate", sigle (TSO, IVG, NCC...).
  // L'indice docs/indice_ricerca.json lo scrive strumenti/indice_ricerca.py e si scarica solo quando si apre "Cerca".
  // Se non arriva o è rotto, resta la ricerca per titolo. Ordine dei risultati: pagine col titolo che corrisponde,
  // pagine con la descrizione, capitoli col titolo, capitoli con le parole chiave, poi il resto. Al massimo 12.
  var MAX_RIS = 12, MAX_CAP_PAGINA = 3;
  var VUOTE_Q = {};
  'a ad al allo alla ai agli alle e ed o di del dello della dei degli delle da dal dallo dalla dai dagli dalle in nel nello nella nei negli nelle su sul sullo sulla sui per tra fra con il lo la i gli le un uno una l d che chi'
    .split(' ').forEach(function (w) { VUOTE_Q[w] = 1; });
  var idxP = null, IDX = null;
  function lista(ws) { return { w: ws, r: ws.map(radice) }; }
  function preparaIndice(T) {
    if (!T || !T.pagine || !T.pagine.length) return null;
    var out = [];
    T.pagine.forEach(function (p, i) {
      if (!p || typeof p.p !== 'string' || typeof p.t !== 'string') return;
      var pg = { cap: false, path: p.p, t: p.t, m: p.m || '', w: lista(parole(p.t)), d: lista(parole(p.d || '')), k: lista(parole(p.k || '')), tm: null, o: i * 1000 };
      out.push(pg);
      (Array.isArray(p.c) ? p.c : []).forEach(function (c, j) {
        if (!c || typeof c[1] !== 'string' || !c[1]) return;
        out.push({ cap: true, pg: pg, a: String(c[0] || ''), t: c[1], w: lista(parole(c[1])), k: lista(parole(c[2] || '')), o: i * 1000 + j + 1 });
      });
    });
    return out.length ? out : null;
  }
  function getIndice() {
    if (!idxP) {
      idxP = (window.fetch && window.Promise ? fetch(new URL('indice_ricerca.json', rootUrl).href, { cache: 'no-cache' })
        .then(function (r) { return r.ok ? r.json() : null; }) : Promise.resolve(null))
        .then(function (T) {
          IDX = preparaIndice(T);
          if (IDX && !panel.hidden && q.value) filtra();
        })
        .catch(function () { IDX = null; });
    }
    return idxP;
  }
  // 3 = stessa parola (anche singolare/plurale), 2 = inizio di parola, 1 = dentro una parola (solo da 5 lettere in su)
  function punteggio(w, r, L) {
    var p = 0;
    for (var i = 0; i < L.w.length && p < 3; i++) {
      var x = L.w[i];
      if (x === w || (r.length > 2 && L.r[i] === r)) p = 3;
      else if (p < 2 && x.indexOf(w) === 0) p = 2;
      else if (p < 1 && w.length >= 5 && x.indexOf(w) > 0) p = 1;
    }
    return p;
  }
  function cercaIndice(testo) {
    var ws = parole(testo).filter(function (w) { return !VUOTE_Q[w] && (w.length > 1 || /\d/.test(w)); });
    if (!ws.length) return false; // solo paroline o lettere sparse: ricerca per titolo
    var rs = ws.map(radice), trovati = [];
    for (var n = 0; n < IDX.length; n++) {
      var it = IDX[n], pg = it.cap ? it.pg : it;
      if (filtroTema && (pg.m || temaDi[pg.path]) !== filtroTema) continue;
      if (pg.tm === null && nomeTemaDi[pg.path] != null) pg.tm = lista(parole(nomeTemaDi[pg.path]));
      var liv = 0, pt = 0, nelCap = 0, ok = true;
      for (var k = 0; k < ws.length && ok; k++) {
        var w = ws[k], r = rs[k], s;
        if (!it.cap) {
          if ((s = punteggio(w, r, it.w))) pt += 3 * s;                                     // titolo della pagina
          else if ((s = punteggio(w, r, it.d))) { pt += s; liv = Math.max(liv, s === 3 ? 1 : 3); } // descrizione (parola intera prima dei capitoli)
          else if ((s = punteggio(w, r, it.k) || (pg.tm ? punteggio(w, r, pg.tm) : 0))) { pt += s; liv = 4; } // parole chiave, tema
          else ok = false;
        } else {
          if ((s = punteggio(w, r, it.w))) { pt += 3 * s; nelCap++; liv = Math.max(liv, 2); } // titolo del capitolo
          else if ((s = punteggio(w, r, it.k))) { pt += s; nelCap++; liv = 3; }               // grafici, sigle, parole usate
          else if ((s = punteggio(w, r, pg.w) || punteggio(w, r, pg.k))) pt += s;             // "ospedali tso": la pagina aiuta
          else ok = false;
        }
      }
      if (!ok || (it.cap && !nelCap)) continue;
      trovati.push({ it: it, liv: it.cap ? Math.max(liv, 2) : liv, pt: pt });
    }
    trovati.sort(function (a, b) { return (a.liv - b.liv) || (b.pt - a.pt) || (a.it.o - b.it.o); });
    // al massimo 3 capitoli della stessa pagina, così entrano più pagine
    var perPagina = {}, scelti = [], tot = 0;
    trovati.forEach(function (x) {
      if (x.it.cap) {
        var c = perPagina[x.it.pg.path] = (perPagina[x.it.pg.path] || 0) + 1;
        if (c > MAX_CAP_PAGINA) return;
      }
      tot++;
      if (scelti.length < MAX_RIS) scelti.push(x);
    });
    ris.innerHTML = '';
    scelti.forEach(function (x) {
      var it = x.it, pg = it.cap ? it.pg : it;
      var li = document.createElement('li'), a = document.createElement('a');
      a.href = new URL(pg.path, rootUrl).href + (it.cap && it.a ? '#' + it.a : '');
      if (it.cap) {
        var da = document.createElement('span');
        da.className = 'mid-da';
        da.textContent = pg.t + ' → ';
        a.appendChild(da);
        a.appendChild(document.createTextNode(it.t));
      } else {
        a.textContent = pg.t;
        if (pg.path === current) a.setAttribute('aria-current', 'page');
      }
      li.appendChild(a);
      ris.appendChild(li);
    });
    ul.hidden = true;
    ris.hidden = false;
    vuoto.textContent = !scelti.length ? 'Nessuna pagina e nessun capitolo corrisponde.' :
      tot > scelti.length ? 'Altri ' + (tot - scelti.length) + ' risultati: aggiungi una parola per restringere.' : '';
    vuoto.hidden = !vuoto.textContent;
    Array.prototype.forEach.call(chipBox.children, function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-tema') === filtroTema ? 'true' : 'false'); });
    return true;
  }
  function filtra() {
    try {
      if (IDX && q.value.trim() && cercaIndice(q.value)) return;
    } catch (e11) { IDX = null; /* indice rotto: da qui in poi solo titoli */ }
    ris.hidden = true;
    ris.innerHTML = '';
    ul.hidden = false;
    filtraTitoli();
  }
  q.addEventListener('input', function () {
    try { getIndice(); } catch (e13) { /* senza indice: ricerca per titolo */ }
    filtra();
  });

  // Tastiera: freccia giù dalla casella va al primo risultato, frecce su e giù tra i risultati, Invio apre il primo
  function linkVisibili() {
    return Array.prototype.slice.call(panel.querySelectorAll('ul:not([hidden]) > li:not([hidden]) > a'));
  }
  q.addEventListener('keydown', function (e) {
    var ls;
    if (e.key === 'ArrowDown') {
      ls = linkVisibili();
      if (ls.length) { e.preventDefault(); ls[0].focus(); }
    } else if (e.key === 'Enter' && q.value.trim()) {
      ls = linkVisibili();
      if (ls.length) { e.preventDefault(); ls[0].click(); }
    }
  });
  panel.addEventListener('keydown', function (e) {
    if ((e.key !== 'ArrowDown' && e.key !== 'ArrowUp') || e.target === q || e.target.tagName !== 'A') return;
    var ls = linkVisibili(), i = ls.indexOf(e.target);
    if (i < 0) return;
    e.preventDefault();
    if (e.key === 'ArrowDown') { if (ls[i + 1]) ls[i + 1].focus(); }
    else if (i > 0) ls[i - 1].focus();
    else q.focus();
  });
  // un risultato nella stessa pagina (un capitolo) fa solo scorrere: il pannello si chiude
  ris.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a') : null;
    if (a && !e.ctrlKey && !e.metaKey && !e.shiftKey) setOpen(false);
  });

  function costruisciTemi() {
    if (chipBox.children.length) return;
    getTemi().then(function (T) {
      try {
        if (!T || !T.temi || !T.pagine || chipBox.children.length) return;
        var cont = {};
        var nomiT = {}; T.temi.forEach(function (t) { nomiT[t.id] = t.nome; });
        T.pagine.forEach(function (p) { temaDi[p.path] = p.tema; descDi[p.path] = p.descrizione || ''; nomeTemaDi[p.path] = nomiT[p.tema] || ''; cont[p.tema] = (cont[p.tema] || 0) + 1; });
        T.temi.forEach(function (t) {
          if (!cont[t.id]) return;
          var b = document.createElement('button');
          b.type = 'button'; b.className = 'mid-chip'; b.setAttribute('data-tema', t.id); b.setAttribute('aria-pressed', 'false');
          b.style.setProperty('--c', t.colore); b.style.setProperty('--tc', t.testo || '#fff');
          b.appendChild(document.createTextNode(t.nome + ' '));
          var sm = document.createElement('small'); sm.textContent = '(' + cont[t.id] + ')'; b.appendChild(sm);
          b.addEventListener('click', function () { filtroTema = (filtroTema === t.id ? '' : t.id); filtra(); });
          chipBox.appendChild(b);
        });
        chipBox.hidden = !chipBox.children.length;
        filtra();
      } catch (e3) { /* niente pulsanti, il menu resta com'era */ }
    });
  }

  nav.appendChild(bar);
  nav.appendChild(panel);

  function setOpen(open) {
    panel.hidden = !open;
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) {
      costruisciTemi();
      try { getIndice(); } catch (e12) { /* senza indice: ricerca per titolo */ }
      // la casella di ricerca pronta per scrivere (sul telefono apre la tastiera: è quello che si vuole toccando "Cerca")
      try { q.focus({ preventScroll: true }); } catch (e4) { q.focus(); }
    }
  }
  btn.addEventListener('click', function () { setOpen(panel.hidden); });
  nav.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !panel.hidden) { setOpen(false); btn.focus(); }
  });

  document.body.insertBefore(nav, document.body.firstChild);

  // ---- Barra fissa: i capitoli della pagina (dove ce ne sono almeno 4), la linea di lettura,
  // e gli elementi della pagina che restano fermi in alto spostati sotto la barra.
  try {
    var prog = document.createElement('div');
    prog.className = 'mid-prog';
    var cap = null, capH = [];
    // capitoli di servizio in fondo alla pagina: "Limiti dei dati" sì, "Milano contro i limiti" no
    var FUORI = /^(i )?limiti\b|^fonti e limiti|come (è|e'|&egrave;) fatto|metodo|^file|scaricabil|download|^fonti|pagine collegate|pagine vicine/i;
    var FUORI_ID = /come-(e|è)-fatto|metodo|^file|scaricabil|download|^fonti|pagine-collegate|pagine-vicine/i;
    function costruisciCapitoli() {
      if (cap || isHome || !current || current === 'elenco/' || current.indexOf('storia-') === 0) return;
      var hs = Array.prototype.filter.call(document.querySelectorAll('h2'), function (h) {
        var t = (h.textContent || '').trim();
        return t && !h.closest('#mid-menu') && !h.closest('#mid-vicine') && !h.closest('details') &&
          h.offsetParent !== null && !FUORI.test(t) && !FUORI_ID.test(h.id || '');
      });
      // data-capitolo="Nome": più titoli di fila con lo stesso nome fanno una sola voce nella barra
      var prima = [], ultimo = null;
      hs.forEach(function (h) {
        var g = h.getAttribute('data-capitolo');
        if (g && g === ultimo) return;
        ultimo = g || null;
        prima.push(h);
      });
      hs = prima;
      if (hs.length < 4) return;
      cap = document.createElement('div');
      cap.className = 'mid-cap';
      cap.setAttribute('aria-label', 'Capitoli della pagina');
      hs.forEach(function (h, i) {
        if (!h.id) h.id = 'cap-' + (i + 1);
        var a = document.createElement('a');
        a.href = '#' + h.id;
        a.textContent = h.getAttribute('data-capitolo') || h.textContent.trim().replace(/^\d+\.\s*/, '');
        a.title = a.textContent;
        cap.appendChild(a);
      });
      capH = hs;
      nav.insertBefore(cap, prog);
      aggiorna();
    }
    nav.appendChild(prog);

    var onK = -1;
    function aggiorna() {
      var navH = nav.offsetHeight;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      prog.style.width = (max > 0 ? Math.min(100, 100 * window.scrollY / max) : 0) + '%';
      if (!cap) return;
      var k = -1;
      for (var i = 0; i < capH.length; i++) { if (capH[i].getBoundingClientRect().top <= navH + 24) k = i; }
      if (k === onK) return;
      onK = k;
      for (var m = 0; m < cap.children.length; m++) cap.children[m].classList.toggle('on', m === k);
      if (k >= 0) {
        var c = cap.children[k];
        cap.scrollLeft = c.offsetLeft - cap.clientWidth / 2 + c.offsetWidth / 2;
      }
    }
    var tick = false;
    window.addEventListener('scroll', function () {
      if (tick) return; tick = true;
      window.requestAnimationFrame(function () { tick = false; aggiorna(); });
    }, { passive: true });
    // i grafici disegnati dopo cambiano le altezze: la voce accesa si ricalcola anche a pagina caricata e al ridimensionamento
    window.addEventListener('load', function () { onK = -2; aggiorna(); setTimeout(function () { onK = -2; aggiorna(); }, 1500); });
    window.addEventListener('resize', function () { onK = -2; aggiorna(); });

    // gli elementi "sticky" della pagina con top vicino a 0 finirebbero sotto la barra: li sposto sotto
    var altezzaPrima = -1;
    function spostaSticky() {
      // se il body ha un margine interno, la barra lo copre lo stesso: altrimenti il testo che scorre si vede ai lati
      var bs = window.getComputedStyle(document.body);
      nav.style.marginLeft = (-parseFloat(bs.paddingLeft) || 0) + 'px';
      nav.style.marginRight = (-parseFloat(bs.paddingRight) || 0) + 'px';
      nav.style.marginTop = (-parseFloat(bs.paddingTop) || 0) + 'px';
      var navH = nav.offsetHeight;
      document.documentElement.style.scrollPaddingTop = (navH + 8) + 'px';
      if (navH === altezzaPrima) return;
      altezzaPrima = navH;
      var tutti = document.body.querySelectorAll('*');
      for (var i = 0; i < tutti.length; i++) {
        var e = tutti[i];
        if (e === nav || nav.contains(e)) continue;
        var cs = window.getComputedStyle(e);
        if (cs.position !== 'sticky') continue;
        if (e.getAttribute('data-mid-top') === null) {
          if (cs.top === 'auto') continue;
          var t0 = parseFloat(cs.top);
          if (!(t0 < 80)) continue;
          // se un antenato scorre per conto suo (tabelle con barra di scorrimento), lo sticky vale li' dentro: non si tocca
          var p = e.parentElement, propria = false;
          while (p && p !== document.body) {
            var o = window.getComputedStyle(p);
            if (/(auto|scroll|hidden)/.test(o.overflowY + o.overflowX)) { propria = true; break; }
            p = p.parentElement;
          }
          if (propria) continue;
          e.setAttribute('data-mid-top', String(t0));
          if (parseInt(cs.zIndex, 10) >= 1500) e.style.zIndex = '1400';
        }
        e.style.top = (parseFloat(e.getAttribute('data-mid-top')) + navH) + 'px';
      }
    }
    // alcuni titoli si completano dopo (es. "Il 2026"): i nomi dei capitoli si rileggono
    function rinomina() {
      if (!cap) return;
      for (var i = 0; i < capH.length; i++) {
        var t = capH[i].getAttribute('data-capitolo') || capH[i].textContent.trim().replace(/^\d+\.\s*/, '');
        if (t && cap.children[i].textContent !== t) { cap.children[i].textContent = t; cap.children[i].title = t; }
      }
    }
    function tutto() { costruisciCapitoli(); rinomina(); spostaSticky(); aggiorna(); }
    tutto();
    window.addEventListener('load', tutto);
    setTimeout(tutto, 2500);
    // sul telefono la barra degli indirizzi che compare e sparisce fa "resize" di continuo: si ricalcola solo se cambia la larghezza
    var rt, larg = window.innerWidth;
    window.addEventListener('resize', function () {
      clearTimeout(rt);
      rt = setTimeout(function () { if (window.innerWidth !== larg && panel.hidden) { larg = window.innerWidth; tutto(); } }, 200);
    });
  } catch (e0) { /* barra fissa senza capitoli, pagina intatta */ }

  // ---- Arrivo su un capitolo da un'altra pagina (es. un risultato della ricerca: ospedali/#psichiatria).
  // Il browser salta al capitolo subito, ma poi i grafici disegnati sopra lo spingono giù: per qualche secondo
  // la pagina torna sul capitolo, e smette appena la persona scorre, tocca o usa la tastiera.
  try {
    var bersaglio = location.hash.length > 1 ? document.getElementById(decodeURIComponent(location.hash.slice(1))) : null;
    if (bersaglio && bersaglio.scrollIntoView) {
      var mossa = false, inizio = Date.now(), fermi = 0;
      var smetti = function () { mossa = true; };
      ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (ev) { window.addEventListener(ev, smetti, { passive: true, once: true }); });
      var giro = setInterval(function () {
        if (mossa || Date.now() - inizio > 8000 || !document.contains(bersaglio)) { clearInterval(giro); return; }
        var dove = bersaglio.getBoundingClientRect().top - nav.offsetHeight - 8;
        if (Math.abs(dove) > 4) { fermi = 0; bersaglio.scrollIntoView({ block: 'start' }); }
        else if (++fermi > 8 && document.readyState === 'complete') clearInterval(giro); // fermo da 2 secondi: basta
      }, 250);
    }
  } catch (e14) { /* niente: resta il salto normale del browser */ }

  // ---- "Pagine vicine": in fondo a ogni pagina (non sulla home né sulle bozze), 3-5 link a pagine dello stesso tema.
  // L'elenco dei temi sta in docs/temi.json (letto una volta); se manca o qualcosa va storto, la pagina resta com'è.
  try {
    if (!isHome && current && here.indexOf(rootPath + 'elenco/') !== 0) {
      getTemi()
        .then(function (T) {
          try {
            if (!T || !T.pagine || document.getElementById('mid-vicine')) return;
            var mia = null, i2;
            for (i2 = 0; i2 < T.pagine.length; i2++) { if (T.pagine[i2].path === current) { mia = T.pagine[i2]; break; } }
            if (!mia) return;
            var stesse = T.pagine.filter(function (p) { return p.tema === mia.tema; });
            var pos = stesse.indexOf(mia);
            var vicine = [];
            for (var k = 1; k < stesse.length && vicine.length < 4; k++) vicine.push(stesse[(pos + k) % stesse.length]);
            if (!vicine.length) return;
            var nomeTema = '';
            (T.temi || []).forEach(function (t) { if (t.id === mia.tema) nomeTema = t.nome; });

            var st = document.createElement('style');
            st.id = 'mid-vicine-style';
            st.textContent =
              '#mid-vicine{font:15px/1.4 system-ui,"Segoe UI",Arial,sans-serif;color:#000;background:#fff;' +
              'border-top:1px solid #000;margin:32px 0 0;padding:0;box-sizing:border-box;text-align:left;clear:both}' +
              '#mid-vicine *{box-sizing:border-box}' +
              '#mid-vicine .mv-in{max-width:1100px;margin:0 auto;padding:12px 16px 24px}' +
              '#mid-vicine h2{font:700 15px/1.3 system-ui,"Segoe UI",Arial,sans-serif;margin:0 0 6px;padding:0;color:#000}' +
              '#mid-vicine ul{list-style:none;margin:0;padding:0}' +
              '#mid-vicine li{margin:0;padding:0}' +
              '#mid-vicine li a{display:block;padding:8px 0;border-top:1px solid #ddd;color:#000;text-decoration:none}' +
              '#mid-vicine li a:hover b{text-decoration:underline}' +
              '#mid-vicine li span{display:block;color:#555;font-size:13px}' +
              '#mid-vicine a:focus-visible{outline:2px solid #000;outline-offset:2px}' +
              '@media print{#mid-vicine{display:none}}';
            document.head.appendChild(st);

            var box = document.createElement('aside');
            box.id = 'mid-vicine';
            box.setAttribute('aria-label', 'Pagine vicine');
            var inner = document.createElement('div');
            inner.className = 'mv-in';
            var h = document.createElement('h2');
            h.textContent = 'Pagine vicine' + (nomeTema ? ' · ' + nomeTema : '');
            var ul2 = document.createElement('ul');
            vicine.forEach(function (p) {
              var li = document.createElement('li');
              var a = document.createElement('a');
              a.href = new URL(p.path, rootUrl).href;
              var b = document.createElement('b');
              b.textContent = p.label;
              a.appendChild(b);
              if (p.descrizione) {
                var sp = document.createElement('span');
                sp.textContent = p.descrizione;
                a.appendChild(sp);
              }
              li.appendChild(a);
              ul2.appendChild(li);
            });
            inner.appendChild(h);
            inner.appendChild(ul2);
            box.appendChild(inner);
            document.body.appendChild(box);
          } catch (e2) { /* niente blocco, pagina intatta */ }
        })
        .catch(function () { /* niente blocco, pagina intatta */ });
    }
  } catch (e1) { /* niente blocco, pagina intatta */ }

  // ---- Menu a tendina per i campi con elenco di scelte (Davide, 7/11/2026, rifatto l'8/11):
  // - elenco corto (30 scelte o meno, senza data-mid-cerca): il campo diventa un vero <select>;
  //   il campo originale resta nella pagina, nascosto, e il codice della pagina continua a leggerlo e scriverlo.
  // - elenco lungo (quartieri, comuni, vie): pannello con ricerca. Al tocco mostra TUTTE le scelte, evidenzia
  //   quella attuale e seleziona il testo; filtra solo quando si scrive. Freccia a destra.
  // Le scelte si leggono dal <datalist> ogni volta (alcune pagine lo riempiono dopo).
  try {
    var ARROW = "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1l5 5 5-5' fill='none' stroke='%23000' stroke-width='2'/%3E%3C/svg%3E\")";
    var st2 = document.createElement('style');
    st2.textContent =
      '.mid-tendina{position:absolute;z-index:1600;background:#fff;border:1.5px solid #000;border-top:0;max-height:264px;overflow-y:auto;' +
      'font:15px/1.3 system-ui,"Segoe UI",Arial,sans-serif;color:#000;box-shadow:0 6px 14px rgba(0,0,0,.18);-webkit-overflow-scrolling:touch}' +
      '.mid-tendina[hidden]{display:none}' +
      '.mid-tendina button{display:block;width:100%;text-align:left;font:inherit;color:#000;background:#fff;border:0;border-top:1px solid #eee;' +
      'padding:10px 12px;margin:0;cursor:pointer;min-height:44px}' +
      '.mid-tendina button:hover,.mid-tendina button.on{background:#ffe1d6}' +
      '.mid-tendina button.cur{font-weight:700;background:#f3f3f3}' +
      '.mid-tendina button.cur.on{background:#ffe1d6}' +
      '.mid-tendina .mid-vuota{padding:10px 12px;color:#555}' +
      'input[data-mid-list]{background-image:' + ARROW + '!important;background-repeat:no-repeat!important;' +
      'background-position:right 12px center!important;background-size:12px 8px!important;padding-right:36px!important;text-overflow:ellipsis}' +
      'select.mid-sel{box-sizing:border-box;width:100%;max-width:100%;min-height:44px;-webkit-appearance:menulist;appearance:auto;cursor:pointer}';
    document.head.appendChild(st2);
    var tend = document.createElement('div');
    tend.className = 'mid-tendina';
    tend.hidden = true;
    tend.setAttribute('role', 'listbox');
    document.body.appendChild(tend);
    var attivo = null, scelte = [], evid = -1, corr = -1;
    var normT = function (x) { return String(x || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[’']/g, ' ').trim(); };
    var DESC = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
    function leggiOpzioni(dl) {
      var out = [];
      if (!dl) return out;
      Array.prototype.forEach.call(dl.querySelectorAll('option'), function (o) {
        var v = o.value || o.textContent; if (v) out.push({ v: v, t: o.label && o.label !== v ? v + ' · ' + o.label : v });
      });
      return out;
    }
    function opzioni(inp) {
      return leggiOpzioni(document.getElementById(inp.getAttribute('data-mid-list') || ''));
    }
    function posiziona() {
      if (!attivo) return;
      var r = attivo.getBoundingClientRect();
      tend.style.left = (r.left + window.scrollX) + 'px';
      tend.style.top = (r.bottom + window.scrollY) + 'px';
      tend.style.width = Math.max(200, r.width) + 'px';
    }
    // filtra=false: tutte le scelte (apertura); filtra=true: solo quelle che corrispondono a quanto scritto
    function apri(inp, filtra) {
      attivo = inp;
      // si filtra su quello che ha scritto la persona, non sul valore che la pagina può aver completato da sola
      var cur = normT(inp.value), q = filtra ? normT(inp._midTipo != null ? inp._midTipo : inp.value) : '', tutte = opzioni(inp);
      if (!tutte.length) { chiudi(); return; }
      scelte = tutte.filter(function (o) { return !q || normT(o.v).indexOf(q) !== -1 || normT(o.t).indexOf(q) !== -1; });
      // prima quelle che cominciano con quanto scritto
      if (q) scelte.sort(function (a, b) { return (normT(a.v).indexOf(q) === 0 ? 0 : 1) - (normT(b.v).indexOf(q) === 0 ? 0 : 1); });
      tend.innerHTML = '';
      evid = -1; corr = -1;
      if (!scelte.length) {
        var vv = document.createElement('div'); vv.className = 'mid-vuota'; vv.textContent = 'Nessun risultato'; tend.appendChild(vv);
      }
      scelte.slice(0, 400).forEach(function (o, i) {
        var b = document.createElement('button');
        b.type = 'button'; b.setAttribute('role', 'option'); b.textContent = o.t;
        if (!filtra && cur && normT(o.v) === cur) { b.className = 'cur'; b.setAttribute('aria-selected', 'true'); corr = i; }
        b.addEventListener('pointerdown', function (e) { e.preventDefault(); });
        b.addEventListener('click', function () { scegli(o.v); });
        tend.appendChild(b);
      });
      posiziona();
      tend.hidden = false;
      tend.scrollTop = 0;
      if (corr >= 0) {
        var bc = tend.querySelectorAll('button')[corr];
        if (bc) tend.scrollTop = Math.max(0, bc.offsetTop - tend.clientHeight / 2 + bc.offsetHeight / 2);
      }
    }
    function chiudi() { tend.hidden = true; evid = -1; }
    function scegli(v) {
      if (!attivo) return;
      var inp = attivo;
      inp.value = v;
      chiudi();
      inp.dispatchEvent(new Event('input', { bubbles: true }));
      inp.dispatchEvent(new Event('change', { bubbles: true }));
      try { inp.blur(); } catch (e5) { /* niente */ }
    }
    function agganciaPannello(inp, id) {
      inp.setAttribute('data-mid-list', id);
      inp.removeAttribute('list'); // niente doppio elenco del browser
      inp.setAttribute('autocomplete', 'off');
      var primo = false, eraAperto = false;
      inp.addEventListener('pointerdown', function () { eraAperto = !tend.hidden && attivo === inp; });
      inp.addEventListener('focus', function () {
        apri(inp, false);
        primo = true; setTimeout(function () { primo = false; }, 400);
        try { inp.select(); } catch (e7) { /* niente */ }
      });
      // il click che dà il focus non deve togliere la selezione del testo
      inp.addEventListener('mouseup', function (e) { if (primo) { e.preventDefault(); primo = false; } });
      inp.addEventListener('click', function (e) {
        var r = inp.getBoundingClientRect();
        if (e.clientX > r.right - 40) { // freccia: apre o chiude
          if (eraAperto) { chiudi(); } else if (tend.hidden || attivo !== inp) { apri(inp, false); }
        } else if (tend.hidden || attivo !== inp) { apri(inp, false); }
        eraAperto = false;
      });
      // Il testo scritto si segue in fase di cattura, prima che la pagina possa riscrivere il valore (es. completare il nome)
      var dopoPagina = null;
      inp.addEventListener('input', function (e) {
        var v = inp.value, d = (e && e.data) || '';
        if (dopoPagina !== null && inp._midTipo != null && e && e.inputType === 'insertText' && v === dopoPagina + d) inp._midTipo = inp._midTipo + d;
        else if (dopoPagina !== null && inp._midTipo != null && e && e.inputType === 'deleteContentBackward' && v === dopoPagina.slice(0, -1)) inp._midTipo = inp._midTipo.slice(0, -1);
        else inp._midTipo = v;
      }, true);
      inp.addEventListener('focus', function () { dopoPagina = null; inp._midTipo = null; });
      inp.addEventListener('input', function () {
        if (document.activeElement === inp) apri(inp, true);
        setTimeout(function () { dopoPagina = inp.value; }, 0);
      });
      inp.addEventListener('blur', function () { setTimeout(function () { if (attivo === inp) chiudi(); }, 150); });
      inp.addEventListener('keydown', function (e) {
        if (tend.hidden) {
          if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); apri(inp, false); }
          return;
        }
        var bs = tend.querySelectorAll('button');
        if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
          e.preventDefault();
          var base = evid >= 0 ? evid : (corr >= 0 ? corr : (e.key === 'ArrowDown' ? -1 : bs.length));
          evid = Math.max(0, Math.min(bs.length - 1, base + (e.key === 'ArrowDown' ? 1 : -1)));
          Array.prototype.forEach.call(bs, function (b, i) { b.classList.toggle('on', i === evid); });
          if (bs[evid]) bs[evid].scrollIntoView({ block: 'nearest' });
        } else if (e.key === 'Enter' && evid >= 0 && scelte[evid]) { e.preventDefault(); scegli(scelte[evid].v); }
        else if (e.key === 'Escape') chiudi();
      });
    }
    function agganciaSelect(inp, dl, id) {
      inp.setAttribute('data-mid-sel', id);
      var cs = window.getComputedStyle(inp);
      var sel = document.createElement('select');
      sel.className = 'mid-sel';
      var lab = inp.id ? document.querySelector('label[for="' + inp.id + '"]') : null;
      var nome = inp.getAttribute('aria-label') || (lab && lab.textContent.trim()) || inp.getAttribute('placeholder') || '';
      if (nome) sel.setAttribute('aria-label', nome);
      ['fontSize', 'fontWeight', 'fontFamily', 'color', 'backgroundColor', 'borderRadius',
       'paddingTop', 'paddingBottom', 'paddingLeft', 'lineHeight', 'marginTop', 'marginBottom'].forEach(function (p) {
        try { if (cs[p]) sel.style[p] = cs[p]; } catch (e8) { /* niente */ }
      });
      if (parseFloat(cs.borderTopWidth)) {
        sel.style.borderWidth = cs.borderTopWidth; sel.style.borderStyle = cs.borderTopStyle; sel.style.borderColor = cs.borderTopColor;
      } else { sel.style.border = '1.5px solid #000'; }
      inp.style.setProperty('display', 'none', 'important');
      inp.setAttribute('tabindex', '-1');
      inp.setAttribute('aria-hidden', 'true');
      inp.removeAttribute('list');
      inp.parentNode.insertBefore(sel, inp.nextSibling);
      function valoreVero() { return DESC.get.call(inp); }
      function sync(v) {
        if (v == null) v = valoreVero();
        var trovato = false;
        Array.prototype.forEach.call(sel.options, function (o) { if (o.value === v) trovato = true; });
        sel.value = trovato ? v : '';
      }
      function popola() {
        var op = leggiOpzioni(dl), cur = valoreVero();
        sel.innerHTML = '';
        var p = document.createElement('option'); p.value = ''; p.textContent = inp.getAttribute('placeholder') || 'Scegli…'; sel.appendChild(p);
        op.forEach(function (o) { var e = document.createElement('option'); e.value = o.v; e.textContent = o.t; sel.appendChild(e); });
        sync(cur);
      }
      // se il codice della pagina scrive input.value, il select segue
      Object.defineProperty(inp, 'value', {
        configurable: true, enumerable: true,
        get: function () { return DESC.get.call(inp); },
        set: function (v) { DESC.set.call(inp, v); sync(valoreVero()); }
      });
      sel.addEventListener('change', function () {
        DESC.set.call(inp, sel.value);
        inp.dispatchEvent(new Event('input', { bubbles: true }));
        inp.dispatchEvent(new Event('change', { bubbles: true }));
      });
      popola();
      try { new MutationObserver(popola).observe(dl, { childList: true, subtree: true, characterData: true }); } catch (e9) { /* niente */ }
    }
    function aggancia(inp) {
      if (inp.getAttribute('data-mid-list') || inp.getAttribute('data-mid-sel')) return;
      var id = inp.getAttribute('list');
      if (!id) return;
      var dl = document.getElementById(id);
      var n = leggiOpzioni(dl).length;
      if (!dl || !n) { // elenco ancora vuoto: si aspetta che la pagina lo riempia
        if (dl && !dl._midOss) {
          dl._midOss = true;
          try {
            var oss = new MutationObserver(function () { if (leggiOpzioni(dl).length) { oss.disconnect(); dl._midOss = false; aggancia(inp); } });
            oss.observe(dl, { childList: true, subtree: true });
          } catch (e10) { /* niente */ }
        }
        return;
      }
      var corto = n <= 30 && !inp.hasAttribute('data-mid-cerca') && inp.parentNode;
      if (corto) agganciaSelect(inp, dl, id); else agganciaPannello(inp, id);
    }
    function cercaCampi() { Array.prototype.forEach.call(document.querySelectorAll('input[list]'), aggancia); }
    cercaCampi();
    window.addEventListener('load', cercaCampi);
    setTimeout(cercaCampi, 2500);
    window.addEventListener('resize', posiziona);
    window.addEventListener('scroll', function () { if (!tend.hidden) posiziona(); }, { passive: true });
  } catch (e6) { /* senza tendina, i campi restano come erano */ }
})();

/* Visite: Google Analytics parte SOLO dopo "Accetto" nell'avviso cookie (stessa evidenza ai due pulsanti,
   chiudere senza scegliere = nessun conteggio). La scelta resta nel browser (localStorage 'mid-cookie').
   La pagina il-sito/#visite spiega tutto e ha il pulsante per cambiare scelta (window.midCookie()).
   Fuori da milanoindati.it (anteprime in locale, controlli automatici) Analytics non parte mai;
   con navigator.webdriver (i controlli automatici) l'avviso non si mostra, per non coprire i grafici. */
(function () {
  'use strict';
  var ID = 'G-T3DC886QPS', CHIAVE = 'mid-cookie';
  var src = (document.currentScript && document.currentScript.src) || '';
  var RADICE = src ? src.replace(/menu\.js(\?.*)?$/, '') : '/';
  var SITO = /(^|\.)milanoindati\.it$/.test(location.hostname) && !/\/anteprima\//.test(location.pathname);
  function leggi() { try { return localStorage.getItem(CHIAVE); } catch (e) { return null; } }
  function scrivi(v) { try { localStorage.setItem(CHIAVE, v); } catch (e) { /* niente */ } }
  var partito = false;
  function avvia() {
    if (partito || !SITO) return;
    partito = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', ID, { allow_google_signals: false, allow_ad_personalization_signals: false });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(s);
  }
  function togliCookie() {
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim();
      if (!/^_ga/.test(n)) return;
      ['', location.hostname, '.' + location.hostname.replace(/^www\./, '')].forEach(function (d) {
        document.cookie = n + '=; Max-Age=0; path=/' + (d ? '; domain=' + d : '');
      });
    });
  }
  var box = null;
  function chiudi() { if (box && box.parentNode) box.parentNode.removeChild(box); box = null; }
  function scegli(v) {
    var prima = leggi();
    scrivi(v);
    chiudi();
    if (v === 'si') avvia();
    else {
      // blocca subito Analytics: altrimenti Google riscrive i cookie mentre la pagina si ricarica
      window['ga-disable-' + ID] = true;
      togliCookie();
      if (prima === 'si' && partito) location.reload();
    }
  }
  function mostra() {
    if (box || !document.body) return;
    if (!document.getElementById('mid-ck-stile')) {
      var st = document.createElement('style');
      st.id = 'mid-ck-stile';
      st.textContent =
        '#mid-ck{position:fixed;left:12px;right:12px;bottom:12px;z-index:2147483000;max-width:560px;margin:0 auto;box-sizing:border-box;' +
        'background:#fff;color:#0b0d12;border:3px solid #0b0d12;border-top:6px solid #E30613;padding:14px 16px;' +
        'font:15px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.18)}' +
        '#mid-ck p{margin:0 0 12px}' +
        '#mid-ck a{color:#0b0d12;text-decoration:underline;text-underline-offset:2px}' +
        '#mid-ck .mid-ck-b{display:flex;gap:10px}' +
        '#mid-ck button{flex:1 1 0;min-height:44px;font:inherit;font-weight:700;font-size:15px;cursor:pointer;' +
        'background:#0b0d12;color:#fff;border:2px solid #0b0d12;padding:8px 12px}' +
        '#mid-ck button:hover{background:#2f3440}' +
        '@media print{#mid-ck{display:none}}';
      document.head.appendChild(st);
    }
    box = document.createElement('div');
    box.id = 'mid-ck';
    box.setAttribute('role', 'region');
    box.setAttribute('aria-label', 'Avviso sui cookie');
    box.innerHTML =
      '<p>Questo sito conta le visite con Google Analytics, che usa dei cookie. Serve solo a sapere quali pagine vengono lette: niente pubblicità. <a href="' + RADICE + 'il-sito/#visite">Come funziona</a></p>' +
      '<div class="mid-ck-b"><button type="button" data-v="si">Accetto</button><button type="button" data-v="no">Rifiuto</button></div>';
    box.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('button[data-v]') : null;
      if (b) scegli(b.getAttribute('data-v'));
    });
    document.body.appendChild(box);
  }
  window.midCookie = mostra;
  var scelta = leggi();
  if (scelta === 'si') avvia();
  else if (scelta === 'no') togliCookie(); // cookie rimasti da prima del rifiuto
  else if (!navigator.webdriver) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mostra); else mostra();
  }
})();

/* "Come citarci": riquadro in fondo a ogni pagina (dentro il <footer>, o in fondo a <main> se manca).
   Licenza scelta da Davide il 15/11/2026: CC BY-NC 4.0. Spiegazione lunga in il-sito/#citare. */
(function () {
  'use strict';
  try {
    if (document.getElementById('mid-cita')) return;
    var src = (document.currentScript && document.currentScript.src) || '';
    var RADICE = src ? src.replace(/menu\.js(\?.*)?$/, '') : '/';
    function metti() {
      if (document.getElementById('mid-cita')) return;
      var dove = document.querySelector('main footer') || document.querySelector('footer') || document.querySelector('main');
      if (!dove) return;
      var st = document.createElement('style');
      st.textContent = '#mid-cita{margin:1.2em 0;padding:12px 14px;border:3px solid #0b0d12;border-left:10px solid #E30613;background:#fff;color:#0b0d12;font-size:15px;line-height:1.45}' +
        '#mid-cita a{color:#0b0d12;text-decoration:underline;text-underline-offset:2px}#mid-cita q{font-weight:700;quotes:"«" "»"}';
      document.head.appendChild(st);
      var p = document.createElement('p');
      p.id = 'mid-cita';
      p.innerHTML = '<b>Come citarci.</b> Grafici, mappe e testi di Milano in dati si possono riusare solo per scopi non commerciali, scrivendo sempre <q>Fonte: Milano in dati, milanoindati.it</q> con il link alla pagina (licenza <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.it" rel="license noopener">CC BY-NC 4.0</a>). Per usi commerciali serve il permesso: <a href="mailto:davide.caniatti@gmail.com">davide.caniatti@gmail.com</a>. I dati delle fonti restano con le loro licenze, elencate qui sopra. <a href="' + RADICE + 'il-sito/#citare">Tutte le regole</a>';
      if (dove.tagName === 'FOOTER') dove.insertBefore(p, dove.firstChild); else dove.appendChild(p);
      // rimando al profilo Instagram (aperto il 18/11/2026), subito sotto "Come citarci"
      var ig = document.createElement('p');
      ig.id = 'mid-social';
      ig.style.cssText = 'margin:0 0 1.2em;font-size:15px;line-height:1.45;color:#0b0d12';
      ig.innerHTML = '<b>Milano in dati è anche su Instagram:</b> <a href="https://www.instagram.com/milanoindati/" rel="me noopener" style="color:#0b0d12;font-weight:700;text-decoration:underline;text-underline-offset:2px">@milanoindati</a>, un dato su Milano ogni settimana.';
      p.insertAdjacentElement('afterend', ig);
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', metti); else metti();
  } catch (e) { /* senza riquadro */ }
})();
