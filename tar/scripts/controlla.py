"""Controlla l'anteprima della pagina TAR a 375 e a 1000 px con Edge (Playwright): errori in console, scorrimento laterale,
testi sotto i 12 px, etichette dei grafici sovrapposte, numeri cliccabili che scorrono al grafico, riquadro al tocco.
Scatta una schermata per ogni grafico (375 px) e una della pagina intera (1000 px).
Uso: python -I -X utf8 controlla.py <porta> <cartella_schermate>"""
import sys, json, os
from playwright.sync_api import sync_playwright
PORTA = sys.argv[1]; OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
URL = 'http://localhost:%s/anteprima/tar/' % PORTA
JS = r"""()=>{
 var out={};
 out.scroll=document.documentElement.scrollWidth-document.documentElement.clientWidth;
 var small=[];document.querySelectorAll('main *').forEach(function(e){if(e.closest('details:not([open])')&&e.tagName!=='SUMMARY')return;
  var t=(e.childNodes.length&&[].some.call(e.childNodes,function(n){return n.nodeType===3&&n.textContent.trim()}));if(!t)return;
  var fs=parseFloat(getComputedStyle(e).fontSize);if(fs<11.95)small.push(e.tagName+':'+fs+':'+e.textContent.trim().slice(0,30))});
 out.piccole=small.slice(0,10);
 var ov=[];document.querySelectorAll('.fig').forEach(function(f){
  var tx=[].slice.call(f.querySelectorAll('svg text')).filter(function(e){return e.textContent.trim()}).map(function(e){var r=e.getBoundingClientRect();return {t:e.textContent,l:r.left,r:r.right,a:r.top,b:r.bottom}});
  for(var i=0;i<tx.length;i++)for(var j=i+1;j<tx.length;j++){var p=tx[i],q=tx[j];var w=Math.min(p.r,q.r)-Math.max(p.l,q.l),h=Math.min(p.b,q.b)-Math.max(p.a,q.a);if(w>1.5&&h>3)ov.push((f.querySelector('h3')||{id:'?'}).id+': '+p.t+' | '+q.t)}
  var fr=f.getBoundingClientRect();tx.forEach(function(p){if(p.l<fr.left-1||p.r>fr.right+1)ov.push((f.querySelector('h3')||{id:'?'}).id+' FUORI: '+p.t)})});
 out.sovrapposte=ov.slice(0,15);out.n_sovr=ov.length;
 return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    for w in (375, 1000):
        pg = b.new_page(viewport={'width': w, 'height': 812}, has_touch=(w == 375))
        err = []
        pg.on('console', lambda m: err.append(m.text) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(900)
        r = pg.evaluate(JS)
        print(w, json.dumps(r, ensure_ascii=False), 'errori:', err)
        # i numeri grandi scorrono al grafico
        n = pg.evaluate("document.querySelectorAll('#hl a').length")
        for i in range(n):
            pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(150)
            href = pg.evaluate("(i)=>document.querySelectorAll('#hl a')[i].getAttribute('href')", i)
            pg.evaluate("(i)=>document.querySelectorAll('#hl a')[i].click()", i); pg.wait_for_timeout(1300)
            top = pg.evaluate("(h)=>{var e=document.getElementById(h.slice(1));var r=e.getBoundingClientRect();return Math.round(r.top)}", href)
            print('  numero', i + 1, href, 'top dopo il clic:', top, 'ok' if -5 <= top <= 700 else 'NO')
        # tocco: primo elemento con data-t di ogni grafico
        figs = pg.evaluate("[].map.call(document.querySelectorAll('.fig'),function(f,i){return (f.querySelector('h3')||{}).id||'fig'+i})")
        for fid in figs:
            ok = pg.evaluate("""(id)=>{var f=document.getElementById(id).closest('.fig');var e=f.querySelector('.ch [data-t]');if(!e)return null;e.scrollIntoView({block:'center',behavior:'instant'});var r=e.getBoundingClientRect();return [r.left+Math.min(r.width/2,20),r.top+Math.min(r.height/2,10)]}""", fid)
            tip = 'nessun elemento'
            if ok:
                pg.wait_for_timeout(300)
                ok = pg.evaluate("""(id)=>{var f=document.getElementById(id).closest('.fig');var e=f.querySelector('.ch [data-t]');var r=e.getBoundingClientRect();return [r.left+Math.min(r.width/2,20),r.top+Math.min(r.height/2,10)]}""", fid)
                if w == 375: pg.touchscreen.tap(ok[0], ok[1])
                else: pg.mouse.click(ok[0], ok[1])
                pg.wait_for_timeout(200)
                tip = pg.evaluate("(function(){var t=document.getElementById('tip');return getComputedStyle(t).display!=='none'?'ok: '+t.textContent.slice(0,50):'NON compare'})()")
                pg.evaluate("document.getElementById('tip').style.display='none'")
            print('  tocco', fid, tip)
        if w == 375:
            pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(200)
            pg.locator('#hl').screenshot(path=os.path.join(OUT, '375_00_numeri.png'))
            for i, fid in enumerate(figs):
                pg.evaluate("(id)=>document.getElementById(id).closest('.fig').scrollIntoView({block:'start',behavior:'instant'})", fid); pg.wait_for_timeout(250)
                pg.evaluate("document.getElementById('tip').style.display='none'")
                pg.locator('#' + fid).locator('xpath=ancestor::div[contains(@class,"fig")]').screenshot(path=os.path.join(OUT, '375_%02d_%s.png' % (i + 1, fid)))
        else:
            pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(OUT, '1000_pagina.png'), full_page=True)
        pg.close()
    b.close()
