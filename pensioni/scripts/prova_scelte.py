"""Prova le scelte della pagina (menu a tendina, campo provincia, tocco sulla mappa) e fa le schermate. Uso: prova_scelte.py <url> <cartella> """
import sys, os
from playwright.sync_api import sync_playwright
url, outd = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    pg = b.new_page(viewport={'width': 375, 'height': 900})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(url, wait_until='networkidle'); pg.wait_for_timeout(500)
    pg.select_option('#sel-pir', 'ITF33'); pg.wait_for_timeout(400)
    pg.locator('main .fig').nth(0).screenshot(path=os.path.join(outd, 'scelta_pir_napoli.png'))
    pg.fill('#cerca', 'Napoli'); pg.wait_for_timeout(400)
    print('card:', pg.inner_text('#ris-prov')[:200].replace('\n', ' | '))
    pg.locator('#ch-mappa').scroll_into_view_if_needed()
    # tocco su una provincia
    pg.locator('#ch-mappa path[data-id="ITE43"]').first.click(); pg.wait_for_timeout(400)
    print('dopo tocco:', pg.inner_text('#ris-prov')[:80].replace('\n', ' | '), '| campo:', pg.input_value('#cerca'))
    pg.locator('main .fig').nth(5).screenshot(path=os.path.join(outd, 'scelta_mappa_roma.png'))
    pg.fill('#cerca', 'Sud Sardegna'); pg.wait_for_timeout(300)
    print('sud sardegna:', pg.inner_text('#ris-prov')[:200].replace('\n', ' | '))
    print('errori:', errs)
    b.close()
