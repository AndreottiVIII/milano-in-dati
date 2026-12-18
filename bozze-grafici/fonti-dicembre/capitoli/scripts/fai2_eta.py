"""k03 · eta: le candeline dei centenari (#ch-can, con cursore degli anni) diventano la punta della piramide delle età (90 -> 100+, 2025 contro il profilo del 1999)
e sotto la serie dei centenari anno per anno, con il biennio dei registri (2001-2003) in giallo chiaro e spiegato nei limiti dei dati. Stesse ancore (#ch-can, #t-can, #cap-can, #lg-can).
Il cursore e il tasto «Avvia gli anni» di questo grafico escono. Prototipo: _idee/giro_2026-12-16/grafici-opus-6/prototipi/k03-*.
Modello: Office for National Statistics, «Estimates of the very old, including centenarians, UK: 2002 to 2025» (2026); Datawrapper (Muth, Aisch, 2018) per la piramide.
Dati: nessun file nuovo (docs/eta/data/eta_singola_citta.json e eta.json).
Parte da docs/eta/index.html ATTUALE (sola lettura), scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/eta/. (fai_eta.py era un ritocco a un altro capitolo.)
Uso: python -I -X utf8 fai2_eta.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap2_eta.js'), encoding='utf-8').read()
D = os.path.join(_patch.R, 'docs', 'eta', 'data')
E = json.load(open(os.path.join(D, 'eta.json'), encoding='utf-8'))['citta']
S = json.load(open(os.path.join(D, 'eta_singola_citta.json'), encoding='utf-8'))
c = lambda i: E['cF'][i] + E['cM'][i]
assert (c(0), c(26), c(2), c(4), E['r'][2] - E['r'][4], round(100 * E['cF'][26] / c(26))) == (249, 835, 441, 215, 69460, 86)
assert all(S['F'][26][a] + S['M'][26][a] > S['F'][0][a] + S['M'][0][a] for a in range(90, 101))
assert all(S['F'][i][100] == E['cF'][i] and S['M'][i][100] == E['cM'][i] for i in range(27))
h = leggi('eta')
TIT = 'I centenari di Milano sono più che triplicati in 26 anni: 835, e 86 su 100 sono donne'
h = sost(h, '<a href="#t-can">Dal 1999 i centenari sono più del triplo, e quasi nove su dieci sono donne</a>', '<a href="#t-can">%s</a>' % TIT)
h = sost(h, '<p class="sub">Ogni candelina è un residente di 100 anni o più. Muovi il cursore per vedere gli anni.</p>',
         '<p class="sub">La punta della piramide delle età: residenti da 90 a 100 anni e più, nel 2025 (barre) e nel 1999 (contorno nero). Donne a sinistra, uomini a destra. Sotto, i centenari anno per anno. Tocca una barra o un anno.</p>')
h = sost(h, 'role="img" aria-label="Una candelina per ogni residente di 100 anni e più, donne e uomini, per anno"></div>',
         'role="img" aria-label="Residenti da 90 a 100 anni e più, donne e uomini, nel 2025 e nel 1999, e centenari anno per anno dal 1999 al 2025"></div>')
a = h.index('  <div class="sl"><label for="rng-can">'); b = h.index('\n', a)
h = h[:a] + h[b + 1:]
h = sost(h, '  <p class="note" id="cap-can"></p>\n', '  <p class="note" id="cap-can"></p>\n  <details class="piu"><summary>Tabella dei dati</summary><div class="in" id="tb-can"></div></details>\n')
h = sost(h, "  slider('can',function(v){CY=v-1999;candele()});\n", '')
# limiti dei dati: il biennio dei registri nei centenari
h = sost(h, 'Lo stesso tipo di salto c’è tra il 2011 e il 2012',
         'Nel grafico dei centenari il biennio 2001-2003 è in giallo chiaro: i centenari passano da 441 (2001) a 215 (2003) mentre i residenti calano di 69.460, un salto che non è demografico. Lo stesso tipo di salto c’è tra il 2011 e il 2012')
# riserva di altezza (niente salto di pagina): cellulare 646 px, schermo largo 608 px (il primo blocco è quello del cellulare)
import re
i = h.index('#ch-can:not(:has(*)){min-height:'); j = h.index('#ch-can:not(:has(*)){min-height:', i + 5)
R_ = r'#ch-can:not\(:has\(\*\)\)\{min-height:\d+px\}'
h = re.sub(R_, '#ch-can:not(:has(*)){min-height:646px}', h[:j]) + re.sub(R_, '#ch-can:not(:has(*)){min-height:608px}', h[j:])
CSS = ('.fig details.piu .sc{overflow-x:auto}.fig details.piu table{border-collapse:collapse;font-size:.78rem;font-variant-numeric:tabular-nums;width:100%;margin:.3em 0}'
       '.fig details.piu caption{text-align:left;font-weight:700;padding:4px 0}.fig details.piu th,.fig details.piu td{padding:3px 3px;border-bottom:1px solid var(--grid);text-align:right;overflow-wrap:anywhere}'
       '.fig details.piu th:first-child,.fig details.piu td:first-child{text-align:left}'
       '#ch-can [tabindex]:focus{outline:none}#ch-can [tabindex]:focus-visible{outline:2px solid var(--ink);outline-offset:1px}')
h = sost(h, '</style>\n<script src="../menu.js" defer></script><script src="../tuo-quartiere.js" defer></script><!--riserva-->', CSS + '</style>\n<script src="../menu.js" defer></script><script src="../tuo-quartiere.js" defer></script><!--riserva-->')
a = h.index('/* ---------- 3. i centenari: una candelina per persona ---------- */'); b = h.index('/* ---------- mappe ---------- */')
h = h[:a] + JS + h[b:]
scrivi('eta', h)
