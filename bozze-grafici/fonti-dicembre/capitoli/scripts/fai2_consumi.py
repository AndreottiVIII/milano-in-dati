"""Pagina Quanta corrente, quanta acqua: SOSTITUZIONE dei 14 bicchieri disegnati («Milano perde meno acqua nei tubi di tutte le altre 13 grandi città», #ch-glass)
con il prototipo i08 «A Milano per ogni 10 litri che arrivano al rubinetto se ne perdono 1,2 nei tubi» (_idee/giro_2026-12-10/grafici-opus-4/prototipi/i08-*):
frecce dal 2018 al 2024 su una misura in litri (litri persi ogni 10 consegnati = 10 × perdite / (100 − perdite)); Milano in rosso, le altre in blu.
Correzioni del coordinatore: titolo con «17,3» (come nel grafico) e una sola formula per la riga a 10: «tanta acqua persa quanta ne arriva» (sottotitolo ed etichetta).
Dati: solo docs/consumi/data/pagina.json, chiave acqua.citta (ISTAT, Censimento delle acque per uso civile); nessun file nuovo. Numeri del titolo bloccati con assert.
Parte da docs/consumi/index.html (sola lettura), scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/consumi/ e l'anteprima docs/anteprima/fc-consumi/.
Uso: python -I -X utf8 fai2_consumi.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
P = 'consumi'
HTML = open(os.path.join(QUI, 'cap2_consumi.html'), encoding='utf-8').read().strip() + '\n'
JS = open(os.path.join(QUI, 'cap2_consumi.js'), encoding='utf-8').read() + '\n'
RF = os.path.join(QUI, 'riserva2_consumi.txt')
RISERVA = open(RF, encoding='utf-8').read().strip() if os.path.exists(RF) else ''

# ---- i numeri del titolo, dagli stessi dati della pagina
A = json.load(open(os.path.join(_patch.R, 'docs', P, 'data', 'pagina.json'), encoding='utf-8'))['acqua']['citta']
lit = lambda p: 10 * p / (100 - p)
R = sorted(({'n': c['nome'], 'a': lit(c['perdite_2018']), 'b': lit(c['perdite_2024']), 'p24': c['perdite_2024']} for c in A), key=lambda r: r['b'])
mi, rc = R[0], R[-1]
peggio = [r['n'] for r in R if r['b'] > r['a']]
f1 = lambda x: ('%.1f' % (round(x * 10) / 10)).replace('.', ',')
assert len(R) == 14 and mi['n'] == 'Milano' and rc['n'] == 'Reggio di Calabria' and f1(mi['b']) == '1,2' and f1(rc['b']) == '17,3'
assert all(r['b'] > mi['b'] and r['a'] > lit(14.3) for r in R[1:]) and sorted(peggio) == ['Cagliari', 'Palermo', 'Reggio di Calabria']
TITOLO = 'A Milano per ogni 10 litri che arrivano al rubinetto se ne perdono 1,2 nei tubi. A Reggio Calabria 17,3'

h = leggi(P)
assert 'ch-glass' in h and 'Frecce' not in h
# 1. il riquadro intero dei bicchieri (titolo, sottotitolo, legenda, disegno, nota, fonte)
i = h.index('<div class="fig">\n  <h3 id="t-glass"></h3>')
j = h.index('</div>\n', h.index('<p class="src">', i)) + len('</div>\n')
assert h[i:j].count('id="ch-glass"') == 1 and h[i:j].count('<div class="fig">') == 1
h = h[:i] + HTML + h[j:]
# 2. il disegno: via i bicchieri, dentro le frecce (stesso nome di funzione, stessa chiamata draw)
a = h.index('function bicchieri(){')
b = h.index('function limiti(){')
assert 'polygon' in h[a:b]
h = h[:a] + JS + h[b:]
# 3. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-glass">Milano perde meno acqua nei tubi di tutte le altre 13 grandi città</a></li>', '<li><a href="#t-glass">%s</a></li>' % TITOLO)
# 4. limiti dei dati e metodo
h = sost(h, "  L.push('<b>Dati stimati e provvisori.</b>",
         "  L.push('<b>«Litri persi ogni 10 consegnati» è un conto nostro.</b> ISTAT conta l’acqua messa in rete e quella consegnata; la differenza, le perdite, comprende i tubi rotti ma anche i contatori che sbagliano e gli allacci abusivi: non dice quanta acqua scappa davvero dai tubi. Tra il 2018 e il 2024 alcune città cambiano molto (Reggio Calabria da 47,9% a 63,4% di perdite): non sappiamo se per le tubature o per come l’acqua è misurata. Il dato 2024 è provvisorio.');\n  L.push('<b>Dati stimati e provvisori.</b>")
h = sost(h, "  $('metodo-lista').innerHTML=L.map",
         "  L.push('<b>Litri persi ogni 10 consegnati.</b> Perdite ÷ acqua consegnata × 10, cioè 10 × p / (100 − p) con p la quota di acqua messa in rete che si perde (ISTAT: a Milano 11,1% nel 2024 e 14,3% nel 2018). A 10 si perde tanta acqua quanta ne arriva a chi la usa (p = 50%).');\n  $('metodo-lista').innerHTML=L.map")
# 5. spazio riservato: via la legenda (non c'è più), altezza nuova del grafico
h = sost(h, '#lg-glass:not(:has(*)){min-height:43px}', '')
h = sost(h, '#ch-glass:not(:has(*)){min-height:644px}', '#ch-glass:not(:has(*)){min-height:470px}')
h = sost(h, '#ch-glass:not(:has(*)){min-height:388px}', '#ch-glass:not(:has(*)){min-height:470px}')
if RISERVA:
    h = sost(h, '</style><!--/riserva-->', RISERVA + '</style><!--/riserva-->')
scrivi(P, h)
