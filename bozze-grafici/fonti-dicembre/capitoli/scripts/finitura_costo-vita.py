"""Finitura della bozza costo-vita dopo fai4_costo-vita.py (server su porta 8813, anteprima gia' scritta):
 1) elenco per chi non ha JavaScript (<!--statico-->): rifatto dai numeri in alto e dai titoli che la pagina disegna davvero;
 2) spazio riservato (min-height dei riquadri vuoti prima del disegno): #hl, ch-infl, nt-infl, ch-inf2, nt-inf2 misurati a 375 e 1000 px.
Poi riscrive l'anteprima. Uso: python -I -X utf8 finitura_costo-vita.py"""
import os, sys, re, html
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import R, QUI, scrivi
import subprocess
FILE = os.path.join(R, 'bozze-grafici', 'fonti-dicembre', 'capitoli', 'costo-vita', 'index.html')
h = open(FILE, encoding='utf-8').read()
URL = 'http://127.0.0.1:8813/anteprima/fc-costo-vita/'
ORD = ['t-infl', 't-inf2', 't-cesta', 't-multi', 't-dumb', 't-ore', 't-cal', 't-cs1', 't-cs2', 't-cs3', 't-sv1', 't-sv2', 't-sv3', 't-voce', 't-tuo']
MIS = ['hl', 'ch-infl', 'nt-infl', 'ch-inf2', 'nt-inf2']
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    for w in (375, 1000):
        pg = b.new_page(viewport={'width': w, 'height': 812}); pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(1500)
        for i in MIS: res[(w, i)] = pg.evaluate("(i)=>Math.round(document.getElementById(i).getBoundingClientRect().height)", i)
        if w == 375:
            tiles = pg.evaluate("()=>[].map.call(document.querySelectorAll('#hl a'),function(a){var n=a.querySelector('.n'),s=n.querySelector('small');return [a.getAttribute('href'),n.firstChild.textContent+(s?' '+s.textContent:''),a.querySelector('p').textContent]})")
            tit = {i: pg.evaluate("(i)=>document.getElementById(i).textContent.trim()", i) for i in ORD}
        pg.close()
    b.close()
E = html.escape
ul = '<ul>' + ''.join('<li><a href="%s"><strong>%s</strong> %s</a></li>' % (a, E(n, quote=False), E(t, quote=False)) for a, n, t in tiles) + '</ul>'
ol = '<ol>' + ''.join('<li><a href="#%s">%s</a></li>' % (i, E(tit[i], quote=False)) for i in ORD) + '</ol>'
m = re.search(r'<!--statico--><div class="statico">.*?</div>', h, re.S); assert m
h = h[:m.start()] + '<!--statico--><div class="statico">' + ul + ol + '</div>' + h[m.end():]
# riserva
def blocco(w, seg):
    nuovo = ''.join('#%s:not(:has(*)){min-height:%dpx}' % (i, res[(w, i)]) for i in MIS[1:])
    seg = re.sub(r'#hl:not\(:has\(\*\)\)\{min-height:\d+px\}', '#hl:not(:has(*)){min-height:%dpx}' % res[(w, 'hl')], seg, count=1)
    return seg.replace('#hl:not(:has(*)){min-height:%dpx}' % res[(w, 'hl')], '#hl:not(:has(*)){min-height:%dpx}' % res[(w, 'hl')] + nuovo, 1)
mm = re.search(r'(@media \(max-width:599px\)\{#hl:not.*?\})(@media \(min-width:600px\)\{#hl:not.*?\}\})(</style><!--/riserva-->)', h, re.S)
assert mm, 'riserva non trovata'
h = h[:mm.start()] + blocco(375, mm.group(1)) + blocco(1000, mm.group(2)) + mm.group(3) + h[mm.end():]
open(FILE, 'w', encoding='utf-8', newline='\n').write(h)
subprocess.check_call([sys.executable, '-I', '-X', 'utf8', os.path.join(QUI, 'anteprima_fc.py'), 'costo-vita'])
print(res); print(ul); [print(i, tit[i]) for i in ORD]
