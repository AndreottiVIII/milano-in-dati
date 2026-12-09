"""Prove di interazione: scelta del comune, scelta del settore, riquadro al tocco. Schermate in screenshot/."""
import os
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'bozze-grafici', 'grandi-aziende-v2', 'screenshot')
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    pg = b.new_page(viewport={'width': 375, 'height': 812})
    err = []
    pg.on('console', lambda m: err.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8803/anteprima/grandi-aziende/', wait_until='networkidle'); pg.wait_for_timeout(800)
    pg.fill('#q-com', 'Assago'); pg.dispatch_event('#q-com', 'input'); pg.wait_for_timeout(300)
    f = pg.query_selector_all('.fig')[9]
    f.scroll_into_view_if_needed(); f.screenshot(path=os.path.join(OUT, '375_prova_comune.png'))
    print(pg.inner_text('#ris-com'))
    pg.select_option('#sel-sett', '78'); pg.wait_for_timeout(300)
    f = pg.query_selector_all('.fig')[5]; f.scroll_into_view_if_needed(); f.screenshot(path=os.path.join(OUT, '375_prova_settore.png'))
    print(pg.inner_text('#ris-sett'))
    # tocco su un comune della mappa
    pg.evaluate("document.querySelector('#ch-mappa path[data-k=\"015192\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"); pg.wait_for_timeout(300)
    print(pg.input_value('#q-com'), '|', pg.inner_text('#ris-com')[:80])
    # riquadro al tocco
    box = pg.query_selector('#ch-quote rect').bounding_box()
    pg.mouse.click(box['x'] + 10, box['y'] + 10); pg.wait_for_timeout(200)
    print('tip', pg.evaluate("document.getElementById('tip').style.display"), pg.inner_text('#tip')[:100])
    print('errori', err)
    # a 1000 px, mappa
    pg2 = b.new_page(viewport={'width': 1000, 'height': 900})
    pg2.goto('http://localhost:8803/anteprima/grandi-aziende/', wait_until='networkidle'); pg2.wait_for_timeout(800)
    b.close()
