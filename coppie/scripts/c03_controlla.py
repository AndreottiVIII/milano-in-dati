# Controlli della bozza "coppie": a 375 e 1000 px niente errori in console, niente scorrimento laterale, nessun testo sotto i 12 px,
# nessuna etichetta del grafico sovrapposta, ogni numero grande porta al suo grafico; screenshot di ogni grafico a 375 px.
# Uso: python -I -X utf8 coppie/scripts/c03_controlla.py [porta]
import sys, os, json
from playwright.sync_api import sync_playwright
PORTA = sys.argv[1] if len(sys.argv) > 1 else '8801'
URL = 'http://localhost:%s/anteprima/coppie/' % PORTA
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOT = os.path.join(R, 'bozze-grafici', 'coppie-v2', 'screenshot')
os.makedirs(SHOT, exist_ok=True)
JS_PICCOLI = """() => { const o=[]; const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 let n; while(n=w.nextNode()){ const t=n.nodeValue.trim(); if(!t) continue; const e=n.parentElement; if(!e) continue;
  const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden') continue; const r=e.getBoundingClientRect(); if(r.width===0||r.height===0) continue;
  if(e.closest('script,style,.tip,details:not([open]) .in')) continue;
  const fs=parseFloat(cs.fontSize); if(fs<11.99) o.push([t.slice(0,40),fs]); } return o; }"""
JS_SOVRAPPOSTI = """() => { const out=[]; document.querySelectorAll('.ch svg').forEach((svg,si)=>{ const T=[...svg.querySelectorAll('text')].filter(t=>t.textContent.trim());
  const B=T.map(t=>{const r=t.getBoundingClientRect();return {t:t.textContent.trim().slice(0,30),l:r.left,r:r.right,tp:r.top,b:r.bottom}});
  for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){const a=B[i],b=B[j]; const ox=Math.min(a.r,b.r)-Math.max(a.l,b.l), oy=Math.min(a.b,b.b)-Math.max(a.tp,b.tp);
   if(ox>2&&oy>3) out.push([svg.parentElement.id,a.t,b.t,Math.round(ox),Math.round(oy)]);}}); return out; }"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    for W in (375, 1000):
        pg = b.new_page(viewport={'width': W, 'height': 900})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
        pg.goto(URL, wait_until='networkidle')
        pg.wait_for_timeout(800)
        sw = pg.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
        print('== %d px  scrollWidth/innerWidth: %s  %s' % (W, sw, 'ERRORE SCORRIMENTO' if sw[0] > sw[1] else 'ok'))
        print('errori console:', errs if errs else 'nessuno')
        print('testi sotto 12px:', pg.evaluate(JS_PICCOLI) or 'nessuno')
        print('etichette sovrapposte:', pg.evaluate(JS_SOVRAPPOSTI) or 'nessuna')
        # numeri grandi
        n = pg.locator('.hl > a').count()
        for i in range(n):
            pg.evaluate('window.scrollTo(0,0)')
            a = pg.locator('.hl > a').nth(i)
            href = a.get_attribute('href')
            a.click(); pg.wait_for_timeout(900)
            top = pg.evaluate("(h)=>{const e=document.querySelector(h);return e?Math.round(e.getBoundingClientRect().top):null}", href)
            print('  numero %d -> %s  top=%s %s' % (i + 1, href, top, 'ok' if top is not None and -5 <= top <= 300 else 'NON ARRIVA'))
        if W == 375:
            pg.evaluate('window.scrollTo(0,0)')
            pg.screenshot(path=os.path.join(SHOT, '375_00_alto.png'), clip={'x': 0, 'y': 0, 'width': 375, 'height': 1000})
            for i, el in enumerate(pg.locator('.fig').all()):
                el.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
                el.screenshot(path=os.path.join(SHOT, '375_%02d_%s.png' % (i + 1, el.locator('h3').first.get_attribute('id'))))
        else:
            for i, el in enumerate(pg.locator('.fig').all()):
                el.scroll_into_view_if_needed(); pg.wait_for_timeout(150)
                el.screenshot(path=os.path.join(SHOT, '1000_%02d_%s.png' % (i + 1, el.locator('h3').first.get_attribute('id'))))
        pg.close()
    b.close()
