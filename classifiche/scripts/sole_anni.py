"""Il Sole 24 Ore, Qualita' della vita: apre la pagina di Milano e, anno per anno, sceglie l'anno nel menu
e legge 'N° SU M PROVINCE'. Scrive raw/sole_anni.json. Una pagina sola, un clic ogni ~2 secondi."""
import sys, os, time, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scarica import UA, R
from playwright.sync_api import sync_playwright
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(user_agent=UA, viewport={'width': 1300, 'height': 2000})
    pg.goto('https://lab24.ilsole24ore.com/qualita-della-vita/milano', wait_until='domcontentloaded', timeout=90000); time.sleep(6)
    def leggi():
        t = pg.inner_text('body')
        m = re.search(r'(\d+)°\s*\n\s*SU\s+(\d+)\s+PROVINCE', t)
        a = re.search(r'Qualit[aà] della vita (\d{4})', t)
        return (a.group(1) if a else None, m.group(1) if m else None, m.group(2) if m else None)
    print('iniziale', leggi())
    sel = pg.query_selector('.custom-select-anno')
    anni = [e.inner_text().strip() for e in pg.query_selector_all('.custom-select-anno .items > div')] if sel else []
    print('anni nel menu:', anni[:5], len(anni))
    for y in anni:
        try:
            pg.click('.custom-select-anno .selected'); time.sleep(0.5)
            pg.click('.custom-select-anno .items > div:text-is("%s")' % y); time.sleep(2)
            r = leggi(); out[y] = r; print(y, r)
        except Exception as e:
            print(y, 'errore', str(e)[:80])
    b.close()
json.dump(out, open(os.path.join(R, 'sole_anni.json'), 'w'), indent=1)
