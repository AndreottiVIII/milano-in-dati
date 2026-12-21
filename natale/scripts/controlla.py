"""Controllo dell'anteprima Natale a 375 e 1280 px: errori in console, sbordamenti, SVG vuoti, testo sotto 12 px;
salva i PNG. Uso: python -I -X utf8 natale/scripts/controlla.py <cartella_png> [anno_da_scegliere]"""
import sys, os
from playwright.sync_api import sync_playwright
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
anno = sys.argv[2] if len(sys.argv) > 2 else None
URL = 'http://127.0.0.1:8825/anteprima/natale/'
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (375, 1280):
        pg = b.new_page(viewport={'width': w, 'height': 900}, device_scale_factor=2 if w == 375 else 1)
        err = []
        pg.on('console', lambda m: err.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto(URL, wait_until='networkidle')
        pg.wait_for_timeout(800)
        if anno:
            pg.fill('#a-in', anno); pg.dispatch_event('#a-in', 'change'); pg.wait_for_timeout(300)
        r = pg.evaluate("""() => {
          const de = document.documentElement;
          const sb = de.scrollWidth - de.clientWidth;
          const vuoti = [...document.querySelectorAll('svg[id^=g-]')].filter(s => s.querySelectorAll('circle,line,rect,path').length < 5).map(s => s.id);
          const sotto = [...document.querySelectorAll('svg text')].filter(t => { const r = t.getBoundingClientRect(); return r.height > 0 && parseFloat(getComputedStyle(t).fontSize) * (t.ownerSVGElement.getBoundingClientRect().width / t.ownerSVGElement.viewBox.baseVal.width) < 11.5 }).length;
          const fuori = [...document.querySelectorAll('main *')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.right > de.clientWidth + 1 && !e.closest('.tabs') }).map(e => e.tagName + '#' + e.id + '.' + e.className).slice(0, 5);
          return {sb, vuoti, sotto, fuori, hl: document.querySelectorAll('#hl a').length, tit: [...document.querySelectorAll('.fig h3')].map(h => h.textContent)};
        }""")
        print(w, 'px  errori:', err, ' sbordo:', r['sb'], ' svg vuoti:', r['vuoti'], ' testi <12px:', r['sotto'], ' elementi fuori:', r['fuori'], ' numeri:', r['hl'])
        for t in r['tit']:
            print('   titolo:', t)
        pg.screenshot(path=os.path.join(out, 'natale_%d.png' % w), full_page=True)
        if w == 375:
            for i, f in enumerate(pg.query_selector_all('.fig')):
                f.screenshot(path=os.path.join(out, 'fig%d_375.png' % (i + 1)))
        pg.close()
    b.close()
