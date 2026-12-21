"""Controlli e foto dell'anteprima di Neve e nebbia (porta 8823): errori in console, scorrimento laterale, testo sotto 12 px,
etichette sovrapposte, grafici vuoti, titoli per chi non ha JavaScript; PNG a 375 px (e 1280) in _idee/meteo_2026-12-21/costruiti/.
Uso: python -I -X utf8 controlla_neve.py [foto]"""
import sys, os, json
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
OUT = os.path.join(R, '_idee', 'meteo_2026-12-21', 'costruiti')
URL = 'http://localhost:8823/anteprima/fc-neve-e-nebbia/'
IDS = ['ult-rank', 'ult-line', 'ch-mesi', 'ch-85', 'ch-gelo', 'ch-neve', 'ch-serie', 'ch-nebbia', 'ch-conf', 'ch-freddo', 'ch-inf']
MIN = """(ids)=>{var out=[];ids.forEach(function(id){var box=document.getElementById(id);if(!box)return;box.querySelectorAll('svg text').forEach(function(e){
 if(!e.getClientRects().length)return;var cs=getComputedStyle(e),fs=parseFloat(cs.fontSize);var svg=e.closest('svg');var vb=svg.viewBox.baseVal;var w=svg.getBoundingClientRect().width;var s=vb&&vb.width&&w?w/vb.width:1;
 var px=fs*s;if(px<11.95&&(e.textContent||'').trim())out.push(id+' '+Math.round(px*10)/10+':'+(e.textContent||'').trim().slice(0,25))})});return out.slice(0,10)}"""
SOVR = """(ids)=>{var out=[];ids.forEach(function(id){var box=document.getElementById(id);if(!box)return;var T=[].slice.call(box.querySelectorAll('svg text')).filter(function(e){return e.getClientRects().length&&(e.textContent||'').trim()}).map(function(e){var r=e.getBoundingClientRect();return{t:e.textContent.trim(),l:r.left,r:r.right,tp:r.top+2,b:r.bottom-2}});
 for(var i=0;i<T.length;i++)for(var j=i+1;j<T.length;j++){var a=T[i],b=T[j];if(a.l<b.r-1&&b.l<a.r-1&&a.tp<b.b&&b.tp<a.b)out.push(id+': «'+a.t.slice(0,20)+'» tocca «'+b.t.slice(0,20)+'»')}
 var svg=box.querySelector('svg');if(svg){var sr=svg.getBoundingClientRect();T.forEach(function(a){if(a.l<sr.left-1||a.r>sr.right+1)out.push(id+': «'+a.t.slice(0,20)+'» esce dal riquadro ('+Math.round(a.l-sr.left)+','+Math.round(a.r-sr.right)+')')})}});return out.slice(0,12)}"""
VUOTI = """(ids)=>ids.filter(function(id){var b=document.getElementById(id);return b&&(!b.querySelector('svg')||b.querySelectorAll('svg *').length<4)})"""
foto = len(sys.argv) > 1 and sys.argv[1] == 'foto'
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    for w in (375, 1280):
        pg = b.new_page(viewport={'width': w, 'height': 900})
        err = []
        pg.on('console', lambda m: err.append(m.text) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(1500)
        sw = pg.evaluate('document.documentElement.scrollWidth')
        print('%4d scrollWidth=%d errori=%s' % (w, sw, err))
        print('   testi<12px:', pg.evaluate(MIN, IDS))
        print('   sovrapposizioni:', pg.evaluate(SOVR, IDS))
        print('   grafici vuoti:', pg.evaluate(VUOTI, IDS))
        sbordo = pg.evaluate("""()=>{var o=[];document.querySelectorAll('main *').forEach(function(e){var r=e.getBoundingClientRect();if(r.width&&r.right>document.documentElement.clientWidth+1&&!e.closest('svg')&&!e.closest('[style*="overflow-x"]'))o.push(e.tagName+'#'+e.id+'.'+e.className+' '+Math.round(r.right))});return o.slice(0,8)}""")
        print('   elementi oltre il bordo:', sbordo)
        if foto:
            os.makedirs(OUT, exist_ok=True)
            pg.screenshot(path=os.path.join(OUT, 'neve_%d.png' % w), full_page=True)
            for nome, sel in (('ultima', '#ultima'), ('quando', '#quando'), ('1985', '#nevicata-1985'), ('confronto85', '#confronto-85'), ('gelo', '#gelo'), ('tabelle', '#decenni'), ('freddi', '#inverni-freddi'), ('alto', '#hl')):
                el = pg.query_selector(sel)
                if el:
                    el.screenshot(path=os.path.join(OUT, 'neve_%s_%d.png' % (nome, w)))
        pg.close()
    b.close()
