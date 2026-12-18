"""k01 · case-energia: il palazzo disegnato (#ch-palazzo, piani a semaforo) diventa sette barre al 100% per epoca, classi A -> G su una scala blu / grigio / arancio,
con la somma F+G a destra. Stesse ancore (#ch-palazzo, #t-palazzo...), stesso selettore di quartiere (q3, che aggiunge una barra sottile).
Prototipo: _idee/giro_2026-12-16/grafici-opus-6/prototipi/k01-*. Modello: Datawrapper, Muth e Aisch, «The case against diverging stacked bars» (2018).
Dati: nessun file nuovo (docs/case-energia/data/tuacasa.json, le stesse righe di classi_per_epoca.csv 2016-2026).
Parte da docs/case-energia/index.html (sola lettura), scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/case-energia/.
Uso: python -I -X utf8 fai2_case-energia.py"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap2_case-energia.js'), encoding='utf-8').read()
h = leggi('case-energia')
# titolo statico, ricalcolato dai dati
tc = json.load(open(os.path.join(_patch.R, 'docs', 'case-energia', 'data', 'tuacasa.json'), encoding='utf-8'))
def fg(r): t = sum(r[1:8]); return 100 * (r[6] + r[7]) / t
assert 45 <= fg(tc['citta'][0]) <= 55 and 65 <= 100 * tc['citta'][6][1] / sum(tc['citta'][6][1:8]) < 75
TITOLO = 'Prima del 1930, una casa su due è in classe F o G. Dopo il 2006, sette su dieci sono in A'
h = sost(h, '<a href="#t-palazzo">Case costruite prima del 1930: un attestato su due in F o G. Dopo il 2006, quasi nessuno</a>', '<a href="#t-palazzo">%s</a>' % TITOLO)
# testo introduttivo e struttura della figura
h = sost(h, "ecco un palazzo milanese con un piano per ogni epoca di costruzione.", "ecco, per ogni epoca di costruzione, come si distribuiscono le classi.")
h = sost(h, 'role="img" aria-label="Un palazzo disegnato: un piano per ogni epoca di costruzione, colorato con le classi energetiche degli attestati"></div>',
         'role="img" aria-label="Sette barre al 100%, una per epoca di costruzione, colorate con le classi energetiche da A a G degli attestati; a destra la quota in classe F o G"></div>')
h = sost(h, '<details class="piu"><summary>Di più su questo grafico</summary><div class="in"><p id="pp-palazzo"></p></div></details>',
         '<details class="piu"><summary>Di più su questo grafico</summary><div class="in"><p id="pp-palazzo"></p></div></details>\n  <details class="piu"><summary>Tabella dei dati</summary><div class="in" id="tb-palazzo"></div></details>')
h = sost(h, 'Le epoche sono quelle scritte dal tecnico nell\'attestato. Con meno di 30 attestati per quartiere ed epoca il piano è grigio.',
         'Le epoche sono quelle scritte dal tecnico nell\'attestato. Con meno di 30 attestati per quartiere ed epoca la barra è grigia.')
# riserva di altezza (niente salto di pagina): 7 barre da 52 px + 8
h = sost(h, '#ch-palazzo:not(:has(*)){min-height:494px}', '#ch-palazzo:not(:has(*)){min-height:372px}', 2)
CSS = ('.fig details.piu .sc{overflow-x:auto}.fig details.piu table{border-collapse:collapse;font-size:.78rem;font-variant-numeric:tabular-nums;width:100%;margin:.3em 0}'
       '.fig details.piu caption{text-align:left;font-weight:700;padding:4px 0}.fig details.piu th,.fig details.piu td{padding:3px 2px;border-bottom:1px solid var(--grid);text-align:right}'
       '.fig details.piu th:first-child,.fig details.piu td:first-child{text-align:left}#lg-classi{display:block}#lg-classi svg{max-width:100%}'
       '#ch-palazzo [tabindex]:focus{outline:none}#ch-palazzo [tabindex]:focus-visible{outline:2px solid var(--ink);outline-offset:1px}')
h = sost(h, '</style><script src="../menu.js" defer></script><!--riserva-->', CSS + '</style><script src="../menu.js" defer></script><!--riserva-->')
# il codice: toglie il palazzo vecchio, mette le barre
a = h.index('/* ---------- 2. il palazzo: un piano per epoca ---------- */')
b = h.index('/* ---------- 3. chili di CO2 per epoca: pallini collegati ---------- */')
h = h[:a] + JS + h[b:]
scrivi('case-energia', h)
