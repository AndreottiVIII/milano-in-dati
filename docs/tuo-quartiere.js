/* Milano in dati · «Il sito letto dal tuo quartiere» (bozza del 10/12/2026)
   Un file solo, condiviso: ogni pagina lo carica con una riga, dopo menu.js:
     <script src="../tuo-quartiere.js" defer></script>   (home: src="tuo-quartiere.js")
   - Il quartiere scelto resta nel browser (localStorage 'mid-tuo-quartiere'): niente cookie, niente server.
   - Home: il riquadro nero «Il tuo quartiere» diventa la scheda corta del quartiere (o l'invito a sceglierlo);
     nelle tessere delle pagine con un dato per quartiere compare il numero del quartiere.
   - Pagine con un dato per quartiere (tabella PAG): sotto il titolo la riga «Nel tuo quartiere: X (Milano: Y)».
   - Pagina quartiere: la scheda «<quartiere> in N numeri», un riquadro per ogni pagina, in apertura.
   Dati: quartiere/data/schede.json (lo stesso file della pagina «Il tuo quartiere»). */
(function () {
  'use strict';
  if (window.__tq) return; window.__tq = true;

  var KEY = 'mid-tuo-quartiere', KEY_NO = 'mid-tuo-quartiere-no';
  var ME = document.currentScript && document.currentScript.src;
  var ROOT = new URL('./', ME || document.baseURI).href;              // radice del sito (docs/)
  var DATI = ROOT + 'quartiere/data/schede.json';
  var INK = '#0b0d12', RED = '#E30613';

  /* pagina → [dato principale, ancora della sezione, nome breve della pagina, etichetta breve, opzioni]
     opzioni: s = segno + davanti ai positivi; c = conteggio (niente striscia né posto) */
  var PAG = {
    'eta': ['eta_media', 'quartieri', 'Età e centenari', 'età media, anni'],
    'comunita': ['stranieri', 'quartiere', 'Le comunità', 'residenti con cittadinanza non italiana'],
    'censimenti': ['laureati', 'tuo', 'Censimenti', 'residenti con un titolo universitario'],
    'arrivi-partenze': ['saldo_migratorio', 'quartieri', 'Chi arriva e chi lascia', 'residenti in più ogni 1.000 l’anno, tra chi arriva e chi parte', 's'],
    'redditi': ['reddito', 'cap', 'Redditi', 'reddito medio per contribuente'],
    'prezzi-case': ['prezzo_vendita', 'zona', 'Prezzi delle case', 'prezzo delle case al m²'],
    'quartieri-che-cambiano': ['cambiamento', 'classifica', 'Quartieri che cambiano', 'posto tra i quartieri che cambiano di più'],
    'affitti-brevi': ['airbnb', 'dove', 'Affitti brevi', 'annunci di affitto breve ogni 100 case'],
    'case-popolari': ['aler', 'dove', 'Case popolari', 'canone ALER per abitazione, € l’anno (2016)', 'c'],
    'costruzioni': ['nuove_case', 'dove', 'Dove si costruisce', 'case nuove ogni 1.000 abitanti, 2014-2024'],
    'citta-15-minuti': ['c15_10', 'quartiere', 'La città dei 15 minuti', 'servizi a 15 minuti a piedi, su 10'],
    'scuole': ['alunni_var', 'quartiere', 'Scuole', 'alunni nelle scuole del quartiere, 2015-2024', 's'],
    'scuole-domani': ['alunni_2034', 'quartieri', 'Scuole di domani', 'alunni previsti nel 2034 rispetto al 2024', 's'],
    'biblioteche': ['biblioteche', 'mappa', 'Biblioteche', 'biblioteche comunali nel quartiere', 'c'],
    'antenne': ['antenne', 'quartiere', 'Antenne dei cellulari', 'impianti per cellulari ogni 1.000 abitanti'],
    'alberi': ['alberi', 'tuo', 'Alberi della città', 'alberi del Comune ogni 1.000 abitanti'],
    'suolo': ['suolo', 'quartieri', 'Quanto suolo si consuma', 'suolo consumato'],
    'caldo': ['notte_calda', 'tuo', 'Isola di calore', 'gradi in più di notte rispetto alla campagna'],
    'ristoranti': ['locali', 'quartiere', 'Cosa si mangia', 'bar e ristoranti ogni 1.000 abitanti'],
    'cani': ['aree_cani', 'quartiere', 'Cani di Milano', 'aree cani ogni 100.000 abitanti'],
    'beni-confiscati': ['confiscati', 'dove', 'Beni confiscati', 'beni confiscati alla mafia nel quartiere', 'c'],
    'botteghe': ['botteghe', 'tuo', 'Botteghe storiche', 'botteghe storiche nel quartiere', 'c'],
    'pietre-inciampo': ['pietre', 'quartieri', 'Pietre d’inciampo', 'pietre d’inciampo ogni 10.000 abitanti'],
    'statue': ['opere', 'dove', 'Statue e monumenti', 'statue, lapidi e murali per km²'],
    'elezioni': ['affluenza22', 'luogo', 'Elezioni', 'affluenza alle politiche 2022']
  };
  /* i quattro numeri della home (se uno manca si passa al successivo) */
  var HOME = ['eta_media', 'prezzo_vendita', 'reddito', 'c15_10', 'laureati', 'stranieri', 'alberi', 'suolo', 'affluenza22'];
  /* colore del bordo per capitolo della scheda: niente rosso (è di Milano) */
  var COL = { 'Chi ci abita': '#7B3FA0', 'Case e soldi': '#F58220', 'Servizi e scuole': '#0072BC', 'Verde e clima': '#00A651',
    'Vita in strada': '#FFD500', 'Storia e memoria': '#8C5A32', 'Voto': '#00A19A' };

  /* ---------- pagina in cui siamo ---------- */
  var rel = document.baseURI.split('#')[0].split('?')[0];
  rel = rel.indexOf(ROOT) === 0 ? rel.slice(ROOT.length) : '';
  var SLUG = rel.replace(/index\.html$/, '').split('/')[0];
  var HOMEP = SLUG === '' && !!document.getElementById('temi');
  var QPAGE = SLUG === 'quartiere';
  var CONF = PAG[SLUG] || null;
  var ANTE = /\/anteprima\/tq-/.test(location.pathname);
  if (!HOMEP && !QPAGE && !CONF) return;                                // pagina senza dato per quartiere: niente

  /* ---------- memoria nel browser ---------- */
  function leggi() { try { var s = JSON.parse(localStorage.getItem(KEY) || 'null'); return s && s.id ? s : null; } catch (e) { return null; } }
  function salva(n) { try { localStorage.setItem(KEY, JSON.stringify({ id: n.id, nome: n.nome })); localStorage.removeItem(KEY_NO); } catch (e) { /* niente */ } }
  function togli() { try { localStorage.removeItem(KEY); } catch (e) { /* niente */ } }
  function noInvito() { try { return localStorage.getItem(KEY_NO) === '1'; } catch (e) { return false; } }
  function setNoInvito() { try { localStorage.setItem(KEY_NO, '1'); } catch (e) { /* niente */ } }

  /* ---------- numeri ---------- */
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function it(v, d) {
    var neg = v < 0, p = Math.abs(v).toFixed(d || 0).split('.');
    return (neg ? '−' : '') + p[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.') + (p[1] ? ',' + p[1] : '');
  }
  function fmt(ind, v, segno) {
    if (v == null) return '';
    var s = ind.fmt === 'eur' ? it(v, 0) + ' €' : ind.fmt === 'pct' ? it(v, ind.dec) + '%' : ind.fmt === 'int' ? it(v, 0) : it(v, ind.dec);
    return (segno && v > 0 ? '+' : '') + s;
  }
  function norm(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[’']/g, ' ').replace(/\s+/g, ' ').trim(); }

  var S = null, IND = {}, NIL = {}, attesa = null;
  function carica() {
    if (attesa) return attesa;
    attesa = fetch(DATI).then(function (r) { if (!r.ok) throw new Error('schede ' + r.status); return r.json(); })
      .then(function (d) { S = d; d.indicatori.forEach(function (i) { IND[i.id] = i; }); d.nil.forEach(function (n) { NIL[n.id] = n; }); return d; });
    return attesa;
  }
  function trova(nome) {
    var q = norm(nome); if (!q || !S) return null;
    var m = S.nil.filter(function (n) { return norm(n.nome) === q; });
    if (!m.length) m = S.nil.filter(function (n) { return norm(n.nome).indexOf(q) === 0; });
    return m.length === 1 ? m[0] : null;
  }

  /* un dato del quartiere, già pronto per le frasi */
  function dato(slug, id) {
    var c = PAG[slug], ind = IND[c[0]], cell = (S.valori[String(id)] || {})[c[0]] || {};
    var o = { slug: slug, c: c, ind: ind, cell: cell, v: cell.v, poco: !!cell.f, conto: c[4] === 'c' || ind.tipo === 'conto', segno: c[4] === 's' };
    o.ok = cell.v != null;
    if (ind.tipo === 'rango') { o.val = o.ok ? cell.v + '°' : ''; o.mil = ''; }
    else { o.val = o.ok ? fmt(ind, cell.v, o.segno) : ''; o.mil = milano(ind, o.segno); }
    o.posto = (o.ok && cell.r != null && !cell.f && !o.conto && ind.tipo !== 'rango') ? cell.r + '° su ' + ind.n : '';
    if (ind.tipo === 'rango' && o.ok) o.posto = 'su ' + ind.n + (cell.x && cell.x.tip ? ' · ' + cell.x.tip.toLowerCase() : '');
    return o;
  }
  function milano(ind, segno) {
    if (ind.citta != null && typeof ind.citta === 'number') {
      if (/^mediana/.test(ind.ref || '')) return 'quartiere tipico ' + fmt(ind, ind.citta);
      return 'Milano ' + fmt(ind, ind.citta, segno);
    }
    if (ind.ref && /^sul totale/.test(ind.ref)) return 'in tutta Milano ' + ind.ref.replace(/^sul totale:\s*/, '');
    return '';
  }
  function perche(o) {
    if (o.cell.m) return o.cell.m;
    return 'la pagina non ha il dato per questo quartiere';
  }
  /* striscia: dal quartiere più basso al più alto, tacca rossa = Milano, pallino nero = il quartiere */
  function striscia(o) {
    var ind = o.ind;
    if (!o.ok || o.conto || ind.tipo === 'rango' || ind.min == null || ind.max == null || ind.max === ind.min) return '';
    function x(v) { return Math.max(0, Math.min(1, (v - ind.min) / (ind.max - ind.min))) * 100; }
    var h = '<span class="tq-s" aria-hidden="true"><i class="tq-l"></i>';
    if (typeof ind.citta === 'number' && !/^mediana/.test(ind.ref || '')) h += '<i class="tq-m" style="left:' + x(ind.citta).toFixed(1) + '%"></i>';
    h += '<i class="tq-p' + (o.poco ? ' tq-vuoto' : '') + '" style="left:' + x(o.v).toFixed(1) + '%"></i></span>';
    return h;
  }

  /* ---------- stile (prefisso tq-) ---------- */
  var css = document.createElement('style');
  css.textContent = [
    '.tq-riga{margin:0 0 1em;padding:8px 10px 9px 12px;border-left:5px solid ' + INK + ';background:#f4f5f7;font-size:14px;line-height:1.35;color:' + INK + '}',
    '.tq-riga b{font-weight:800}.tq-riga .tq-k{display:block;font-size:12px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:#5f6673;margin:0 0 2px}',
    '.tq-riga .tq-big{font-size:20px;font-weight:800;letter-spacing:-.01em;white-space:nowrap}',
    '.tq-riga .tq-due{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;margin-top:5px}',
    '.tq-riga .tq-s{flex:0 0 120px}',
    '.tq-btn{font:inherit;font-size:13px;font-weight:700;color:' + INK + ';background:none;border:0;padding:4px 0;margin:0;text-decoration:underline;text-underline-offset:3px;cursor:pointer;min-height:32px}',
    '.tq-riga a{color:' + INK + ';font-weight:700;text-underline-offset:3px}',
    '.tq-s{position:relative;display:block;height:16px;min-width:80px}',
    '.tq-s .tq-l{position:absolute;left:0;right:0;top:7px;height:2px;background:#9aa1ad}',
    '.tq-s .tq-m{position:absolute;top:0;width:3px;height:16px;margin-left:-1.5px;background:' + RED + '}',
    '.tq-s .tq-p{position:absolute;top:2px;width:12px;height:12px;margin-left:-6px;border-radius:50%;background:' + INK + ';box-shadow:0 0 0 1.5px #fff}',
    '.tq-s .tq-p.tq-vuoto{background:#fff;border:2px dashed ' + INK + ';box-sizing:border-box}',
    '.tq-scegli{margin:8px 0 0}.tq-scegli label{display:block;font-size:13px;font-weight:700;margin:0 0 4px}',
    '.tq-scegli input{font:inherit;font-size:16px;width:100%;max-width:420px;box-sizing:border-box;border:2px solid ' + INK + ';border-radius:0;padding:9px 10px;background:#fff;color:' + INK + '}',
    '.tq-priv{font-size:12.5px;color:#5f6673;margin:5px 0 0}',
    '.tq-scegli[hidden],.tq-riga [hidden],.tq-riga[hidden],.tq-home a[hidden]{display:none}',
    /* home */
    '.quartiere.tq-home{text-decoration:none}.tq-home .t{text-decoration:none!important}',
    '.tq-home .tq-cells{display:grid;grid-template-columns:1fr 1fr;gap:8px}',
    '.tq-home .tq-cell{display:block;background:#fff;color:#000;text-decoration:none;padding:8px 9px 9px;min-width:0}',
    '.tq-home .tq-cell:hover,.tq-home .tq-cell:focus-visible{outline:3px solid #FFD500;outline-offset:-3px}',
    '.tq-home .tq-cell .tq-n{display:block;font-size:24px;font-weight:700;letter-spacing:-.02em;line-height:1.05;white-space:nowrap}',
    '.tq-home .tq-cell .tq-e{display:block;font-size:12px;line-height:1.25;min-height:2.5em;margin:2px 0 4px}',
    '.tq-home .tq-cell .tq-r{display:block;font-size:12px;line-height:1.25;color:#333;margin-top:3px}',
    '.tq-home .tq-sal{font-size:15px;margin:0}.tq-home .tq-sal b{color:#FFD500}',
    '.tq-home .tq-az{display:flex;flex-wrap:wrap;gap:4px 18px;align-items:center}',
    '.tq-home .tq-az a{color:#fff;font-size:15px;font-weight:700}',
    '.tq-home .tq-btn{color:#fff;font-size:14px}',
    '.tq-home .tq-priv{color:#cfd3da;margin:0}',
    /* computer: con un quartiere scelto il riquadro nero si allarga e i 4 numeri stanno su una riga (prima, in 2x2, allungavano anche il titolo rosso) */
    '@media(min-width:800px){.quartiere.tq-home{padding:18px 18px 16px;gap:10px}.tq-home .t{font-size:34px}.tq-home .tq-cells{gap:6px}.tq-home .tq-cell{padding:7px 8px 8px}.tq-home .tq-cell .tq-n{font-size:21px}.tq-home .tq-sal{font-size:14px}}',
    '@media(min-width:1100px){.hero.tq-con{grid-template-columns:1fr 1fr}.tq-home .tq-cells{grid-template-columns:repeat(4,minmax(0,1fr))}.tq-home .tq-cell .tq-e{min-height:2.5em}}',
    '.tq-home .tq-scegli label{color:#fff;font-size:15px;font-weight:400}',
    '.tq-home .tq-scegli input{border-color:#fff}',
    '.tessera .tq-t{display:flex;align-items:center;gap:6px;margin:8px 0 0;font-size:13px;line-height:1.25}',
    '.tessera .tq-t i{flex:none;width:9px;height:9px;border-radius:50%;background:' + INK + '}',
    '.tessera .tq-t b{font-weight:700}',
    /* pagina quartiere: la scheda */
    '#tq-scheda-box{margin:1.4em 0 .4em}',
    '#tq-scheda-box h2{margin-bottom:.2em}',
    '.tq-leg{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:center;font-size:13px;color:#5f6673;margin:.4em 0 .8em}',
    '.tq-leg i{display:inline-block;vertical-align:middle;margin-right:5px}',
    '.tq-gr{display:grid;grid-template-columns:1fr 1fr;gap:8px}',
    '@media(min-width:640px){.tq-gr{grid-template-columns:1fr 1fr 1fr}}',
    '.tq-c{display:block;border-top:6px solid var(--k);background:#f4f5f7;padding:7px 9px 9px;min-width:0;color:' + INK + ';text-decoration:none}',
    '.tq-c:hover,.tq-c:focus-visible{outline:2px solid ' + INK + ';outline-offset:-2px}',
    '.tq-c .tq-pg{display:block;font-size:12px;font-weight:800;line-height:1.2;min-height:2.4em}',
    '.tq-c .tq-n{display:block;font-size:24px;font-weight:800;letter-spacing:-.02em;line-height:1.05;white-space:nowrap}',
    '.tq-c .tq-e{display:block;font-size:12px;color:#2f3440;line-height:1.25;min-height:2.5em;margin:2px 0 4px}',
    '.tq-c .tq-r{display:block;font-size:12px;font-weight:700;margin:3px 0 0}.tq-c .tq-r span{font-weight:400;color:#5f6673}',
    '.tq-c .tq-f{display:block;font-size:12px;color:#5f6673;margin-top:2px}',
    '.tq-mio{margin:10px 0 0;padding:9px 12px;border:2px solid ' + INK + ';font-size:14.5px;line-height:1.35}',
    '.tq-mio .tq-salva{font:inherit;font-weight:800;font-size:15px;background:' + INK + ';color:#fff;border:0;border-radius:0;padding:10px 14px;margin:6px 0 0;cursor:pointer;min-height:44px}',
    '.tq-senza{font-size:13px;color:#5f6673;margin:8px 0 0}',
    /* scelta sulla mappa */
    '.tq-apri-mappa{display:block;font:inherit;font-size:15px;font-weight:700;color:' + INK + ';background:#fff;border:2px solid ' + INK + ';border-radius:0;padding:9px 12px;margin:8px 0 10px;min-height:44px;cursor:pointer;text-align:left}',
    '.tq-apri-mappa:hover,.tq-apri-mappa:focus-visible{background:#FFD500}',
    '.tq-riga .tq-apri-mappa{margin:0 0 10px}',
    '.tq-home .tq-apri-mappa{border-color:#FFD500;background:#FFD500;color:#000}.tq-home .tq-apri-mappa:hover,.tq-home .tq-apri-mappa:focus-visible{background:#fff;border-color:#fff}',
    '.tq-mp{position:fixed;inset:0;width:100%;height:100%;max-width:none;max-height:none;margin:0;padding:0;border:0;background:#fff;color:' + INK + ';z-index:3000;overflow:hidden}',
    '.tq-mp[open]{display:flex;flex-direction:column}',
    '.tq-mp::backdrop{background:rgba(11,13,18,.6)}',
    '.tq-mp .tq-mt{display:flex;align-items:flex-start;gap:12px;padding:12px 14px 10px}',
    '.tq-mp .tq-mt div{flex:1}.tq-mp .tq-mt b{display:block;font-size:20px;line-height:1.15;letter-spacing:-.01em}.tq-mp .tq-mt span{font-size:14px;line-height:1.3;color:#2f3440}',
    '.tq-mp .tq-x{flex:none;font:700 15px/1 system-ui,Arial,sans-serif;background:#fff;color:' + INK + ';border:2px solid ' + INK + ';border-radius:0;min-height:44px;padding:0 12px;cursor:pointer}',
    '.tq-mp .tq-mm{flex:1;min-height:0;background:#e9ebef;border-top:1px solid ' + INK + ';border-bottom:1px solid ' + INK + ';font-family:system-ui,Arial,sans-serif}',
    '.tq-mp .tq-mm .leaflet-tile-pane{filter:grayscale(1) brightness(1.06) contrast(.9)}',
    '.tq-mp .tq-mm .leaflet-interactive{cursor:pointer}.tq-mp .tq-mm path:focus{outline:none}',
    '.tq-mp .leaflet-bar a{width:44px!important;height:44px!important;line-height:44px!important;border-radius:0!important;font-size:22px;color:' + INK + '}',
    '.tq-mp .tq-mn{position:absolute;transform:translate(-50%,-50%);width:max-content;max-width:104px;text-align:center;font:700 12.5px/1.1 system-ui,Arial,sans-serif;color:#0b3a6f;text-shadow:0 0 3px #fff,0 0 3px #fff,0 0 3px #fff,0 0 5px #fff;pointer-events:none}',
    '.tq-mp .tq-mm.tq-lontano .tq-mn{display:none}',
    '.tq-mp .tq-mb{padding:11px 14px calc(12px + env(safe-area-inset-bottom));min-height:72px;box-sizing:border-box;display:flex;align-items:center;gap:12px;font-size:15px;line-height:1.3}',
    '.tq-mp .tq-mb b{display:block;font-size:19px;line-height:1.15}.tq-mp .tq-mb>span{flex:1;min-width:0}',
    '.tq-mp .tq-ok{flex:none;font:800 16px/1.1 system-ui,Arial,sans-serif;background:' + INK + ';color:#fff;border:0;border-radius:0;min-height:48px;padding:0 18px;cursor:pointer}.tq-mp .tq-ok[hidden]{display:none}',
    '@media(min-width:760px){.tq-mp{inset:4vh 0 auto;margin:0 auto;width:min(920px,92vw);height:92vh}}'
  ].join('\n');
  document.head.appendChild(css);

  /* ---------- scegliere sulla mappa: per chi non sa come si chiama il suo quartiere ----------
     Leaflet e i confini si caricano solo alla prima apertura. Primo tocco: il quartiere si accende e la mappa ci si
     avvicina, così si riconoscono le strade; «Scegli» conferma. dopo(n) riceve il quartiere scelto. */
  var LF = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.';
  var mp = null, mappa = null, forme = {}, scelto = null, dopoScelta = null, attesaL = null;
  function caricaLeaflet() {
    if (window.L && window.L.map) return Promise.resolve();
    if (attesaL) return attesaL;
    attesaL = new Promise(function (si, no) {
      var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = LF + 'css'; document.head.insertBefore(l, css);
      var s = document.createElement('script'); s.src = LF + 'js'; s.onload = function () { si(); };
      s.onerror = function () { attesaL = null; no(new Error('leaflet')); }; document.head.appendChild(s);
    });
    return attesaL;
  }
  function stileForma(id) {
    return id === scelto ? { color: INK, weight: 3, fillColor: '#FFD500', fillOpacity: .5 } : { color: '#1d64a8', weight: 1.5, fillColor: '#1d64a8', fillOpacity: .07 };
  }
  function piede() {
    var n = NIL[scelto], t = mp.querySelector('.tq-mb>span'), ok = mp.querySelector('.tq-ok');
    ok.hidden = !n;
    t.innerHTML = n ? '<b>' + esc(n.nome) + '</b>Municipio ' + n.municipio + (n.residenti != null ? ' · ' + it(n.residenti) + ' residenti' : '')
      : 'Tocca il punto dove abiti: qui compare il nome del quartiere.';
  }
  function accendi(id, avvicina) {
    var prima = scelto; scelto = id;
    if (prima && forme[prima]) forme[prima].setStyle(stileForma(prima));
    var f = forme[id]; if (f) { f.setStyle(stileForma(id)); f.bringToFront(); if (avvicina && mappa.getZoom() < 13) mappa.fitBounds(f.getBounds(), { padding: [30, 30], maxZoom: 15 }); }
    piede();
  }
  function disegnaMappa(gj) {
    var L = window.L, box = mp.querySelector('.tq-mm');
    box.textContent = '';
    mappa = L.map(box, { zoomControl: false, zoomSnap: .5, minZoom: 10 });
    L.control.zoom({ position: 'bottomright', zoomInTitle: 'Avvicina', zoomOutTitle: 'Allontana' }).addTo(mappa);
    mappa.attributionControl.setPrefix(false);
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' }).addTo(mappa);
    var tutti = L.geoJSON(gj, {
      style: function (f) { return stileForma(f.properties.i); },
      onEachFeature: function (f, l) { forme[f.properties.i] = l; l.on('click', function () { accendi(f.properties.i, true); }); }
    }).addTo(mappa);
    function lontano() { box.classList.toggle('tq-lontano', mappa.getZoom() < 13); }
    mappa.on('zoomend', lontano);
    mappa.fitBounds(tutti.getBounds(), { padding: [6, 6] }); lontano();
    gj.features.forEach(function (f) {
      var n = NIL[f.properties.i]; if (!n) return;
      L.marker(forme[n.id].getCenter(), { interactive: false, keyboard: false, icon: L.divIcon({ className: '', iconSize: [0, 0], html: '<span class="tq-mn">' + esc(n.nome) + '</span>' }) }).addTo(mappa);
    });
  }
  function chiudiMappa() { if (mp.close) mp.close(); else mp.removeAttribute('open'); document.documentElement.style.overflow = ''; }
  function apriMappa(parti, dopo) {
    dopoScelta = dopo;
    if (!mp) {
      mp = document.createElement('dialog'); mp.className = 'tq-mp'; mp.setAttribute('aria-label', 'Scegli il quartiere sulla mappa');
      mp.innerHTML = '<div class="tq-mt"><div><b>Dove abiti?</b><span>Tocca la mappa; avvicinati per vedere le strade.</span></div><button type="button" class="tq-x">Chiudi</button></div>' +
        '<div class="tq-mm"></div><div class="tq-mb"><span aria-live="polite"></span><button type="button" class="tq-ok" hidden>Scegli</button></div>';
      document.body.appendChild(mp);
      mp.querySelector('.tq-x').addEventListener('click', chiudiMappa);
      mp.addEventListener('close', function () { document.documentElement.style.overflow = ''; });
      mp.querySelector('.tq-ok').addEventListener('click', function () { var n = NIL[scelto]; if (!n) return; chiudiMappa(); dopoScelta(n); });
    }
    if (mp.showModal) mp.showModal(); else mp.setAttribute('open', '');
    document.documentElement.style.overflow = 'hidden';
    if (mappa) { mappa.invalidateSize(); accendi(parti || null, false); if (parti && forme[parti]) mappa.fitBounds(forme[parti].getBounds(), { padding: [30, 30], maxZoom: 15 }); return; }
    var box = mp.querySelector('.tq-mm'); box.innerHTML = '<p style="padding:14px;margin:0">Carico la mappa…</p>'; piede();
    Promise.all([caricaLeaflet(), carica(), fetch(ROOT + 'quartiere/data/nil.geojson').then(function (r) { if (!r.ok) throw new Error('confini ' + r.status); return r.json(); })])
      .then(function (a) { if (mappa) return; disegnaMappa(a[2]); if (parti) accendi(parti, true); })
      .catch(function () { box.innerHTML = '<p style="padding:14px;margin:0">La mappa non si è caricata: controlla la connessione e riprova, oppure chiudi e scrivi il nome.</p>'; });
  }
  function bottoneMappa(parti, dopo) {
    var b = document.createElement('button'); b.type = 'button'; b.className = 'tq-apri-mappa';
    b.textContent = 'Non sai il nome? Trovalo sulla mappa';
    b.addEventListener('click', function () { apriMappa(parti(), dopo); });
    return b;
  }

  /* ---------- il campo per scegliere (si crea subito: menu.js ci aggancia il menu a tendina) ---------- */
  var nCampo = 0;
  function campo(testo, dove, prima) {
    nCampo++;
    var box = document.createElement('div'); box.className = 'tq-scegli';
    var idI = 'tq-in-' + nCampo, idL = 'tq-dl-' + nCampo;
    box.innerHTML = '<label for="' + idI + '">' + esc(testo) + '</label>' +
      '<input id="' + idI + '" type="search" list="' + idL + '" placeholder="per esempio Isola, Lorenteggio…" autocomplete="off" enterkeyhint="done">' +
      '<datalist id="' + idL + '"></datalist>' +
      '<p class="tq-priv">Resta solo sul tuo telefono: niente cookie, nessun dato inviato.</p>';
    if (prima) dove.insertBefore(box, prima); else dove.appendChild(box);
    var inp = box.querySelector('input'), dl = box.querySelector('datalist');
    box.insertBefore(bottoneMappa(function () { return (leggi() || {}).id; }, function (n) { salva(n); inp.value = ''; aggiornaTutto(true); }), dove.id === 'tq-riga' ? box.firstChild : box.querySelector('.tq-priv'));   // nelle pagine sta sopra: sotto lo coprirebbe l'elenco dei nomi
    carica().then(function () {
      dl.innerHTML = S.nil.slice().sort(function (a, b) { return a.nome.localeCompare(b.nome, 'it'); })
        .map(function (n) { return '<option value="' + esc(n.nome) + '">'; }).join('');
    }).catch(function () { /* niente */ });
    function prova() {
      var n = trova(inp.value); if (!n) return;
      salva(n); inp.value = ''; try { inp.blur(); } catch (e) { /* niente */ }
      aggiornaTutto(true);
    }
    inp.addEventListener('change', prova);
    inp.addEventListener('input', function () { if (S && trova(inp.value) && norm(inp.value) === norm(trova(inp.value).nome)) prova(); });
    return box;
  }

  /* ---------- riga in cima alle pagine ---------- */
  var riga = null, rigaCampo = null;
  function puntoRiga() {
    var main = document.querySelector('main') || document.body, h1 = main.querySelector('h1');
    if (!h1) return null;
    var n = h1.nextElementSibling;
    return (n && n.classList.contains('lead')) ? n : h1;
  }
  function preparaRiga() {
    var dopo = puntoRiga(); if (!dopo) return;
    riga = document.createElement('div'); riga.className = 'tq-riga'; riga.id = 'tq-riga';
    riga.innerHTML = '<div class="tq-corpo"></div>';
    dopo.parentNode.insertBefore(riga, dopo.nextSibling);
    rigaCampo = campo('Il tuo quartiere', riga, null);
    rigaCampo.hidden = true;
  }
  function disegnaRiga() {
    if (!riga) return;
    var s = leggi(), corpo = riga.querySelector('.tq-corpo');
    if (!s) {
      if (noInvito()) { riga.hidden = true; return; }
      riga.hidden = false;
      corpo.innerHTML = '<span>Vuoi vedere questo dato per il tuo quartiere?</span> ' +
        '<button type="button" class="tq-btn" data-tq="apri">Scegli il quartiere</button> · ' +
        '<button type="button" class="tq-btn" data-tq="no">No, grazie</button>';
      return;
    }
    riga.hidden = false;
    if (!S) { corpo.innerHTML = '<span class="tq-k">Nel tuo quartiere</span>' + esc(s.nome) + '…'; return; }
    var n = NIL[s.id]; if (!n) { togli(); disegnaRiga(); return; }
    var o = dato(SLUG, n.id), h = '<span class="tq-k">Nel tuo quartiere · ' + esc(n.nome) + '</span>';
    if (!o.ok) {
      h += '<span>Questa pagina non ha il dato per ' + esc(n.nome) + ': ' + esc(perche(o)) + '.</span>';
      h += '<span class="tq-due"><a href="' + esc(linkScheda(n.id)) + '">Gli altri numeri del quartiere</a>' +
        '<button type="button" class="tq-btn" data-tq="cambia">Cambia quartiere</button></span>';
    } else {
      if (o.ind.tipo === 'rango') h += '<span class="tq-big">' + esc(o.val) + '</span> ' + esc(o.posto) + ' · ' + esc(o.c[3]);
      else h += '<span class="tq-big">' + esc(o.val) + '</span> ' + esc(o.c[3]) + (o.mil ? ' <span style="white-space:nowrap">(' + esc(o.mil) + ')</span>' : '');
      if (o.poco) h += '<br><span>Poco affidabile: ' + esc(o.ind.ftxt || S.flags[o.cell.f] || '') + '</span>';
      else if (o.ind.stima && S.stime[o.ind.stima]) h += '<br><span style="color:#5f6673">' + esc(S.stime[o.ind.stima]) + '.</span>';
      h += '<span class="tq-due">' + striscia(o) + (o.posto && o.ind.tipo !== 'rango' ? '<span>' + esc(o.posto) + '</span>' : '') +
        '<a href="#' + esc(o.c[1]) + '" data-tq="vai">Vedi nella pagina ↓</a>' +
        '<button type="button" class="tq-btn" data-tq="cambia">Cambia</button></span>';
    }
    corpo.innerHTML = h;
  }
  function linkScheda(id) { return (ANTE ? ROOT + 'anteprima/tq-quartiere/' : ROOT + 'quartiere/') + '#nil=' + id; }

  /* «Vedi nella pagina»: scorre alla sezione e, se lì c'è il campo del quartiere, lo compila */
  function vai(ancora) {
    var t = document.getElementById(ancora); if (!t) return;
    t.scrollIntoView({ behavior: 'smooth', block: 'start' });
    try { history.replaceState(null, '', location.pathname + location.search + '#' + ancora); } catch (e) { /* niente */ }
    var s = leggi(); if (!s) return;
    var nome = norm(s.nome), campi = [], el = t.nextElementSibling;
    while (el && el.tagName !== 'H2') {
      if (el.matches && el.matches('input[list],input[data-mid-list]')) campi.push(el);
      if (el.querySelectorAll) Array.prototype.push.apply(campi, el.querySelectorAll('input[list],input[data-mid-list]'));
      el = el.nextElementSibling;
    }
    campi.some(function (inp) {
      var dl = document.getElementById(inp.getAttribute('list') || inp.getAttribute('data-mid-list') || '');
      if (!dl) return false;
      var op = Array.prototype.filter.call(dl.querySelectorAll('option'), function (x) { return norm(x.value || x.textContent) === nome; })[0];
      if (!op) return false;
      inp.value = op.value || op.textContent;
      inp.dispatchEvent(new Event('input', { bubbles: true }));
      inp.dispatchEvent(new Event('change', { bubbles: true }));
      return true;
    });
  }

  /* ---------- home ---------- */
  var tile = null, tileCampo = null, tileGo = null;
  function preparaHome() {
    var a = document.querySelector('a.quartiere');
    if (!a) return;
    tile = document.createElement('div');
    tile.className = 'quartiere tq-home';
    tile.innerHTML = '<div class="tq-corpo" style="display:flex;flex-direction:column;gap:12px"></div>';
    a.parentNode.replaceChild(tile, a);
    tile._vecchio = a;
    tileCampo = campo('Scegli il tuo quartiere una volta: in ogni pagina vedrai i suoi numeri accanto a quelli di Milano.', tile, null);
    tileCampo.hidden = true;
    tileGo = document.createElement('a'); tileGo.className = 'go'; tileGo.style.color = '#fff'; tileGo.hidden = true;
    tileGo.href = ANTE ? ROOT + 'anteprima/tq-quartiere/' : ROOT + 'quartiere/';
    tileGo.textContent = 'Oppure sfoglia le schede degli 88 quartieri →';
    tile.appendChild(tileGo);
    var temi = document.getElementById('temi');
    if (temi) try { new MutationObserver(function () { tessere(); }).observe(temi, { childList: true }); } catch (e) { /* niente */ }
  }
  function disegnaHome() {
    if (!tile) return;
    var s = leggi(), corpo = tile.querySelector('.tq-corpo');
    if (!s) {
      if (tile.parentNode && tile.parentNode.classList) tile.parentNode.classList.remove('tq-con');
      corpo.innerHTML = '<span class="k">Parti da qui</span><span class="t">Il tuo quartiere</span>';
      tileCampo.hidden = false; tileGo.hidden = false;
      tessere(); return;
    }
    tileCampo.hidden = true; tileGo.hidden = true;
    if (!S) { corpo.innerHTML = '<span class="k">Il tuo quartiere</span><span class="t">' + esc(s.nome) + '</span>'; return; }
    var n = NIL[s.id]; if (!n) { togli(); disegnaHome(); return; }
    if (tile.parentNode && tile.parentNode.classList) tile.parentNode.classList.add('tq-con');
    var h = '<span class="k">Il tuo quartiere</span><span class="t">' + esc(n.nome) + '</span>' +
      '<span class="d">' + (n.residenti != null ? it(n.residenti) + ' residenti · ' : '') + 'Municipio ' + n.municipio + '</span>';
    var celle = [], usati = {};
    HOME.some(function (id) {
      var slug = Object.keys(PAG).filter(function (k) { return PAG[k][0] === id; })[0];
      if (!slug || usati[slug]) return false;
      var o = dato(slug, n.id); if (!o.ok || o.poco) return false;
      usati[slug] = 1; celle.push(o); return celle.length >= 4;
    });
    if (celle.length) {
      h += '<span class="tq-cells">' + celle.map(function (o) {
        return '<a class="tq-cell" href="' + esc(ROOT + o.slug + '/#' + o.c[1]) + '"><span class="tq-n">' + esc(o.val) + '</span>' +
          '<span class="tq-e">' + esc(o.c[3]) + '</span>' + striscia(o) +
          '<span class="tq-r"><b>' + esc(o.posto) + '</b>' + (o.posto && o.mil ? ' · ' : '') + esc(o.mil) + '</span></a>';
      }).join('') + '</span>';
    }
    var sal = (S.salienti[String(n.id)] || []).filter(function (x) { var i = IND[x.i]; return i && i[x.verso]; })[0];
    if (sal) h += '<p class="tq-sal">Cosa lo distingue: <b>' + (sal.r === 1 ? '1°' : sal.r + '°') + ' su ' + sal.n + '</b> per ' + esc(IND[sal.i][sal.verso]) + '.</p>';
    h += '<span class="tq-az"><a href="' + esc(linkScheda(n.id)) + '">Tutti i numeri di ' + esc(n.nome) + ' →</a>' +
      '<button type="button" class="tq-btn" data-tq="cambia">Cambia</button><button type="button" class="tq-btn" data-tq="togli">Togli</button></span>' +
      '<p class="tq-priv">La scelta resta solo sul tuo telefono: niente cookie, nessun dato inviato.</p>';
    corpo.innerHTML = h;
    tessere();
  }
  /* il numero del quartiere dentro le tessere della home */
  function tessere() {
    var s = leggi();
    Array.prototype.forEach.call(document.querySelectorAll('a.tessera'), function (a) {
      var vecchio = a.querySelector('.tq-t'); if (vecchio) vecchio.remove();
      if (!s || !S || !NIL[s.id]) return;
      var slug = (a.getAttribute('href') || '').replace(/^(\.\.?\/)+/, '').split('/')[0];
      if (!PAG[slug]) return;
      var o = dato(slug, s.id); if (!o.ok) return;
      var sp = document.createElement('span'); sp.className = 'tq-t';
      sp.innerHTML = '<i></i><span>' + esc(NIL[s.id].nome) + ': <b>' + esc(o.val) + '</b> ' + esc(o.ind.tipo === 'rango' ? o.posto.split(' · ')[0] + ' tra i quartieri che cambiano' : o.c[3]) + (o.poco ? ' (poco affidabile)' : '') + '</span>';
      var desc = a.querySelector('.desc'); a.insertBefore(sp, desc || null);
    });
  }

  /* ---------- pagina quartiere: la scheda in N numeri ---------- */
  var scheda = null, idPagina = null;
  function idDaHash() { var m = location.hash.match(/nil=(\d+)/); return m ? parseInt(m[1], 10) : null; }
  function preparaScheda() {
    var s = leggi();
    if (s && !idDaHash()) { try { history.replaceState(null, '', location.pathname + location.search + '#nil=' + s.id); } catch (e) { /* niente */ } }
    var cerca = document.getElementById('cerca'), riq = cerca && cerca.closest('.ctl');
    if (riq) riq.parentNode.insertBefore(bottoneMappa(function () { return idDaHash(); }, function (n) { location.hash = 'nil=' + n.id; }), riq.nextSibling);
    var hl = document.getElementById('hl'); if (!hl) return;
    var dopo = hl.nextElementSibling && hl.nextElementSibling.classList.contains('src') ? hl.nextElementSibling : hl;
    scheda = document.createElement('section'); scheda.id = 'tq-scheda-box';
    dopo.parentNode.insertBefore(scheda, dopo.nextSibling);
    var who = document.getElementById('who');
    if (who) try { new MutationObserver(function () { disegnaScheda(); }).observe(who, { childList: true }); } catch (e) { /* niente */ }
    window.addEventListener('hashchange', disegnaScheda);
  }
  function disegnaScheda() {
    if (!scheda || !S) return;
    var id = idDaHash() || (leggi() || {}).id; var n = NIL[id]; if (!n) { scheda.innerHTML = ''; return; }
    idPagina = n.id;
    var carte = [], senza = [];
    Object.keys(PAG).forEach(function (slug) {
      var o = dato(slug, n.id);
      if (!o.ok) { senza.push(PAG[slug][2] + ' (' + perche(o) + ')'); return; }
      carte.push(o);
    });
    var h = '<h2 id="tq-scheda">' + esc(n.nome) + ' in ' + carte.length + ' numeri</h2>' +
      '<p class="sub" style="margin:.2em 0">Un numero per ogni pagina del sito che ha un dato per quartiere. Tocca un riquadro per aprire la pagina.</p>' +
      '<div class="tq-leg"><span><i style="width:11px;height:11px;border-radius:50%;background:' + INK + '"></i>' + esc(n.nome) + '</span>' +
      '<span><i style="width:3px;height:13px;background:' + RED + '"></i>Milano</span><span>la riga va dal quartiere più basso al più alto</span></div>';
    h += '<div class="tq-gr">' + carte.map(function (o) {
      var r = o.ind.tipo === 'rango' ? o.posto : (o.posto ? '<b>' + esc(o.posto) + '</b>' : '') + (o.posto && o.mil ? ' · ' : '') + '<span>' + esc(o.mil) + '</span>';
      return '<a class="tq-c" style="--k:' + (COL[o.ind.tema] || INK) + '" href="' + esc(ROOT + o.slug + '/#' + o.c[1]) + '">' +
        '<span class="tq-pg">' + esc(o.c[2]) + '</span><span class="tq-n">' + esc(o.val) + '</span><span class="tq-e">' + esc(o.c[3]) + '</span>' +
        striscia(o) + '<span class="tq-r">' + (o.ind.tipo === 'rango' ? esc(r) : r) + '</span>' +
        (o.poco ? '<span class="tq-f">' + (o.cell.f === 'stazione' ? 'misura di una sola stazione' : 'poco affidabile: pochi residenti') + '</span>' : '') + '</a>';
    }).join('') + '</div>';
    if (senza.length) h += '<p class="tq-senza"><b>Senza dato per ' + esc(n.nome) + ':</b> ' + esc(senza.join('; ')) + '.</p>';
    var s = leggi();
    if (s && s.id === n.id) {
      h += '<div class="tq-mio"><b>È il tuo quartiere.</b> Lo vedi in cima a ogni pagina che ha un dato per quartiere. ' +
        '<button type="button" class="tq-btn" data-tq="togli">Togli</button><p class="tq-priv">Resta solo sul tuo telefono: niente cookie, nessun dato inviato.</p></div>';
    } else {
      h += '<div class="tq-mio">' + (s ? 'Il tuo quartiere ora è <b>' + esc(s.nome) + '</b>.' : 'Abiti qui?') +
        '<br><button type="button" class="tq-salva" data-tq="salva">Salva ' + esc(n.nome) + ' come il mio quartiere</button>' +
        '<p class="tq-priv">Le pagine del sito ti mostreranno i suoi numeri accanto a quelli di Milano. Resta solo sul tuo telefono: niente cookie, nessun dato inviato.</p></div>';
    }
    scheda.innerHTML = h;
  }

  /* ---------- tocchi ---------- */
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-tq]'); if (!b) return;
    var az = b.getAttribute('data-tq');
    if (az === 'vai') { e.preventDefault(); e.stopPropagation(); vai(b.getAttribute('href').slice(1)); return; }
    if (az === 'apri' || az === 'cambia') {
      var box = (tile && tile.contains(b)) ? tileCampo : rigaCampo;
      if (box) { box.hidden = false; var i = box.querySelector('input'); if (i) try { i.focus(); } catch (x) { /* niente */ } }
      return;
    }
    if (az === 'no') { setNoInvito(); aggiornaTutto(false); return; }
    if (az === 'togli') { togli(); aggiornaTutto(false); return; }
    if (az === 'salva' && idPagina && NIL[idPagina]) { salva(NIL[idPagina]); aggiornaTutto(false); }
  }, true);
  window.addEventListener('storage', function (e) { if (e.key === KEY || e.key === KEY_NO) aggiornaTutto(false); });

  function aggiornaTutto(scelto) {
    if (rigaCampo && leggi()) rigaCampo.hidden = true;
    disegnaRiga(); disegnaHome(); disegnaScheda();
    if (scelto && QPAGE) { var s = leggi(); if (s) location.hash = 'nil=' + s.id; }
  }

  /* ---------- avvio ---------- */
  if (HOMEP) preparaHome();
  if (CONF) preparaRiga();
  if (QPAGE) preparaScheda();
  aggiornaTutto(false);
  if (leggi() || HOMEP || QPAGE || (CONF && !noInvito())) carica().then(function () { aggiornaTutto(false); }).catch(function () {
    if (riga) riga.hidden = true;                                     // senza dati: la pagina resta com'era
    if (tile && tile._vecchio) { tile.parentNode.replaceChild(tile._vecchio, tile); tile = null; }
  });
})();
