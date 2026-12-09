"""Controlla la pagina in anteprima con Edge: errori, scorrimento laterale, testi piccoli, scorrimenti dei numeri; scatta una schermata per grafico.
Uso: python -I -X utf8 controlla.py <url> <cartella_schermate> <larghezza>"""
import sys, os, json
from playwright.sync_api import sync_playwright
url, outd, w = sys.argv[1], sys.argv[2], int(sys.argv[3])
os.makedirs(outd, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    pg = b.new_page(viewport={'width': w, 'height': 900}, device_scale_factor=1)
    errs = []
    pg.on('console', lambda m: errs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(url, wait_until='networkidle')
    pg.wait_for_timeout(800)
    r = pg.evaluate("""() => {
      const out = {};
      out.scrollW = document.documentElement.scrollWidth; out.clientW = document.documentElement.clientWidth;
      const small = [];
      document.querySelectorAll('main *').forEach(el => {
        if (!el.childNodes.length) return;
        const has = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
        if (!has) return;
        const cs = getComputedStyle(el); let fs = parseFloat(cs.fontSize);
        const r = el.getBoundingClientRect();
        if (r.width === 0 || r.height === 0) return;
        if (el.closest('svg')) { const sc = el.getBoundingClientRect(); }
        if (fs < 12) small.push(el.tagName + ' ' + fs + ' ' + el.textContent.trim().slice(0, 40));
      });
      out.small = small.slice(0, 15);
      // overlap tra etichette dentro ogni svg
      const ov = [];
      document.querySelectorAll('.ch svg').forEach((svg, si) => {
        const ts = [...svg.querySelectorAll('text')].map(t => ({t: t.textContent, r: t.getBoundingClientRect()})).filter(x => x.r.width > 0);
        for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) {
          const a = ts[i].r, c = ts[j].r;
          const ix = Math.min(a.right, c.right) - Math.max(a.left, c.left), iy = Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top);
          if (ix > 2 && iy > 3) ov.push(svg.parentElement.id + ': "' + ts[i].t + '" x "' + ts[j].t + '"');
        }
      });
      out.overlap = ov.slice(0, 30);
      out.svgFuori = [...document.querySelectorAll('.ch svg')].filter(s => s.getBoundingClientRect().right > document.documentElement.clientWidth + 1).map(s => s.parentElement.id);
      return out;
    }""")
    print('larghezza', w, json.dumps(r, ensure_ascii=False, indent=1))
    print('console:', errs)
    # numeri cliccabili
    n = pg.locator('#hl a').count()
    for i in range(n):
        pg.goto(url, wait_until='networkidle'); pg.wait_for_timeout(300)
        href = pg.locator('#hl a').nth(i).get_attribute('href')
        pg.locator('#hl a').nth(i).click(); pg.wait_for_timeout(2500)
        top = pg.evaluate("(id) => { const e = document.getElementById(id); return e ? Math.round(e.getBoundingClientRect().top) : null }", href[1:])
        print('numero', i + 1, href, 'top', top)
    pg.goto(url, wait_until='networkidle'); pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(outd, 'a_alto_%d.png' % w), full_page=False)
    for i, el in enumerate(pg.locator('main .fig').all()):
        el.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
        el.screenshot(path=os.path.join(outd, 'g%d_%d.png' % (i + 1, w)))
    b.close()
