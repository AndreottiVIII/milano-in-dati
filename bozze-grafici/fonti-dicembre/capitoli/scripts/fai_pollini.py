"""Sostituzione del grafico d'apertura della pagina Pollini: il «nastro» a caselle (giallo-arancio-rosso) esce, entra «la catena delle allergie»
(una cresta per polline, con la striscia «almeno uno sopra la soglia alta» e il tasto Anno tipico / Il 2026).
Prototipo approvato: _idee/giro_2026-12-10/grafici-opus-2/prototipi/g02-catena-delle-allergie.html (idea: BBC News, «Joy Division climate chart», 2024).
Dati: nessun file nuovo, solo docs/pollini/data/nastro.json (ISPRA - POLLnet, CC BY 4.0). Il titolo è calcolato dagli stessi dati (assert qui sotto).
Parte da docs/pollini/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/pollini/ e l'anteprima docs/anteprima/fc-pollini/.
Uso: python -I -X utf8 fai_pollini.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
PAG = 'pollini'
HTML = open(os.path.join(QUI, 'cap_pollini.html'), encoding='utf-8').read().strip() + '\n'
JS = open(os.path.join(QUI, 'cap_pollini.js'), encoding='utf-8').read() + '\n'
RISERVA = open(os.path.join(QUI, 'riserva_pollini.txt'), encoding='utf-8').read().strip() if os.path.exists(os.path.join(QUI, 'riserva_pollini.txt')) else ''

# ---- i numeri del titolo, dagli stessi dati della pagina
N = json.load(open(os.path.join(_patch.R, 'docs', 'pollini', 'data', 'nastro.json'), encoding='utf-8'))
alte = [any(N['tip'][t['k']][i] is not None and N['tip'][t['k']][i] >= t['sog'][2] for t in N['taxa']) for i in range(36)]
i0, i1 = alte.index(True), 35 - alte[::-1].index(True)
assert all(alte[i0:i1 + 1]), 'la catena ha un buco nell\'anno tipico'
assert (i0, i1) == (1, 26), (i0, i1)   # 11 gennaio - 30 settembre
NDEC = i1 - i0 + 1
assert NDEC == 26
TITOLO = 'In un anno tipico, dall’11 gennaio al 30 settembre non c’è un periodo di dieci giorni senza un polline sopra la soglia alta'

CSS = ('.sc{display:flex;margin:8px 0 10px}'
       '.sc button{flex:1;font:inherit;font-weight:750;font-size:.95rem;background:#fff;color:var(--ink);border:2px solid var(--ink);border-left-width:0;padding:9px 4px;min-height:44px;cursor:pointer;border-radius:0}'
       '.sc button:first-child{border-left-width:2px}.sc button[aria-pressed="true"]{background:var(--ink);color:#fff}')

h = leggi(PAG)
# ---- 1. il capitolo: il riquadro intero del vecchio nastro
i = h.index('<div class="fig" id="g-nastro">')
j = h.index('</div>\n\n<!-- ============ 2 ============ -->', i) + len('</div>\n')
assert h[i:j].count('id="ch-nastro"') == 1
h = h[:i] + HTML + h[j:]
# ---- 2. il disegno: da buildNastro() fino al capitolo 2 (legNastro resta: serve ad ambrosia e «Scegli il tuo polline»)
i = h.index('function buildNastro(){')
j = h.index('/* ---------- 2. stagioni prima e dopo ---------- */')
h = h[:i] + JS + '\n' + h[j:]
h = sost(h, '/* ---------- 1. nastro ---------- */', '/* ---------- 1. i colori a livelli (restano per ambrosia e «Scegli il tuo polline») ---------- */')
# ---- 3. numero grande in alto
vecchio = "{c:'#E30613',n:mesiMedia(),u:'mesi su 12',p:'con almeno un polline a livello medio o più, in un anno tipico.',h:'#g-nastro'},"
nuovo = "{c:'#E30613',n:tratto(catena('tip')).i1-tratto(catena('tip')).i0+1,u:'periodi',p:'di dieci giorni di fila, dall’11 gennaio al 30 settembre, con almeno un polline sopra la soglia alta, in un anno tipico.',h:'#g-nastro'},"
h = sost(h, vecchio, nuovo)
# ---- 4. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#g-nastro"><strong>10 mesi su 12</strong> con almeno un polline a livello medio o più, in un anno tipico.</a></li>',
         '<li><a href="#g-nastro"><strong>%d periodi</strong> di dieci giorni di fila, dall’11 gennaio al 30 settembre, con almeno un polline sopra la soglia alta, in un anno tipico.</a></li>' % NDEC)
h = sost(h, '<li><a href="#t-nastro">In un anno tipico c\'è sempre qualcosa nell\'aria: 10 mesi su 12 hanno almeno un polline a livello medio o più</a></li>',
         '<li><a href="#t-nastro">%s</a></li>' % TITOLO)
# ---- 5. rimandi al «primo grafico» che non c'è più nello stesso modo
h = sost(h, 'Stessi colori del primo grafico.', 'Più scuro è il blu, più polline c’è: stessi livelli di «Scegli il tuo polline».')
# colori dei livelli (ambrosia e «Scegli il tuo polline»): scala di blu del sito al posto del semaforo giallo-arancio-rosso
h = sost(h, "var CLS=[{c:'#EDEFF2',l:'bassa'},{c:'#FFD500',l:'media'},{c:'#F58220',l:'alta'},{c:'#E30613',l:'molto alta'}];", "var CLS=[{c:'#cfe2f3',l:'bassa'},{c:'#8fbbe3',l:'media'},{c:'#1d64a8',l:'alta'},{c:'#0b3a6f',l:'molto alta'}];")
h = sost(h, 'sotto compare la sua stagione, anno per anno.</p>', 'sotto compare la sua stagione, anno per anno. Pi&ugrave; scuro il blu, pi&ugrave; polline.</p>')
# ---- 6. limiti e metodo
h = sost(h, '<li><b>Il colore &egrave; il giorno peggiore.</b> Ogni casella dei nastri',
         '<li><b>La catena si conta per periodi fissi di dieci giorni.</b> Un periodo conta se almeno un giorno di quei dieci ha un polline sopra la soglia alta (mediana delle stazioni): tra un giorno forte e l&rsquo;altro possono passare anche pi&ugrave; di dieci giorni. &laquo;Anno tipico&raquo; &egrave; una mediana: negli anni veri qualche buco c&rsquo;&egrave; (il 2024 a fine luglio, il 2026 a met&agrave; agosto), come scrive il testo sotto il grafico.</li>\n'
         '<li><b>Le creste non sono granuli.</b> L&rsquo;altezza &egrave; in volte la soglia alta di ciascun polline, che cambia da polline a polline (da 25 a 90 granuli/m&sup3;): serve a confrontare le stagioni, non a dire quale polline sia pi&ugrave; abbondante. Le creste sopra 6 volte sono tagliate. Nel 2026 le creste sono pi&ugrave; alte perch&eacute; &egrave; un solo anno, non una mediana.</li>\n'
         '<li><b>Il colore dei nastri &egrave; il giorno peggiore.</b> Ogni casella dei nastri')
h = sost(h, '<li><b>Nastri:</b> per ogni stazione, anno e decade', '<li><b>Catena delle allergie:</b> per ogni polline la cresta &egrave; il giorno peggiore di ogni decade diviso la soglia alta di quel polline (anno tipico o 2026); la striscia in alto &egrave; scura nelle decadi in cui almeno un polline arriva alla soglia alta o la supera.</li>\n<li><b>Nastri:</b> per ogni stazione, anno e decade')
h = sost(h, '<dt>Decade</dt>', '<dt>Anno tipico</dt><dd>Per ogni periodo di dieci giorni, la mediana degli anni validi dal 2007 al 2025: non &egrave; un anno vero, &egrave; come va di solito.</dd>\n<dt>Decade</dt>')
# ---- 7. stile
h = sost(h, '</style><script src="../menu.js" defer></script><!--riserva-->', CSS + '</style><script src="../menu.js" defer></script><!--riserva-->')
# ---- 8. spazio riservato (misurato sull'anteprima a 375 e 1280 px): il grafico nuovo è più basso del nastro, il riquadro in alto un po' più alto
h = sost(h, '#ch-nastro:not(:has(*)){min-height:550px}', '#ch-nastro:not(:has(*)){min-height:440px}', 2)
h = sost(h, '#lg-nastro:not(:has(*)){min-height:43px}', '#lg-nastro:not(:has(*)){min-height:20px}')
h = sost(h, '#hl:not(:has(*)){min-height:560px}', '#hl:not(:has(*)){min-height:616px}')
h = sost(h, '#hl:not(:has(*)){min-height:320px}', '#hl:not(:has(*)){min-height:339px}')
if RISERVA:
    h = sost(h, '</style><!--/riserva-->', RISERVA + '</style><!--/riserva-->')
scrivi(PAG, h)
