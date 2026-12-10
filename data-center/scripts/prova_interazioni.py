"""Prova il cursore, il menu dei comuni e il riquadro al tocco. Uso: python -I -X utf8 <percorso>/prova_interazioni.py <radice> <porta>"""
import os, sys
from playwright.sync_api import sync_playwright
R = os.path.abspath(sys.argv[1]); porta = sys.argv[2]
OUT = os.path.join(R, 'bozze-grafici', 'data-center-v2', 'screenshot')
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    pg = b.new_page(viewport={'width': 375, 'height': 900}, has_touch=True)
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://localhost:%s/anteprima/data-center/' % porta, wait_until='networkidle'); pg.wait_for_timeout(1200)
    pg.add_style_tag(content='#mid-menu,header,nav{display:none !important}')
    pg.fill('#sl-carico', '50'); pg.dispatch_event('#sl-carico', 'input'); pg.wait_for_timeout(300)
    print(pg.inner_text('#ris-corr')[:200])
    pg.query_selector('#ch-corrente >> xpath=..').screenshot(path=os.path.join(OUT, '375_corrente_50.png'))
    pg.select_option('#sel-com', label=[o for o in pg.eval_on_selector_all('#sel-com option', 'els=>els.map(e=>e.textContent)') if o.startswith('Settimo')][0])
    pg.wait_for_timeout(300)
    print(pg.inner_text('#ris-com')[:300])
    pg.query_selector('#ch-mappa >> xpath=..').screenshot(path=os.path.join(OUT, '375_mappa_settimo.png'))
    # tocco su un pallino
    c = pg.query_selector('#ch-mappa circle'); c.scroll_into_view_if_needed(); c.tap()
    pg.wait_for_timeout(300)
    print('tip:', pg.inner_text('#tip'), pg.evaluate("document.getElementById('tip').style.display"))
    print('errori', errs)
    b.close()
