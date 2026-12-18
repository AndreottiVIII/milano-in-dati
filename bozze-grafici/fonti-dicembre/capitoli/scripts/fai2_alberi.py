"""k02 · alberi: «Se gli alberi di Milano fossero 100» (#ch-100, 100 alberelli disegnati) diventa la regola 10-20-30 messa alla prova:
tre strisce a sciame (specie, genere, famiglia), un pallino per quartiere, limite tratteggiato, Milano in rosso. Stesse ancore.
Prototipo: _idee/giro_2026-12-16/grafici-opus-6/prototipi/k02-*. Modello: Financial Times, Visual Vocabulary, «Beeswarm».
Dati: nessun file nuovo (docs/alberi/data/nil.csv, generi_2025.csv, specie_2025.csv: nil.csv e specie_2025.csv vengono ora caricati dalla pagina).
Il quartiere scelto in fondo (sel) viene cerchiato di nero e nominato.
Parte da docs/alberi/index.html (sola lettura), scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/alberi/.
Uso: python -I -X utf8 fai2_alberi.py"""
import os, sys, re, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap2_alberi.js'), encoding='utf-8').read()
D = os.path.join(_patch.R, 'docs', 'alberi', 'data')
rows = [r for r in csv.DictReader(open(os.path.join(D, 'nil.csv'), encoding='utf-8'), delimiter=';') if int(r['alberi_2025']) >= 300]
sopra = sum(1 for r in rows if float(r['specie_piu_frequente_pct']) > 10)
assert (len(rows), sopra) == (83, 51)
h = leggi('alberi')
TIT = 'Milano rispetta la regola dei botanici. In 51 quartieri su 83, però, una sola specie supera il 10% degli alberi'
h = sost(h, '<a href="#t-100">Se gli alberi di Milano fossero 100: 11 aceri, 9 platani e 9 tigli</a>', '<a href="#t-100">%s</a>' % TIT)
h = sost(h, 'role="img" aria-label="Cento alberi disegnati, colorati per genere: acero, platano, tiglio e gli altri"></div>',
         'role="img" aria-label="Tre strisce di pallini, una per la specie, una per il genere e una per la famiglia: per ogni quartiere la quota del tipo di albero più frequente, con il limite della regola 10-20-30"></div>')
h = sost(h, '  <div class="ch" id="ch-100"', '  <div class="lg" id="lg-100"></div>\n  <div class="ch" id="ch-100"')
h = sost(h, '<details class="piu"><summary>Di più su questo grafico</summary><div class="in"><p id="pp-100"></p></div></details>',
         '<details class="piu"><summary>Di più su questo grafico</summary><div class="in"><p id="pp-100"></p></div></details>\n  <details class="piu"><summary>Tabella dei dati</summary><div class="in" id="tb-100"></div></details>')
h = sost(h, 'Il genere è il primo nome scientifico (<i>Acer</i> = acero): i nomi in italiano sono nostri e da far rivedere a un botanico.</p>',
         'Quote calcolate sugli alberi di ogni quartiere con almeno 300 alberi (83 quartieri su 88). Il genere è il primo nome scientifico (<i>Acer</i> = acero): i nomi in italiano sono nostri e da far rivedere a un botanico.</p>')
h = sost(h, 'I colori sono gli stessi dei cento alberi qui sopra.', 'I colori sono gli stessi degli alberi disegnati più sotto, nei grafici dei generi.')
h = sost(h, " Nel gruppo «altri» dei cento alberi ci sono più di cento generi.',", "',")
# dati: la pagina carica anche nil.csv e specie_2025.csv (file già pubblicati)
h = sost(h, "getJ(DATA+'piantagioni.json')]).then(function(r){", "getJ(DATA+'piantagioni.json'),getT(DATA+'nil.csv'),getT(DATA+'specie_2025.csv')]).then(function(r){")
h = sost(h, 'MM=r[6];TP=r[7];PP=r[8];D=r[0];', 'MM=r[6];TP=r[7];PP=r[8];RN=csv(r[9]);SP=csv(r[10]);D=r[0];')
h = sost(h, 'var D,MM,TP,PP,GEO,', 'var RN,SP,D,MM,TP,PP,GEO,')
# riserva di altezza: cellulare 8+3*192+22 = 606, schermo largo 8+3*174+22 = 552 (il primo blocco è quello del cellulare)
i = h.index('#ch-100:not(:has(*)){min-height:'); j = h.index('#ch-100:not(:has(*)){min-height:', i + 5)
h = re.sub(r'#ch-100:not\(:has\(\*\)\)\{min-height:\d+px\}', '#ch-100:not(:has(*)){min-height:606px}', h[:j]) + re.sub(r'#ch-100:not\(:has\(\*\)\)\{min-height:\d+px\}', '#ch-100:not(:has(*)){min-height:552px}', h[j:])
CSS = ('.fig details.piu .sc{overflow-x:auto}.fig details.piu table{border-collapse:collapse;font-size:.78rem;font-variant-numeric:tabular-nums;width:100%;margin:.3em 0}'
       '.fig details.piu caption{text-align:left;font-weight:700;padding:4px 0}.fig details.piu th,.fig details.piu td{padding:3px 2px;border-bottom:1px solid var(--grid);text-align:left;overflow-wrap:anywhere}'
       '#ch-100 [tabindex]:focus{outline:none}#ch-100 [tabindex]:focus-visible{outline:2px solid var(--ink);outline-offset:1px}')
h = sost(h, '</style>\n<script src="../menu.js" defer></script><script src="../tuo-quartiere.js" defer></script><!--riserva-->', CSS + '</style>\n<script src="../menu.js" defer></script><script src="../tuo-quartiere.js" defer></script><!--riserva-->')
a = h.index('/* ---------- 1. cento alberi ---------- */'); b = h.index('/* ---------- mappe vere ---------- */')
h = h[:a] + JS + h[b:]
scrivi('alberi', h)
