# Una schermata per ogni grafico a 375 px (e a 1000 con --1000), in bozze-grafici/natura-v2/screenshot/
import sys, os
from playwright.sync_api import sync_playwright
W = 1000 if '--1000' in sys.argv else 375
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'bozze-grafici', 'natura-v2', 'screenshot'); os.makedirs(OUT, exist_ok=True)
SEL = ['hl', 'ch-anni', 'ch-persone', 'ch-gruppi', 'ch-campioni', 'ch-cal', 'ch-mappa', 'ch-sforzo', 'ch-alieni', 'ris-sp', 'fig-sp', 'ris']
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    pg = b.new_page(viewport={'width': W, 'height': 900})
    pg.goto('http://localhost:8812/anteprima/natura/', wait_until='networkidle'); pg.wait_for_timeout(1500)
    for s in SEL:
        el = pg.query_selector('#' + s)
        if not el: print('manca', s); continue
        # includo titolo e testi: salgo al contenitore .fig se c'e'
        h = pg.evaluate("(id)=>{const e=document.getElementById(id);const f=e.closest('.fig');return f?f.id||'':''}", s)
        tgt = el.evaluate_handle("e=>e.closest('.fig')||e")
        tgt.as_element().screenshot(path=os.path.join(OUT, '%s_%d.png' % (s, W)))
    b.close()
print('fatto')
