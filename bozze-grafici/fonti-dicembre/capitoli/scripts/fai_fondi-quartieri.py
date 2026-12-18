"""Imbuto a barre (k09) al posto dei due quadrati #ch-cup nella pagina I soldi per i quartieri popolari.
Dati: nessun file nuovo, usa docs/fondi-quartieri/data/riepilogo.json (opencup: cup_enti_pubblici, per_stato, attivi_dal_2020, attivi_dal_2020_in_oc_o_pnrr), OpenCUP CC BY.
Parte da docs/fondi-quartieri/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/fondi-quartieri/.
Uso: python -I -X utf8 fai_fondi-quartieri.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap_fondi-quartieri.js'), encoding='utf-8').read()
RISERVA = open(os.path.join(QUI, 'riserva_fondi-quartieri.txt'), encoding='utf-8').read().strip() if os.path.exists(os.path.join(QUI, 'riserva_fondi-quartieri.txt')) else ''
u = json.load(open(os.path.join(_patch.R, 'docs', 'fondi-quartieri', 'data', 'riepilogo.json'), encoding='utf-8'))['opencup']
a, b = u['attivi_dal_2020'], u['attivi_dal_2020_in_oc_o_pnrr']
at = [x for x in u['per_stato'] if x['STATO_PROGETTO'] == 'ATTIVO'][0]
assert (u['cup_enti_pubblici'], at['n'], a['cup'], b['cup']) == (891, 408, 139, 11), 'numeri cambiati'
assert round(100 * b['costo'] / a['costo']) == 7
def nf2(x): return ('%.2f' % x).replace('.', ',')
TITOLO = 'Dei %s miliardi di progetti abitativi attivi dal 2020, i pagamenti si vedono solo per %d euro su 100' % (nf2(a['costo'] / 1e9), round(100 * b['costo'] / a['costo']))
h = leggi('fondi-quartieri')
h = sost(h, '<li><a href="#t-cup">Dei 139 progetti abitativi attivi dal 2020 (1,98 miliardi) solo 11 (0,13 miliardi) hanno dati aperti sui pagamenti</a></li>', '<li><a href="#t-cup">%s</a></li>' % TITOLO)
h = sost(h, '''  <p class="sub">Ogni quadrato ha un'area proporzionale ai soldi. Sono i progetti «abitativi» di ALER, MM, Comune e Regione ancora attivi e decisi dal 2020, contro quelli di cui esistono dati aperti sui pagamenti.</p>
  <div class="ch" id="ch-cup" role="img" aria-label="Due quadrati: costo dei progetti abitativi attivi dal 2020 e quelli con dati sui pagamenti"></div>''',
 '''  <p class="sub">Progetti «abitativi» pubblici a Milano nel registro dei codici di progetto, in euro di costo dichiarato. Ogni barra è un filtro in più; in azzurro chiaro la parte che il filtro toglie. Tocca una barra.</p>
  <div class="ch" id="ch-cup" role="img" aria-label="Imbuto in barre"></div>''')
h = sost(h, 'non un finanziamento né un pagamento.</p>\n</div>', 'non un finanziamento né un pagamento.</p>\n  <details style="margin-top:.6em"><summary>Tabella dei dati</summary><div class="in"><div style="max-height:380px;overflow:auto"><table class="kt" id="tab-cup"></table></div></div></details>\n</div>')
a0 = h.index('function cup(){'); b0 = h.index('\n}\n', a0) + 3
h = h[:a0] + JS.rstrip('\n') + '\n' + h[b0:]
CSS = '.ch svg g[tabindex]:focus{outline:none}.ch svg g[tabindex]:focus-visible rect:nth-last-child(1){stroke:#0b0d12;stroke-width:2}'
h = sost(h, '.tip{position:absolute', CSS + '.tip{position:absolute')
if RISERVA:
    h = sost(h, '</style><!--/riserva-->', RISERVA + '</style><!--/riserva-->')
scrivi('fondi-quartieri', h)
