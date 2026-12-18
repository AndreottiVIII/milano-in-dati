"""Pagina Rigenerazione: il treemap #ch-fab-persa («superficie persa») diventa due barre, contati e pesati (prototipo k11).
Parte da docs/rigenerazione/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/rigenerazione/.
Dati: docs/rigenerazione/data/fabbriche_riepilogo.json (già caricato dalla pagina, nessun file nuovo).
Uso: python -I -X utf8 fai_rigenerazione.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap_rigenerazione.js'), encoding='utf-8').read()
h = leggi('rigenerazione')
# 1. funzione nuova al posto del treemap
a = h.index('/* ---------- la superficie persa: rettangoli proporzionali ---------- */')
b = h.index('function limiti(){')
assert h.count('function fabPersa(){') == 1 and a < b
h = h[:a] + JS + h[b:]
# 2. html: sottotitolo, testo alternativo, tabella
h = sost(h, '<p class="sub">I 15 siti demoliti, ognuno con un rettangolo grande quanto la sua area in ettari.</p>',
         '<p class="sub">Fabbriche e servizi storici del censimento di archeologia industriale del Comune (2001). Sopra contati uno per uno, sotto pesati per ettari: il nastro collega la parte che oggi non c’è più. Tocca un pezzo.</p>')
h = sost(h, 'aria-label="Rettangoli proporzionali: la superficie dei siti industriali demoliti"',
         'aria-label="Due barre al 100%: i siti industriali storici contati per numero (15 demoliti su 203, il 7%) e pesati per ettari (78 su 199, il 39%)"')
h = sost(h, '  <p class="note" id="nn-fab-persa"></p>\n',
         '  <p class="note" id="nn-fab-persa"></p>\n  <details class="piu"><summary>Tabella dei dati</summary><div class="in"><div id="tb-fab-persa"></div></div></details>\n')
# 3. elenco per chi non ha JavaScript
h = sost(h, '<a href="#t-fab-persa">Tre aree, Montedison, Pirelli e Alfa Romeo, sono oltre l’81% della superficie persa</a>',
         '<a href="#t-fab-persa">I siti industriali demoliti sono 15 su 203, ma valevano il 39% della superficie. Tre da soli ne fanno quattro quinti</a>')
# 4. spazio riservato
h = sost(h, '#ch-fab-persa:not(:has(*)){min-height:326px}', '#ch-fab-persa:not(:has(*)){min-height:284px}')
h = sost(h, '#ch-fab-persa:not(:has(*)){min-height:380px}', '#ch-fab-persa:not(:has(*)){min-height:284px}')

scrivi('rigenerazione', h)
