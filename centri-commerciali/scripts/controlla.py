"""Controllo dell'anteprima «cintura dei centri commerciali» a 375 e 1280 px: errori in console, sbordamenti,
SVG vuoti, testi sotto 12 px (HTML e SVG), etichette SVG che si accavallano o escono, tocco sui grafici,
tabelle, numeri cliccabili. Salva centri_375.png e centri_1280.png nella cartella data, e le figure in <appoggio>.
Uso (con un server su docs/): python -I -X utf8 centri-commerciali/scripts/controlla.py <cartella_png> <appoggio> [porta]"""
import sys, os
from playwright.sync_api import sync_playwright
out, app = sys.argv[1], sys.argv[2]
porta = sys.argv[3] if len(sys.argv) > 3 else '8836'
os.makedirs(out, exist_ok=True); os.makedirs(app, exist_ok=True)
URL = 'http://127.0.0.1:%s/anteprima/centri-commerciali/' % porta
JS = """() => {
  const de = document.documentElement;
  const svg = [...document.querySelectorAll('svg[id^=g-]')];
  const vuoti = svg.filter(s => s.querySelectorAll('circle,line,rect,path').length < 4).map(s => s.id);
  if (svg.length != 5) vuoti.push('attesi 5 svg, trovati ' + svg.length);
  const picc = [];
  svg.forEach(s => { const k = s.getBoundingClientRect().width / s.viewBox.baseVal.width;
    s.querySelectorAll('text').forEach(t => { const px = parseFloat(getComputedStyle(t).fontSize) * k; if (px < 11.9) picc.push(s.id + ':' + t.textContent + ' ' + px.toFixed(1)); }); });
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { const e = n.parentElement; if (!n.textContent.trim() || e.closest('svg,script,style,#mid-menu,.statico') || !e.getClientRects().length) continue;
    const px = parseFloat(getComputedStyle(e).fontSize); if (px < 11.9 && picc.length < 40) picc.push('html:' + e.tagName + ' ' + n.textContent.trim().slice(0, 30) + ' ' + px); }
  const sovr = [], esce = [];
  svg.forEach(s => { const R = s.getBoundingClientRect(); const T = [...s.querySelectorAll('text')].map(t => [t.textContent, t.getBoundingClientRect()]);
    T.forEach(([a, r], i) => { if (r.left < R.left - 1 || r.right > R.right + 1) esce.push(s.id + ':' + a);
      T.slice(i + 1).forEach(([b, q]) => { const x = Math.min(r.right, q.right) - Math.max(r.left, q.left), y = Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top);
        if (x > 1.5 && y > 3) sovr.push(s.id + ': ' + a + ' / ' + b); }); }); });
  const fuori = [...document.querySelectorAll('main *')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.right > de.clientWidth + 1 && !e.closest('.tabs,svg') }).map(e => e.tagName + '#' + e.id + '.' + e.className).slice(0, 5);
  const link = [...document.querySelectorAll('#hl a')].map(a => a.getAttribute('href'));
  return {sb: de.scrollWidth - de.clientWidth, vuoti, picc, sovr, esce, fuori, link, rotti: link.filter(h => !document.querySelector(h)),
    numeri: [...document.querySelectorAll('#hl .n')].map(e => e.textContent), tit: [...document.querySelectorAll('.fig h3')].map(h => h.textContent),
    note: [...document.querySelectorAll('.nota')].map(h => h.textContent), chiave: document.querySelector('#k-mappa').innerText, cinque: document.querySelectorAll('#l-cinque li').length};
}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (375, 1280):
        ctx = b.new_context(viewport={'width': w, 'height': 812 if w == 375 else 900}, device_scale_factor=2 if w == 375 else 1, has_touch=w == 375, is_mobile=w == 375)
        pg = ctx.new_page(); err = []
        pg.on('console', lambda m: err.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.on('requestfailed', lambda r: err.append('richiesta fallita ' + r.url))
        pg.on('response', lambda r: err.append('%d %s' % (r.status, r.url)) if r.status >= 400 else None)
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(900)
        r = pg.evaluate(JS)
        print('=== %d px' % w)
        print('errori:', err, '| sbordo:', r['sb'], '| svg vuoti:', r['vuoti'], '| fuori:', r['fuori'])
        print('testi < 12 px:', r['picc']); print('etichette accavallate:', r['sovr']); print('etichette che escono:', r['esce'])
        print('numeri:', r['numeri'], r['link'], 'link rotti:', r['rotti'], '| schede:', r['cinque'])
        if w == 375:
            for t in r['tit']: print('  titolo:', t)
            for t in r['note']: print('  nota:', t)
            print('  chiave mappa:', r['chiave'].replace('\n', ' · '))
        pg.screenshot(path=os.path.join(out, 'centri_%d.png' % w), full_page=True, scale='css')
        for i, f in enumerate(pg.query_selector_all('.fig')):
            f.screenshot(path=os.path.join(app, 'fig%d_%d.png' % (i + 1, w)))
        pg.query_selector('#hl').screenshot(path=os.path.join(app, 'numeri_%d.png' % w))
        # tocco: un punto per grafico
        def tocca(sel, fx, fy, nome):
            el = pg.query_selector(sel); el.evaluate("(e, f) => window.scrollBy({top: e.getBoundingClientRect().top + e.getBoundingClientRect().height * f - innerHeight / 2, behavior: 'instant'})", fy); pg.wait_for_timeout(120); bb = el.bounding_box()
            x, y = bb['x'] + bb['width'] * fx, bb['y'] + bb['height'] * fy
            (pg.touchscreen.tap if w == 375 else pg.mouse.click)(x, y); pg.wait_for_timeout(150)
            t = pg.evaluate("() => { const t = document.querySelector('.tip'); if (getComputedStyle(t).display === 'none') return null; const r = t.getBoundingClientRect(); return [t.innerText.replace(/\\n/g, ' | '), r.left >= 0 && r.right <= document.documentElement.clientWidth] }")
            print('  tocco %-7s %s' % (nome, t))
            if nome == 'mappa' and w == 375: pg.screenshot(path=os.path.join(app, 'tocco_%d.png' % w))
        westfield = pg.evaluate("() => { const s = document.querySelector('#g-mappa'), c = [...s.querySelectorAll('circle[fill=\"#FFD500\"]')], W = s.viewBox.baseVal.width; const q = c.reduce((a, b) => +b.getAttribute('cx') > +a.getAttribute('cx') ? b : a); return [q.getAttribute('cx') / W, q.getAttribute('cy') / W] }")
        tocca('#g-mappa', westfield[0], westfield[1], 'mappa')
        tocca('#g-fasce', 0.32, 0.6, 'fasce'); tocca('#g-venti', 0.3, 0.075, 'venti'); tocca('#g-serie', 0.6, 0.4, 'serie'); tocca('#g-quadro', 0.3, 0.2, 'quadro'); tocca('#g-quadro', 0.8, 0.93, 'quadro4')
        pg.evaluate("() => document.querySelectorAll('details').forEach(d => d.open = true)"); pg.wait_for_timeout(300)
        t = pg.evaluate("() => ({sb: document.documentElement.scrollWidth - document.documentElement.clientWidth, righe: [...document.querySelectorAll('details.tab table')].map(t => t.rows.length - 1), larghe: [...document.querySelectorAll('details.tab .tabs')].filter(x => x.scrollWidth > x.clientWidth + 1).length})")
        print('  tutto aperto: sbordo', t['sb'], '| righe delle tabelle', t['righe'], '| tabelle che scorrono di lato', t['larghe'])
        pg.query_selector('#tab-mappa').screenshot(path=os.path.join(app, 'tabella_%d.png' % w)) if w == 375 else None
        pg.query_selector('.fondo').screenshot(path=os.path.join(app, 'fondo_%d.png' % w))
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(500)
        pg.click('#hl a >> nth=2'); pg.wait_for_timeout(900)
        print('  clic sul terzo numero: titolo a', round(pg.evaluate("() => document.querySelector('#t-cinque').getBoundingClientRect().top")), 'px dal bordo alto')
        ctx.close()
    b.close()
