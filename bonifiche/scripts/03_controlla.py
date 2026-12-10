"""Controlla l'anteprima a 375 e 1000 px: errori in console, scorrimento laterale, testi sotto 12 px,
etichette sovrapposte, numeri cliccabili; scatta una schermata per grafico.
Uso: python -I -X utf8 bonifiche/scripts/03_controlla.py [porta]"""
import sys, os
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PORT = sys.argv[1] if len(sys.argv) > 1 else '8813'
URL = 'http://localhost:%s/anteprima/bonifiche/' % PORT
OUT = os.path.join(R, 'bozze-grafici', 'bonifiche-v2', 'screenshot'); os.makedirs(OUT, exist_ok=True)
JS_PICCOLI = """() => { const r=[]; document.querySelectorAll('main *').forEach(e=>{ if(!e.childNodes.length) return;
  const has=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()); if(!has) return;
  const cs=getComputedStyle(e); const fs=parseFloat(cs.fontSize); const rc=e.getBoundingClientRect();
  if(fs<12 && rc.width>0 && cs.visibility!=='hidden' && cs.display!=='none') r.push(e.tagName+':'+fs+':'+e.textContent.trim().slice(0,40)); }); return r; }"""
JS_SOVRAPP = """() => { const out=[]; document.querySelectorAll('.ch svg').forEach((svg,k)=>{ const T=[...svg.querySelectorAll('text')].filter(t=>t.textContent.trim()).map(t=>({t:t.textContent.trim(),r:t.getBoundingClientRect()}));
  for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=T[i].r,b=T[j].r; const ox=Math.min(a.right,b.right)-Math.max(a.left,b.left), oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top); if(ox>2&&oy>3) out.push(svg.parentElement.id+': '+T[i].t+' | '+T[j].t);} }); return out; }"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    for w, h in ((375, 800), (1000, 900)):
        pg = b.new_page(viewport={'width': w, 'height': h})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(800)
        sw = pg.evaluate('document.documentElement.scrollWidth'); cw = pg.evaluate('document.documentElement.clientWidth')
        print('==', w, 'px | errori:', errs, '| scroll laterale:', sw > cw, sw, cw)
        print('testi <12px:', pg.evaluate(JS_PICCOLI)[:10])
        print('sovrapposizioni:', pg.evaluate(JS_SOVRAPP)[:15])
        # numeri cliccabili
        n = pg.locator('.hl > a').count()
        for i in range(n):
            pg.evaluate('window.scrollTo(0,0)')
            a = pg.locator('.hl > a').nth(i); href = a.get_attribute('href'); a.click(); pg.wait_for_timeout(900)
            top = pg.evaluate("(h)=>{const e=document.querySelector(h);return e?Math.round(e.getBoundingClientRect().top):null}", href)
            print('  numero', i + 1, href, 'top dopo click =', top)
        if w == 375:
            pg.evaluate('window.scrollTo(0,0)')
            pg.screenshot(path=os.path.join(OUT, '00_alto.png'))
            for sid, nome in (('#ch-prov', '01_province'), ('#ch-stato', '02_stato'), ('#ch-tipi', '03_tipi'), ('#ris', '04_trova'), ('#ch-map', '05_mappa_quartieri'), ('#ch-com', '06_mappa_comuni'), ('#ch-scat', '07_punti')):
                el = pg.locator(sid).first
                f = pg.locator(sid).first.locator('xpath=ancestor-or-self::div[contains(@class,"fig")][1]')
                tgt = f if f.count() else el
                tgt.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
                tgt.screenshot(path=os.path.join(OUT, nome + '.png'))
            # quartiere scelto e distributori
            pg.fill('#q', 'Giambellino'); pg.wait_for_timeout(400)
            pg.select_option('#m-tipo', 'pv'); pg.wait_for_timeout(400)
            pg.locator('#ch-map').locator('xpath=ancestor::div[contains(@class,"fig")][1]').screenshot(path=os.path.join(OUT, '05b_mappa_distributori_giambellino.png'))
            pg.locator('#ris').screenshot(path=os.path.join(OUT, '04b_trova_giambellino.png'))
            print('sovrapp. dopo filtro:', pg.evaluate(JS_SOVRAPP)[:10])
        else:
            pg.evaluate('window.scrollTo(0,0)'); pg.screenshot(path=os.path.join(OUT, '10_desktop_alto.png'))
            pg.screenshot(path=os.path.join(OUT, '11_desktop_tutta.png'), full_page=True)
        pg.close()
    b.close()
