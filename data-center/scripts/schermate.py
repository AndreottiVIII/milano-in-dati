"""Controlla la bozza a 375 e 1000 px e scatta una schermata per ogni grafico.
Uso: python -I -X utf8 <percorso assoluto>/schermate.py <radice> <porta>"""
import os, sys, json
from playwright.sync_api import sync_playwright
R = os.path.abspath(sys.argv[1]); porta = sys.argv[2]
OUT = os.path.join(R, 'bozze-grafici', 'data-center-v2', 'screenshot'); os.makedirs(OUT, exist_ok=True)
URL = 'http://localhost:%s/anteprima/data-center/' % porta
FIG = ['hl', 't-mappa', 't-comuni', 't-fasce', 't-potenza', 't-corrente']
JS_FONT = """() => { const bad=[]; const els=document.querySelectorAll('main *, footer *');
 for (const e of els){ if(e.closest('details:not([open])') && !e.matches('summary')) { if(!e.closest('summary')) continue; }
  const t=[...e.childNodes].filter(n=>n.nodeType===3 && n.textContent.trim()).map(n=>n.textContent.trim()).join(' ');
  if(!t) continue; const cs=getComputedStyle(e); const r=e.getBoundingClientRect(); if(r.width===0||r.height===0) continue;
  const fs=parseFloat(cs.fontSize); if(fs<12) bad.push([e.tagName,fs,t.slice(0,40)]); }
 return bad; }"""
JS_OVER = """() => { const out=[]; for (const id of ['ch-mappa','ch-comuni','ch-fasce','ch-potenza','ch-corrente']) {
  const box=document.getElementById(id); const ts=[...box.querySelectorAll('svg text')]; const rs=ts.map(t=>{const r=t.getBoundingClientRect();return {t:t.textContent,l:r.left,r:r.right,tp:r.top,b:r.bottom}});
  for(let i=0;i<rs.length;i++)for(let j=i+1;j<rs.length;j++){const a=rs[i],b=rs[j];
   if(a.l<b.r-1&&b.l<a.r-1&&a.tp<b.b-2&&b.tp<a.b-2) out.push([id,a.t,b.t]);}
  const bx=box.getBoundingClientRect(); for(const q of rs){ if(q.l<bx.left-1||q.r>bx.right+1) out.push([id,'fuori',q.t]);} }
 return out; }"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    for w in (375, 1000):
        pg = b.new_page(viewport={'width': w, 'height': 900})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(1500)
        print(w, 'errori', errs)
        print(w, 'scroll orizzontale', pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth'))
        print(w, 'testi < 12px', pg.evaluate(JS_FONT)[:10])
        print(w, 'etichette sovrapposte', pg.evaluate(JS_OVER)[:15])
        # ogni numero cliccabile scorre al suo grafico
        n = pg.evaluate("document.querySelectorAll('#hl a').length")
        for i in range(n):
            pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(200)
            href = pg.evaluate("document.querySelectorAll('#hl a')[%d].getAttribute('href')" % i)
            pg.evaluate("document.querySelectorAll('#hl a')[%d].click()" % i); pg.wait_for_timeout(1200)
            top = pg.evaluate("document.querySelector('%s').getBoundingClientRect().top" % href)
            print(w, 'card', i, href, 'top', round(top), 'OK' if -50 < top < 400 else 'NO')
        pg.evaluate('window.scrollTo(0,0)')
        pg.add_style_tag(content='#mid-menu,header,nav{display:none !important}')
        pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(300)
        for f in FIG:
            el = pg.query_selector('#' + f) if f == 'hl' else pg.query_selector('#' + f + ' >> xpath=..')
            el.screenshot(path=os.path.join(OUT, '%d_%s.png' % (w, f)))
        pg.close()
    b.close()
