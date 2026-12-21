"""Secondo giro della pagina Temperature (21/12/2026): dopo fai2_temperature.py, legge l'anteprima gia' disegnata (server locale, porta come argomento)
e scrive due file accanto a questo programma:
  - statico_risposte_temperature.json: le cinque risposte in breve (HTML) e il titolo del grafico degli inverni, cosi' stanno scritti nell'HTML
    (li legge anche chi non ha JavaScript; la pagina li rifa' uguali);
  - riserva2_temperature.txt: lo spazio da tenere libero per i blocchi che si riempiono dopo (nessuno scatto a pagina aperta).
Poi si rilancia fai2_temperature.py. Uso: python -I -X utf8 statico_riserva_temperature.py [porta]   (predefinita 8824)"""
import os, sys, json
from playwright.sync_api import sync_playwright
QUI = os.path.dirname(os.path.abspath(__file__))
PORTA = sys.argv[1] if len(sys.argv) > 1 else '8824'
URL = 'http://127.0.0.1:%s/anteprima/fc-temperature/' % PORTA
MIS = """() => { const h = id => { const e = document.getElementById(id); return e ? Math.round(e.getBoundingClientRect().height) : 0; };
  return {dom: document.getElementById('dom').innerHTML, tinv: document.getElementById('t-inverni').textContent,
          h: {ieri_num: h('ieri-num'), ch_ieri: h('ch-ieri'), nt_ieri: h('nt-ieri'), src_ieri: h('src-ieri'), t_inv: h('t-inverni'), ch_inv: h('ch-inverni'), lg_inv: h('lg-inverni'), nt_inv: h('nt-inverni')}}; }"""
out, mis = {}, {}
with sync_playwright() as p:
    try: b = p.chromium.launch(channel='msedge')
    except Exception: b = p.chromium.launch()
    for w in (375, 1280):
        pg = b.new_page(viewport={'width': w, 'height': 900})
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(1200)
        r = pg.evaluate(MIS); mis[w] = r['h']
        if w == 1280: out = {'dom': r['dom'], 't_inverni': r['tinv']}
        pg.close()
    b.close()
json.dump(out, open(os.path.join(QUI, 'statico_risposte_temperature.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def regole(h):
    return ('.js #ieri-num:not(:has(.tri)){min-height:%dpx}#ch-ieri:empty{min-height:%dpx}#nt-ieri:empty{min-height:%dpx}#src-ieri:empty{min-height:%dpx}'
            '#t-inverni:empty{min-height:%dpx}#ch-inverni:empty{min-height:%dpx}#nt-inverni:empty{min-height:%dpx}#lg-inverni:empty{min-height:%dpx}'
            % (h['ieri_num'], h['ch_ieri'], h['nt_ieri'], h['src_ieri'], h['t_inv'], h['ch_inv'], h['nt_inv'], h['lg_inv']))
txt = '@media (max-width:599px){%s}@media (min-width:600px){%s}' % (regole(mis[375]), regole(mis[1280]))
open(os.path.join(QUI, 'riserva2_temperature.txt'), 'w', encoding='utf-8').write(txt)
print(txt)
