"""Controllo dell'anteprima docs/anteprima/classifiche/: server locale sulla porta 8826 dalla cartella docs/,
Playwright a 375 e 1280 px: errori in console, sbordamento orizzontale, grafici non vuoti, testi sotto 12 px,
etichette che si toccano nei grafici. Salva i PNG in classifiche/png/ (pagina intera e un'immagine per grafico).
Uso: python -I -X utf8 controlla.py"""
import os, sys, subprocess, time, json
from playwright.sync_api import sync_playwright
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(os.path.dirname(B), 'docs')
PNG = os.path.join(B, 'png'); os.makedirs(PNG, exist_ok=True)
PORT = 8826
srv = subprocess.Popen([sys.executable, '-I', '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=DOCS,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
URL = 'http://127.0.0.1:%d/anteprima/classifiche/' % PORT
JS_SOVRAPP = """() => { const out=[]; document.querySelectorAll('.ch svg').forEach(svg=>{
  const t=[...svg.querySelectorAll('text')].map(e=>({s:e.textContent,r:e.getBoundingClientRect()})).filter(o=>o.r.width>0);
  for(let i=0;i<t.length;i++)for(let j=i+1;j<t.length;j++){const a=t[i].r,b=t[j].r;
    const ox=Math.min(a.right,b.right)-Math.max(a.left,b.left), oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
    if(ox>2&&oy>2)out.push(svg.parentElement.id+': «'+t[i].s+'» / «'+t[j].s+'»');}});
  return out; }"""
JS_PICCOLI = """() => [...document.querySelectorAll('main *')].filter(e=>e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())
  &&e.getBoundingClientRect().width>0&&parseFloat(getComputedStyle(e).fontSize)<12).map(e=>e.tagName+' '+getComputedStyle(e).fontSize+' '+e.textContent.trim().slice(0,30)).slice(0,10)"""
try:
    with sync_playwright() as p:
        br = p.chromium.launch()
        for w in (375, 1280):
            pg = br.new_page(viewport={'width': w, 'height': 900}, device_scale_factor=2 if w == 375 else 1)
            err = []
            pg.on('console', lambda m: err.append(m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: err.append(str(e)))
            pg.goto(URL, wait_until='networkidle'); time.sleep(1.5)
            sw = pg.evaluate('document.documentElement.scrollWidth')
            vuoti = pg.evaluate("[...document.querySelectorAll('.ch')].filter(c=>!c.querySelector('svg')||c.querySelectorAll('svg *').length<10).map(c=>c.id)")
            print('== %d px: errori %d %s | larghezza %d | grafici vuoti %s' % (w, len(err), err[:3], sw, vuoti))
            print('   testi sotto 12 px:', pg.evaluate(JS_PICCOLI))
            print('   etichette che si toccano:', pg.evaluate(JS_SOVRAPP))
            print('   titoli:', pg.evaluate("[...document.querySelectorAll('.fig h3')].map(h=>h.textContent)"))
            pg.screenshot(path=os.path.join(PNG, 'pagina_%d.png' % w), full_page=True)
            if w == 375:
                for sel, nome in (('#hl', 'numeri'), ('#oggi + .fig', 'oggi'), ('#tempo + .fig', 'scale'), ('#gawc + .fig', 'gawc'), ('#chi + .fig', 'schede')):
                    pg.locator(sel).screenshot(path=os.path.join(PNG, '375_%s.png' % nome))
                pg.evaluate("document.getElementById('limiti').open=true")
                pg.locator('.fondo').screenshot(path=os.path.join(PNG, '375_fondo.png'))
            pg.close()
        br.close()
finally:
    srv.terminate()
print('PNG in', PNG)
