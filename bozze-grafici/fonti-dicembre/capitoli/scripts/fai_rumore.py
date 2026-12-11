"""Sostituzione del grafico d'apertura della pagina Il rumore di Milano: l'istogramma giorno/notte (barre arancio e azzurre) esce, entra
«la scala dei decibel» (righello verticale con i suoni di tutti i giorni, una barra per fascia di 5 dB, soglie OMS e UE, tasto Di notte / Su tutta la giornata).
Prototipo approvato: _idee/giro_2026-12-10/grafici-opus-2/prototipi/g01-scala-dei-decibel.html (idea: The New York Times, «Noise Could Take Years Off Your Life. Here's How», 2023).
Dati: nessun file nuovo, solo docs/rumore/data/riepilogo.json (lden/lnight «strade», scala): Regione Lombardia, Piano d'azione 2024 (documento pubblico, da citare).
Parte da docs/rumore/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/rumore/ e l'anteprima docs/anteprima/fc-rumore/.
Uso: python -I -X utf8 fai_rumore.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
PAG = 'rumore'
HTML = open(os.path.join(QUI, 'cap_rumore.html'), encoding='utf-8').read().strip() + '\n'
JS = open(os.path.join(QUI, 'cap_rumore.js'), encoding='utf-8').read() + '\n'
RISERVA = open(os.path.join(QUI, 'riserva_rumore.txt'), encoding='utf-8').read().strip() if os.path.exists(os.path.join(QUI, 'riserva_rumore.txt')) else ''

# ---- i numeri del titolo, dagli stessi dati della pagina
R = json.load(open(os.path.join(_patch.R, 'docs', 'rumore', 'data', 'riepilogo.json'), encoding='utf-8'))
POP = R['meta']['popolazione']
ln, ld = R['lnight']['strade'], R['lden']['strade']      # fasce: <40, 40-44, 45-49, ...  /  <40, 40-44, ..., >=75
notte45 = sum(ln[2:]); giorno55 = sum(ld[4:])
assert notte45 == R['numeri']['strade_notte45'] == 1167006, notte45
assert giorno55 == R['fonti'][0]['g'] == 1003311, giorno55
assert 0.45 < notte45 / POP < 0.55            # «una persona su due»
assert 0.40 < giorno55 / POP < 0.50           # «più di quattro su dieci»
assert max(ln[2:]) == ln[2]                   # la fascia più affollata sopra i 45 dB di notte è 45-49
assert abs(sum(ln) - POP) <= 5 and abs(sum(ld) - POP) <= 5   # arrotondamenti del Piano
def it(n): return '{:,}'.format(n).replace(',', '.')
def pc(x): return ('%.1f' % x).replace('.', ',') + '%'
P_N45 = pc(notte45 / POP * 100)
assert P_N45 == '50,5%'
N50 = R['numeri']['notte50_pct']
TITOLO = 'Di notte una persona su due tra Milano e Monza vive con il traffico sopra i 45 dB, la soglia OMS per dormire: %s persone (%s)' % (it(notte45), P_N45)
CARD_P = 'dei residenti vive di notte con il traffico sopra i 45 dB, la soglia OMS per dormire. Con tutte le sorgenti e la soglia europea (50 dB) sono il %s.' % pc(N50)

CSS = ('.sc{display:flex;margin:8px 0 10px}'
       '.sc button{flex:1;font:inherit;font-weight:750;font-size:.95rem;background:#fff;color:var(--ink);border:2px solid var(--ink);border-left-width:0;padding:9px 4px;min-height:44px;cursor:pointer;border-radius:0}'
       '.sc button:first-child{border-left-width:2px}.sc button[aria-pressed="true"]{background:var(--ink);color:#fff}')

h = leggi(PAG)
# ---- 1. il riquadro: dal «fig» di «Quanti milanesi...» fino alla sua chiusura (comprende il vecchio <span id="t-notte">)
i = h.index('<h2 id="quanti">Quanti milanesi sentono troppo rumore</h2>\n') + len('<h2 id="quanti">Quanti milanesi sentono troppo rumore</h2>\n')
j = h.index('  <span id="t-notte"></span>\n</div>\n', i) + len('  <span id="t-notte"></span>\n</div>\n')
assert h[i:j].count('id="ch-fasce"') == 1 and h[i:j].startswith('<div class="fig">')
h = h[:i] + HTML + h[j:]
# ---- 2. il disegno: da function fasce() fino al grafico 2
i = h.index('/* ---------- 1. persone per fascia, di giorno e di notte ---------- */')
j = h.index('/* ---------- 2. 2017 e 2021 ---------- */')
h = h[:i] + JS + h[j:]
# ---- 3. numero grande in alto
i = h.index("{c:'#E30613',h:'t-fasce',")
j = h.index("\n", i)
h = h[:i] + "{c:'#E30613',h:'t-fasce',n:perc(N.strade_notte45_pct),p:'dei residenti vive di notte con il traffico sopra i 45 dB, la soglia OMS per dormire. Con tutte le sorgenti e la soglia europea (50 dB) sono il '+perc(N.notte50_pct)+'.'}," + h[j:]
# ---- 4. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-fasce"><strong>47,6%</strong> 1,1 milioni di residenti su 2,3 milioni vivono sopra i 55 dB, la soglia europea. Di notte, sopra 50 dB, sono il 38,4%.</a></li>',
         '<li><a href="#t-fasce"><strong>%s</strong> %s</a></li>' % (P_N45, CARD_P))
h = sost(h, '<li><a href="#t-fasce">Sopra la soglia europea vivono 1,1 milioni di persone di giorno (47,6%) e 887 mila di notte (38,4%)</a></li>',
         '<li><a href="#t-fasce">%s</a></li>' % TITOLO)
# ---- 4b. il vecchio grafico «Quanto sono forti i decibel» esce: fa doppione con la scala del grafico d'apertura
i = h.index('<!-- ============ 5 ============ -->\n<h2 id="decibel">')
j = h.index('<div class="fondo">', i)
assert h[i:j].count('id="ch-scala"') == 1
h = h[:i] + h[j:]
i = h.index('/* ---------- 6. la scala dei decibel ---------- */')
j = h.index('/* ---------- in fondo ---------- */')
h = h[:i] + h[j:]
h = sost(h, 'draw(mappa);draw(scala);', 'draw(mappa);')
h = sost(h, '<li><a href="#t-scala">Una conversazione normale è sui 60 dB e un aereo che decolla sui 140: i 55 dB della soglia europea sono un livello medio di tutta la giornata, non quello di un momento</a></li>', '')
h = sost(h, '#ch-scala:not(:has(*)){min-height:540px}', '', 2)
h = sost(h, "Gli esempi della scala sono suoni brevi: servono a farsi un’idea, non a confrontare un numero con l’altro.", "Gli esempi accanto alla scala dei decibel (biblioteca, due che parlano) sono suoni brevi: servono a farsi un’idea, non a confrontare un numero con l’altro.")
assert 'function scala(' not in h and 'var NOMI=' not in h and 't-scala' not in h and '#decibel' not in h and 'ch-scala' not in h
# ---- 5. limiti, metodo, parole
h = sost(h, "  L.push('<b>Le fasce sono di 5 dB.</b>", "  L.push('<b>Il grafico d’apertura conta solo il rumore delle strade.</b> Le soglie dell’OMS valgono per il rumore stradale, quindi qui le persone sono quelle esposte al traffico, senza ferrovie, aeroporto e industria. Con tutte le sorgenti e la soglia europea i numeri sono quelli del testo sotto il grafico. Le fasce aperte (sotto 40 dB; 70 dB e oltre di notte, 75 dB e oltre di giorno) sono disegnate alte 5 dB come le altre: conta la lunghezza della barra, che è il numero di persone.');\n  L.push('<b>Le fasce sono di 5 dB.</b>")
h = sost(h, "  L.push('<b>Sorgenti.</b>", "  L.push('<b>Scala dei decibel.</b> Il grafico d’apertura usa le fasce delle sole strade (stesse tabelle del Piano): di notte somma le fasce da 45 dB in su, di giorno quelle da 55 dB in su. Il risultato coincide con il numero delle strade nel grafico delle sorgenti (1.003.311 sopra 55 dB di giorno) e con il riepilogo del file (1.167.006 sopra 45 dB di notte). Le due scale sono sulla stessa lunghezza, per poter passare dalla notte alla giornata e confrontare.');\n  L.push('<b>Sorgenti.</b>")
CSS_POS = '</style><script src="../menu.js" defer></script><!--riserva-->'
h = sost(h, CSS_POS, CSS + CSS_POS)
# ---- 6. spazio riservato (misurato sull'anteprima a 375 e 1280 px, vista «giornata», la più alta)
h = sost(h, '#lg-fasce:not(:has(*)){min-height:43px}', '#lg-fasce:not(:has(*)){min-height:20px}')
h = sost(h, '#lg-fasce:not(:has(*)){min-height:67px}', '#lg-fasce:not(:has(*)){min-height:43px}')
h = sost(h, '#ch-fasce:not(:has(*)){min-height:330px}', '#ch-fasce:not(:has(*)){min-height:398px}', 2)
h = sost(h, '#hl:not(:has(*)){min-height:653px}', '#hl:not(:has(*)){min-height:673px}')
h = sost(h, '#hl:not(:has(*)){min-height:357px}', '#hl:not(:has(*)){min-height:376px}')
scrivi(PAG, h)
