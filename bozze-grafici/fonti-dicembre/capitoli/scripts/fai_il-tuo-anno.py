"""Pagina Il tuo anno: i palazzi degli abitanti (#ch-abitanti) e le tre culle (#ch-culle) escono; al loro posto un grafico in due piani
(abitanti in linea, nati in colonne, stesso asse degli anni dal 1880) con il tuo anno segnato da una riga. Prototipo k04 (grafici-opus-6).
Dati: nessun file nuovo (docs/il-tuo-anno/data/anno.json). Parte da docs/il-tuo-anno/index.html (sola lettura), scrive la bozza in capitoli/il-tuo-anno/.
Uso: python -I -X utf8 fai_il-tuo-anno.py"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
HTML = open(os.path.join(QUI, 'cap_il-tuo-anno.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_il-tuo-anno.js'), encoding='utf-8').read()
CSS = ('table.kt{border-collapse:collapse;width:100%;font-size:.88rem;margin:.6em 0 0}table.kt th,table.kt td{padding:4px 4px;border-bottom:1px solid var(--grid);text-align:right;font-variant-numeric:tabular-nums}'
       'table.kt th{color:var(--mut);font-weight:600;font-size:.8rem}table.kt th:first-child,table.kt td:first-child{text-align:left}'
       '#ya-hit:focus-visible{outline:2px solid var(--ink);outline-offset:2px}')
h = leggi('il-tuo-anno')
h = sost(h, '</style><script src="../menu.js" defer></script><!--riserva-->', CSS + '</style><script src="../menu.js" defer></script><!--riserva-->')
# altezze riservate: niente culle, il nuovo grafico è alto 348 px
h = sost(h, '#ch-culle:not(:has(*)){min-height:172px}', '')
h = sost(h, '#ch-culle:not(:has(*)){min-height:257px}', '')
h = sost(h, '#ch-abitanti:not(:has(*)){min-height:270px}', '#ch-abitanti:not(:has(*)){min-height:348px}#nt-abitanti:not(:has(*)){min-height:100px}', 2)
# elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-culle">Nel 1990 sono nati 10.230 bambini: 37 ogni 100 nati nell’anno del record (1964)</a></li>', '')
h = sost(h, '<li><a href="#t-abitanti">Nel 1990 a Milano abitavano 1.432.184 persone: 2% in più di oggi (1.399.079)</a></li>', '<li><a href="#t-abitanti">Nel 1990 Milano aveva 1.432.184 abitanti e nacquero 10.230 bambini</a></li>')
# introduzione
h = sost(h, 'oppure tocca il fiume o i palazzi più sotto.', 'oppure tocca il fiume o il grafico degli abitanti più sotto.')
# via la fig delle culle
i = h.index('<div class="fig">\n  <h3 id="t-culle"></h3>'); j = h.index('</div>\n\n', i) + len('</div>\n\n')
assert 'ch-culle' in h[i:j] and h[i:j].count('<div class="fig">') == 1
h = h[:i] + h[j:]
# la fig dei palazzi diventa il grafico nuovo (stesso id)
i = h.index('<div class="fig">\n  <h3 id="t-abitanti"></h3>'); j = h.index('</div>\n\n', i) + len('</div>\n\n')
assert 'ch-abitanti' in h[i:j]
h = h[:i] + HTML + '\n' + h[j:]
# programma: via le culle e i palazzi, dentro il grafico nuovo
h = sost(h, 'function render(){cards();culle();fiume();', 'function render(){cards();fiume();')
i = h.index('/* ---------- le culle: grandi quanto i nati ---------- */'); j = h.index('/* ---------- il fiume dei nati ---------- */')
h = h[:i] + h[j:]
i = h.index('/* ---------- lo skyline degli abitanti ---------- */'); j = h.index('/* ---------- la piramide dei coetanei')
h = h[:i] + JS + '\n' + h[j:]
# 1923: già nei limiti; aggiungo il rimando al grafico a due piani
h = sost(h, 'per questo prima e dopo il 1923 i numeri non sono del tutto paragonabili.', 'per questo prima e dopo il 1923 i numeri non sono del tutto paragonabili: nel grafico di abitanti e nati il salto del 1923 è in parte un cambio di confini.')
scrivi('il-tuo-anno', h)
