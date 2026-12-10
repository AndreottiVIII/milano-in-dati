# Prova le parti da toccare: scrivere una specie, scrivere un quartiere, toccare un quartiere sulla mappa, cliccare i numeri in alto.
import os
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'bozze-grafici', 'natura-v2', 'screenshot')
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    pg = b.new_page(viewport={'width': 375, 'height': 900})
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://localhost:8812/anteprima/natura/', wait_until='networkidle'); pg.wait_for_timeout(1200)
    # numeri in alto
    for i, a in enumerate(pg.query_selector_all('#hl a')):
        href = a.get_attribute('href'); a.click(); pg.wait_for_timeout(900)
        y = pg.evaluate("(h)=>Math.round(document.querySelector(h).getBoundingClientRect().top)", href)
        print('numero', i + 1, href, 'top dopo il clic:', y)
    pg.evaluate("window.scrollTo(0,0)")
    # specie
    pg.fill('#q-sp', 'Rondine'); pg.dispatch_event('#q-sp', 'change'); pg.wait_for_timeout(400)
    print('SPECIE:', pg.inner_text('#ris-sp').replace('\n', ' | '))
    pg.fill('#q-sp', 'parrocchetto'); pg.dispatch_event('#q-sp', 'change'); pg.wait_for_timeout(400)
    print('SPECIE:', pg.inner_text('#ris-sp').replace('\n', ' | '))
    pg.fill('#q-sp', 'xyz'); pg.dispatch_event('#q-sp', 'change'); pg.wait_for_timeout(300)
    print('SPECIE:', pg.inner_text('#ris-sp').replace('\n', ' | '))
    pg.fill('#q-sp', 'Parrocchetto dal collare'); pg.dispatch_event('#q-sp', 'input'); pg.wait_for_timeout(300)
    pg.query_selector('#ris-sp').scroll_into_view_if_needed()
    pg.query_selector('#ris-sp').evaluate("e=>e.closest('body').scrollTo(0,0)")
    # quartiere
    pg.fill('#q', 'Isola'); pg.dispatch_event('#q', 'change'); pg.wait_for_timeout(400)
    print('QUARTIERE:', pg.inner_text('#ris').replace('\n', ' | '))
    pg.fill('#q', 'Lodi'); pg.dispatch_event('#q', 'change'); pg.wait_for_timeout(400)
    print('QUARTIERE:', pg.inner_text('#ris').replace('\n', ' | '))
    # tocco sulla mappa
    pg.evaluate("document.querySelector('#ch-mappa [data-n]').scrollIntoView()")
    pg.click('#ch-mappa [data-n="10"]', force=True); pg.wait_for_timeout(500)
    print('DOPO TOCCO MAPPA, campo:', pg.input_value('#q'), '|', pg.inner_text('#ris')[:80].replace('\n', ' | '))
    pg.query_selector('#ris').screenshot(path=os.path.join(OUT, 'ris_scelto_375.png'))
    pg.query_selector('#fig-sp').screenshot(path=os.path.join(OUT, 'fig-sp_parrocchetto_375.png'))
    print('errori:', errs)
    b.close()
