"""Controlli dell'anteprima a 375 e 1280 px e PNG.  Uso: python -I -X utf8 prova_pagina.py  (server su docs/, porta 8848)"""
import os, sys
from playwright.sync_api import sync_playwright

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
URL = 'http://127.0.0.1:8848/anteprima/acqua-sotto/'
OUT = os.path.join(R, '_idee', 'fonti_2026-12-22b', 'costruiti')

CONTROLLI = """() => {
 const vw=document.documentElement.clientWidth, out={scroll:document.documentElement.scrollWidth-vw, fuori:[], vuoti:[], piccoli:[], etichette:[], fuoriSvg:[]};
 document.querySelectorAll('main *').forEach(e=>{const r=e.getBoundingClientRect(); if(r.width&&(r.right>vw+1||r.left<-1)&&!e.closest('.tabs')&&!e.closest('svg')) out.fuori.push(e.tagName+'.'+(e.className&&e.className.baseVal===undefined?e.className:''))});
 document.querySelectorAll('.ch svg').forEach(s=>{ if(!s.children.length||s.getBoundingClientRect().height<20) out.vuoti.push(s.id);
   const sr=s.getBoundingClientRect(), k=sr.width/s.viewBox.baseVal.width, T=[...s.querySelectorAll('text')].filter(t=>t.getBoundingClientRect().width);
   T.forEach(t=>{const f=parseFloat(t.getAttribute('font-size')||12)*k; if(f<11.95) out.piccoli.push(s.id+': '+t.textContent+' '+f.toFixed(1));
     const r=t.getBoundingClientRect(); if(r.left<sr.left-1||r.right>sr.right+1) out.fuoriSvg.push(s.id+': '+t.textContent+' '+Math.round(r.left-sr.left)+'/'+Math.round(r.right-sr.right))});
   const B=T.filter(t=>!t.getAttribute('transform')).map(t=>[t.textContent,t.getBoundingClientRect()]);
   for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){const a=B[i][1],b=B[j][1];const w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top); if(w>1.5&&h>2.5) out.etichette.push(s.id+': '+B[i][0]+' | '+B[j][0])}
 });
 document.querySelectorAll('main *').forEach(e=>{if(e.closest('svg'))return; if([...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&e.getBoundingClientRect().height&&parseFloat(getComputedStyle(e).fontSize)<11.95) out.piccoli.push(e.tagName+' '+e.textContent.slice(0,30))});
 return out}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, touch in ((375, 800, True), (1280, 900, False)):
        c = b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch)
        pg = c.new_page()
        err = []
        pg.on('console', lambda m: err.append(m.text) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.on('response', lambda r: err.append('%s %s' % (r.status, r.url)) if r.status >= 400 else None)
        pg.goto(URL, wait_until='networkidle')
        pg.wait_for_selector('#g-spie circle', state='attached')
        print('=== larghezza', w)
        print('controlli', pg.evaluate(CONTROLLI))
        pg.screenshot(path=os.path.join(OUT, 'acqua_%d.png' % w), full_page=True)
        for gid in ('g-mappa', 'g-classifica', 'g-sezione', 'g-sost', 'g-spie'):
            pg.locator('#' + gid).screenshot(path=os.path.join(sys.argv[1], '%s_%d.png' % (gid, w)))
        # tocco
        for sel in ('#g-classifica g', '#g-sezione g', '#g-sost g', '#g-spie g'):
            el = pg.locator(sel).first
            el.scroll_into_view_if_needed()
            el.tap() if touch else el.hover()
            print(sel, '->', pg.locator('.tip').inner_text().replace('\n', ' | ') if pg.locator('.tip').is_visible() else 'NESSUN RIQUADRO')
        pg.locator('#vista button[data-v=nil]').click()
        print('vista quartiere', pg.evaluate(CONTROLLI))
        pg.locator('#g-mappa').screenshot(path=os.path.join(sys.argv[1], 'g-mappa_nil_%d.png' % w))
        print(' chiave', pg.locator('#k-mappa').inner_text().replace('\n', ' '))
        pg.locator('#vista button[data-v=punti]').click()
        pg.fill('#q-in', 'isola')
        pg.locator('#q-in').press('Tab')
        print(' scheda', pg.locator('#q-scheda').inner_text().replace('\n', ' | '))
        pg.locator('#g-mappa g[tabindex]').nth(1).click(force=True)
        print(' spia', pg.locator('#q-scheda').inner_text().replace('\n', ' | '))
        print('tabelle', pg.locator('details.tab').count(), 'numeri', pg.locator('.hl>a').all_inner_texts())
        for i in range(pg.locator('details').count()):
            pg.locator('details').nth(i).evaluate('e=>e.open=true')
        print('aperti, sbordo', pg.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth'))
        for t in ('t-mappa', 't-classifica', 't-sezione', 't-sost', 't-spie', 'n-mappa', 'n-classifica', 'n-sezione', 'n-sost', 'n-spie'):
            print(' ', t, pg.locator('#' + t).inner_text())
        print('errori', err)
        c.close()
    # senza JavaScript
    c = b.new_context(viewport={'width': 375, 'height': 800}, java_script_enabled=False)
    pg = c.new_page()
    pg.goto(URL)
    print('senza JS:', pg.locator('.statico li').count(), 'righe')
    b.close()
