"""Controlli e schermate della bozza grandi-aziende (porta 8803).
Controlla: errori in console, scorrimento laterale, testi sotto i 12 px, etichette che si toccano (dentro ogni svg),
numeri cliccabili che scorrono al grafico. Salva una schermata per figura in bozze-grafici/grandi-aziende-v2/screenshot/.
Uso: python -I -X utf8 grandi-aziende/scripts/foto.py [375|1000 ...]"""
import sys, os
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'bozze-grafici', 'grandi-aziende-v2', 'screenshot')
os.makedirs(OUT, exist_ok=True)
URL = 'http://localhost:8803/anteprima/grandi-aziende/'
MIN = """(function(){var out=[];document.querySelectorAll('svg text,.lg span,.lm span,.sub,.note,.src,.ris').forEach(function(e){
 if(!e.getClientRects().length)return;var cs=getComputedStyle(e),fs=parseFloat(cs.fontSize);
 var s=1;var svg=e.closest('svg');if(svg){var vb=svg.viewBox&&svg.viewBox.baseVal;var w=svg.getBoundingClientRect().width;if(vb&&vb.width&&w)s=w/vb.width}
 var px=fs*s;if(px<11.95&&(e.textContent||'').trim())out.push(Math.round(px*10)/10+':'+(e.textContent||'').trim().slice(0,25))});
 return out.slice(0,8)})()"""
# etichette (text) che si sovrappongono nello stesso svg
OVER = """(function(){var out=[];document.querySelectorAll('svg').forEach(function(svg,si){var t=[].slice.call(svg.querySelectorAll('text')).filter(function(e){return (e.textContent||'').trim()&&e.getClientRects().length});
 var bb=t.map(function(e){var r=e.getBoundingClientRect();return{r:r,s:(e.textContent||'').trim().slice(0,22),e:e}});
 for(var i=0;i<bb.length;i++)for(var j=i+1;j<bb.length;j++){var a=bb[i].r,b=bb[j].r;
  var ox=Math.min(a.right,b.right)-Math.max(a.left,b.left),oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
  if(ox>2&&oy>3)out.push('svg'+si+': "'+bb[i].s+'" x "'+bb[j].s+'"')}});return out.slice(0,12)})()"""
ws = [int(a) for a in sys.argv[1:]] or [375, 1000]
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    for w in ws:
        pg = b.new_page(viewport={'width': w, 'height': 812})
        err = []
        pg.on('console', lambda m: err.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(1000)
        sw = pg.evaluate('document.documentElement.scrollWidth')
        print(w, 'scrollWidth', sw, 'errori', err)
        print(w, 'testi<12px', pg.evaluate(MIN))
        print(w, 'sovrapposti', pg.evaluate(OVER))
        # numeri cliccabili
        hs = pg.evaluate("[].map.call(document.querySelectorAll('#hl a'),function(a){return a.getAttribute('href')})")
        for h in hs:
            pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(100)
            pg.click('#hl a[href="%s"]' % h); pg.wait_for_timeout(1300)
            top = pg.evaluate("(function(){var e=document.querySelector('%s');var r=e.getBoundingClientRect();return Math.round(r.top)})()" % h)
            print(w, 'clic', h, 'top=', top)
        pg.evaluate('window.scrollTo(0,0)')
        # schermata per figura
        for i, f in enumerate(pg.query_selector_all('.fig')):
            f.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            f.screenshot(path=os.path.join(OUT, '%d_fig%02d.png' % (w, i + 1)))
        pg.evaluate('window.scrollTo(0,0)')
        pg.screenshot(path=os.path.join(OUT, '%d_alto.png' % w))
        pg.close()
    b.close()
