"""SOSTITUZIONE nella pagina Hinterland (hinterland): «Sei mappe, un solo territorio» (#f-mappe, #mapgrid) passa da sei scale di colore diverse
(arancio, blu, viola, verde, marrone, rosso-verde) a UN solo blu, con sotto ogni mappa la fila dei 187 comuni (un trattino ciascuno) e Milano in rosso
(prototipo j03, giro grafici-opus-5). Titolo nuovo: «Tra i 187 comuni intorno, Milano ha più stranieri di 182, più reddito di 185 e meno voti a destra di tutti».
Il tocco su un comune che lo accende in tutte le mappe e la ricerca del comune (#f-tuo) restano. Nessun dato nuovo: usa data/pagina_comuni.json.
Parte da docs/hinterland/index.html ATTUALE (sola lettura) e scrive la bozza bozze-grafici/fonti-dicembre/capitoli/hinterland/index.html + l'anteprima docs/anteprima/fc-hinterland/.
Uso: python -I -X utf8 fai_hinterland.py"""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'hinterland'
HTML = open(os.path.join(QUI, 'cap_hinterland.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_hinterland.js'), encoding='utf-8').read()
RIS = os.path.join(QUI, 'riserva_hinterland.txt')
h = leggi(PAG)
assert 'id="lg-mappe"' not in h, 'la pagina pubblicata ha gia il capitolo nuovo'

# 0. controllo dei numeri del titolo sui dati pubblicati
P = json.load(open(os.path.join(R, 'docs', 'hinterland', 'data', 'pagina_comuni.json'), encoding='utf-8'))['c']
MI = [c for c in P if c['g'] == 'MILANO'][0]; H = [c for c in P if c['g'] != 'MILANO']
assert len(H) == 187
sotto = lambda k: sum(c[k] < MI[k] for c in H if c[k] is not None)
sopra = lambda k: sum(c[k] > MI[k] for c in H if c[k] is not None)
assert (sotto('str'), sotto('red'), sopra('cd22')) == (182, 185, 187), (sotto('str'), sotto('red'), sopra('cd22'))
assert MI['q'] is None

# 1. stile: striscia, riga dei valori
h = sost(h, '.selcard{margin:14px 0 0;', '.mp svg.strip{height:48px;cursor:default;overflow:visible;margin-top:2px}\n.mp svg.strip text{font-size:12px;font-weight:700;fill:#E30613}\n.mp .mn{font-size:.8rem;color:var(--mut);margin:2px 0 0;line-height:1.3}\n.selcard{margin:14px 0 0;')
# 2. il riquadro vecchio -> riquadro nuovo
a = h.index('<div class="fig" id="f-mappe">'); b = h.index('<!-- ============ 2 ============ -->')
assert 'id="mapgrid"' in h[a:b] and h[a:b].count('<div class="fig"') == 1
h = h[:a] + HTML + '\n' + h[b:]
# 3. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-mappe">Sei mappe dello stesso territorio: 187 comuni, sei modi di guardarli</a></li>',
         '<li><a href="#t-mappe">Tra i 187 comuni intorno, Milano ha più stranieri di 182, più reddito di 185 e meno voti a destra di tutti</a></li>')
# 4. le sei misure: un solo blu, quartili
RB = "var RB=['#cfe2f3','#8fbbe3','#1d64a8','#0b3a6f'];\n"
h = sost(h, 'var IND=[', RB + 'var IND=[')
ia = h.index('var IND=['); ib = h.index('];', ia)
blocco, n = re.subn(r"ramp:\[[^\]]*\],", 'ramp:RB,', h[ia:ib]); assert n == 6, n
h = h[:ia] + blocco + h[ib:]
h = sost(h, ",fixed:[0,10,25],mil:'#0b0d12',id:'m-cr'", ",id:'m-cr'")
# 5. disegno
a = h.index('function mappe(){'); b = h.index('/* ---------- scelta del comune')
assert 'sei modi di guardarli' in h[a:b]
h = h[:a] + JS + '\n' + h[b:]
h = sost(h, "function applyHI(){HI.forEach(function(p){var b=p.getAttribute('data-b'),src=b?PDG[b]:PD;p.setAttribute('d',SEL&&src&&src[SEL.cod]?src[SEL.cod]:'')})}",
         "function applyHI(){HI.forEach(function(p){var b=p.getAttribute('data-b'),src=b?PDG[b]:PD;p.setAttribute('d',SEL&&src&&src[SEL.cod]?src[SEL.cod]:'')});strisce()}")
h = sost(h, 'setTimeout(function(){casaMap();cittaCasa();', 'setTimeout(function(){strisce();casaMap();cittaCasa();')
# 6. parole nei limiti e nel metodo
h = sost(h, 'Ogni misura divide i 187 comuni in quattro gruppi con lo stesso numero di comuni (i limiti sono arrotondati, quindi i conti possono differire di qualche comune). Milano non entra nei gruppi, ha il suo rosso.',
         'Ogni misura divide i 187 comuni in quattro gruppi con lo stesso numero di comuni (i comuni con lo stesso valore stanno nello stesso gruppo, quindi i conti possono differire di qualche comune). Le sei mappe usano lo stesso blu, anche per la crescita degli abitanti. Milano non entra nei gruppi, ha il suo rosso.')
LIM = '  \'<b>Mappe in un solo blu.</b> Un colore non è lo stesso valore da una mappa all’altra, e la mappa dice solo se un comune sta nel quarto più basso o più alto, non di quanto: per questo sotto ogni mappa ci sono la fila dei comuni e i valori più basso e più alto. Il comune piccolo staccato a sud-est (San Colombano al Lambro) è nel riquadro, ma lontano dagli altri.\',\n'
h = prima_di(h, "  '<b>La popolazione ha dei salti.</b>", LIM)
# 7. spazio riservato (misurato da misura_hinterland.py)
if os.path.exists(RIS):
    r = open(RIS, encoding='utf-8').read()
    n = re.findall(r'#mapgrid:not\(:has\(\*\)\)\{min-height:(\d+)px\}', r)
    assert len(n) == 2
    it = iter(n)
    h, k = re.subn(r'(#mapgrid:not\(:has\(\*\)\)\{min-height:)\d+(px\})', lambda m: m.group(1) + next(it) + m.group(2), h)
    assert k == 2
scrivi(PAG, h)
