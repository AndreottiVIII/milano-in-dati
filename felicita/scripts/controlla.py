"""Controlli sull'anteprima della pagina felicita (server locale porta 8805): errori in console, scorrimento laterale,
testi sotto i 12 px, etichette svg sovrapposte, link dei numeri grandi verso un elemento esistente; schermate
di ogni grafico a 375 px e della pagina a 1000 px in bozze-grafici/felicita-v2/screenshot/.
Uso: python -I -X utf8 controlla.py [voto]   (voto = voto da scegliere nel menu, per provarlo)"""
import os, sys
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SH = os.path.join(R, 'bozze-grafici', 'felicita-v2', 'screenshot')
os.makedirs(SH, exist_ok=True)
URL = 'http://localhost:8805/anteprima/felicita/'
MIN = """(function(){var out=[];document.querySelectorAll('svg text,.lg span,.sub,.note,.hl p,.src').forEach(function(e){
 if(!e.getClientRects().length)return;var fs=parseFloat(getComputedStyle(e).fontSize);
 if(fs<11.95&&(e.textContent||'').trim())out.push(fs+':'+(e.textContent||'').trim().slice(0,25))});return out.slice(0,10)})()"""
SOVR = """(function(){var out=[];document.querySelectorAll('.ch svg').forEach(function(svg){
 var t=[].slice.call(svg.querySelectorAll('text')).filter(function(e){return (e.textContent||'').trim()}).map(function(e){var r=e.getBoundingClientRect();return {r:r,s:e.textContent.trim().slice(0,22)}});
 for(var i=0;i<t.length;i++)for(var j=i+1;j<t.length;j++){var a=t[i].r,b=t[j].r;
  var ox=Math.min(a.right,b.right)-Math.max(a.left,b.left),oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
  if(ox>1.5&&oy>2.5)out.push(svg.parentNode.id+': «'+t[i].s+'» / «'+t[j].s+'»')}
 var sr=svg.getBoundingClientRect();t.forEach(function(x){if(x.r.left<sr.left-1||x.r.right>document.documentElement.clientWidth)out.push(svg.parentNode.id+' fuori: '+x.s)})});
 return out.slice(0,30)})()"""
LINK = """(function(){return [].slice.call(document.querySelectorAll('.hl a')).map(function(a){var id=a.getAttribute('href').slice(1);return id+':'+(document.getElementById(id)?'ok':'MANCA')})})()"""
voto = sys.argv[1] if len(sys.argv) > 1 else None
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    for w in (375, 1000):
        pg = b.new_page(viewport={'width': w, 'height': 812}, device_scale_factor=2 if w == 375 else 1)
        err = []
        pg.on('console', lambda m: err.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(900)
        pg.add_style_tag(content='#mid-menu{position:static!important}')
        if voto is not None:
            pg.select_option('#sel-voto', voto); pg.wait_for_timeout(300)
        print(w, 'scrollWidth', pg.evaluate('document.documentElement.scrollWidth'), 'errori', err)
        print('  testi<12px', pg.evaluate(MIN))
        print('  sovrapposte', pg.evaluate(SOVR))
        print('  link', pg.evaluate(LINK))
        suf = ('_v' + voto) if voto is not None else ''
        if w == 375:
            pg.locator('#hl').screenshot(path=os.path.join(SH, '375_00_numeri.png'))
            for i, el in enumerate(pg.locator('.fig').all()):
                el.screenshot(path=os.path.join(SH, '375_%02d_%s%s.png' % (i + 1, el.locator('.ch').get_attribute('id'), suf)))
        else:
            pg.screenshot(path=os.path.join(SH, '1000_pagina%s.png' % suf), full_page=True)
        pg.close()
    b.close()
