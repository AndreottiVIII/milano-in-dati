"""SOSTITUZIONE nella pagina «Il centro cambia» (storia-centro), passo 1: le tre griglie da 100 quadretti (1991, 2011, 2023)
escono e al loro posto entra «il profilo dal Duomo» (prototipo i07 di _idee/giro_2026-12-10/grafici-opus-4/): sull'asse
orizzontale la distanza dal Duomo (4 fasce), in verticale le case senza residenti ogni 100, una linea per censimento in tre blu;
sotto, di quante volte il centro supera la periferia (oltre 6 km) nei tre censimenti.
Dati: nessun file nuovo. docs/case-vuote/data/fasce_distanza_anni.csv (ISTAT, censimenti per sezione sommati per fascia di distanza
dal Duomo del punto centrale del quartiere) e docs/case-vuote/data/citta_anni.csv (Milano intera, per il «Di più»).
Il grafico e' un SVG statico scritto dal programma (come gli altri grafici della pagina): niente JavaScript in piu'.
Parte da docs/storia-centro/index.html (SOLA LETTURA), scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/storia-centro/
e l'anteprima docs/anteprima/fc-storia-centro/. Si rilancia sempre da capo senza danni.
Uso: python -I -X utf8 fai_storia-centro.py"""
import os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch

PAG = 'storia-centro'
D = os.path.join(_patch.R, 'docs', 'case-vuote', 'data')
FASCE = ['0-2 km', '2-4 km', '4-6 km', 'oltre 6 km']
ANNI = ['1991', '2011', '2023']
q = {}
for r in csv.DictReader(open(os.path.join(D, 'fasce_distanza_anni.csv'), encoding='utf-8'), delimiter=';'):
    q.setdefault(r['anno'], {})[r['fascia_distanza_dal_Duomo_centroide_quartiere']] = float(r['quota_non_occupate'])
mi = {r['anno']: float(r['quota_non_occupate']) for r in csv.DictReader(open(os.path.join(D, 'citta_anni.csv'), encoding='utf-8'), delimiter=';')}
V = {a: [q[a][f] for f in FASCE] for a in ANNI}
RAP = {a: q[a]['0-2 km'] / q[a]['oltre 6 km'] for a in ANNI}
print({a: [round(x, 1) for x in V[a]] for a in ANNI}, {a: round(v, 2) for a, v in RAP.items()}, {a: round(mi[a], 1) for a in ANNI})
# numeri del titolo: il doppio nel 1991, piu' di quattro volte nel 2023
assert round(RAP['1991']) == 2 and 4.0 < RAP['2023'] < 5.0 and round(q['2023']['0-2 km']) == 27 and round(q['1991']['0-2 km']) == 14

def it(x, d=0):
    s = ('%.*f' % (d, x)).replace('.', ',')
    return s
TITOLO = 'Nel 1991 vicino al Duomo le case senza residenti erano il doppio che in periferia. Nel 2023 sono più di quattro volte'

# ---- il disegno (viewBox 343 di larghezza, come gli altri grafici della pagina) ----
W, H = 343, 304
l, r, t, b = 34, 82, 30, 50
pw, ph = W - l - r, H - t - b
def X(i): return l + i * pw / 3.0
def Y(v): return t + (30 - v) / 30.0 * ph
# colori: scala di blu del sito per i tre censimenti; per i testi la tinta scurita (leggibile sul bianco)
COL = {'1991': ('#8fbbe3', 3, '#2f6fa6'), '2011': ('#4f93cf', 3, '#1d64a8'), '2023': ('#0b3a6f', 5, '#0b3a6f')}
o = []
for v in (0, 10, 20, 30):
    o.append('<line x1="%d" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>' % (l, Y(v), W - r + 6, Y(v), '#E6E6E6' if v else '#999'))
    o.append('<text x="%d" y="%.1f" text-anchor="end" font-size="12" fill="#444">%d</text>' % (l - 6, Y(v) + 4, v))
for i, f in enumerate(['0-2', '2-4', '4-6', 'oltre 6']):
    o.append('<text x="%.1f" y="%.1f" text-anchor="%s" font-size="13" %s>%s</text>' % (X(i), H - b + 18, 'start' if i == 0 else 'end' if i == 3 else 'middle',
             'font-weight="700"' if i == 0 else 'fill="#444"', f))
o.append('<text x="%.1f" y="%d" font-size="12" fill="#444">← Duomo</text>' % (X(0), H - 8))
o.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="12" fill="#444">km dal Duomo</text>' % ((X(0) + X(3)) / 2, H - 8))
o.append('<text x="%.1f" y="%d" text-anchor="end" font-size="12" fill="#444">periferia →</text>' % (X(3), H - 8))
o.append('<text x="%d" y="%d" font-size="12" fill="#444">case senza residenti ogni 100</text>' % (0, 11))
# le linee (si disegnano all'ingresso della sezione, vedi CSS .pf-l; ferme se il movimento e' ridotto)
for k, a in enumerate(ANNI):
    c, sw, tc = COL[a]
    d = ''.join(('L' if i else 'M') + '%.1f %.1f' % (X(i), Y(y)) for i, y in enumerate(V[a]))
    o.append('<path class="pf-l" style="animation-delay:%.1fs" pathLength="1" d="%s" fill="none" stroke="%s" stroke-width="%d" stroke-linejoin="round" stroke-linecap="round"/>' % (0.15 + k * 0.45, d, c, sw))
    for i, y in enumerate(V[a]):
        o.append('<circle class="pf-p" style="animation-delay:%.1fs" cx="%.1f" cy="%.1f" r="%s" fill="%s" stroke="#fff" stroke-width="1.5"/>' % (0.5 + k * 0.45, X(i), Y(y), 6 if a == '2023' else 4, c))
# etichette in fondo alle linee: anno e valore (a mano per non sovrapporle: 1991 sopra, 2011 sotto)
OFF = {'1991': -9, '2011': 10, '2023': 1}
for a in ANNI:
    o.append('<text x="%.1f" y="%.1f" font-size="13" font-weight="700" fill="%s">%s · %s</text>' % (X(3) + 11, Y(V[a][3]) + 4 + OFF[a], COL[a][2], a, it(V[a][3])))
# numeri sul centro
for a in ANNI:
    y = V[a][0]
    dy = {'1991': -10, '2011': 22, '2023': -10}[a]
    txt = it(y) + (' su 100' if a == '2023' else '')
    o.append('<text class="h" x="%.1f" y="%.1f" font-size="14" font-weight="700" fill="%s">%s</text>' % (X(0) + 10, Y(y) + dy, COL[a][2], txt))
ARIA = ('Grafico: Case senza residenti ogni 100 per distanza dal Duomo. Entro 2 km: %s nel 1991, %s nel 2011, %s nel 2023. Oltre 6 km: %s, %s e %s.'
        % (it(V['1991'][0]), it(V['2011'][0]), it(V['2023'][0]), it(V['1991'][3]), it(V['2011'][3]), it(V['2023'][3])))
SVG = '<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">%s</svg>' % (W, H, W, H, ARIA, ''.join(o))

TILES = ''.join('<div style="border-top:%dpx solid %s"><b style="color:%s">×%s</b><span>%s</span></div>' % (6 if a == '2023' else 3, COL[a][0], COL[a][2], it(RAP[a], 1), a) for a in ANNI)

CSS = ('.pf{margin:0}'
       '.pf-t{font-size:clamp(18px,5.2vw,22px);line-height:1.18;font-weight:800;letter-spacing:-.01em;margin:0 0 6px}'
       '.pf-s{font-size:14px;color:#333;margin:0 0 10px;line-height:1.35;max-width:46ch}'
       '.pf svg{margin:0}'
       '.pf svg text.h{paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round}'
       '.pf-r{margin:14px 0 0}'
       '.pf-r>p{font-size:14px;margin:0 0 6px;max-width:none}'
       '.pf-g{display:flex;gap:10px}'
       '.pf-g>div{flex:1;padding-top:6px}'
       '.pf-g b{display:block;font-size:clamp(26px,8vw,34px);line-height:1;font-weight:800;letter-spacing:-.02em}'
       '.pf-g span{display:block;font-size:13px;margin-top:4px;color:#333}'
       '.pf-l{stroke-dasharray:1;stroke-dashoffset:0}'
       '@media (prefers-reduced-motion:no-preference){.reveal.on .pf-l{animation:pfd 1.1s ease-out both}.reveal.on .pf-p{animation:pff .5s ease-out both}}'
       '@keyframes pfd{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}'
       '@keyframes pff{from{opacity:0}to{opacity:1}}')

HTML = ('<div class="chart reveal pf">'
        '<h3 class="pf-t" id="t-profilo">%s</h3>'
        '<p class="pf-s">Case senza nessun residente ogni 100, a seconda della distanza dal Duomo. Una linea per censimento: più sale a sinistra, più il centro si stacca dal resto della città.</p>'
        '%s'
        '<div class="pf-r"><p><b>Quante volte il centro supera la periferia</b> (primi 2 km contro oltre 6 km)</p><div class="pf-g">%s</div></div>'
        '</div>') % (TITOLO, SVG, TILES)

DETT = ('<p>Entro 2 km dal Duomo le case senza residenti erano %s ogni 100 nel 1991, %s nel 2011 e %s nel 2023 (30.795 case su 113.859). '
        'Oltre i 6 km sono rimaste tra 4 e 7: %s, %s e %s. In tutta Milano: %s, %s e %s.</p>'
        '<p>Il centro supera la periferia di %s volte nel 1991, di %s nel 2011 e di %s nel 2023. Il 2021 dà %s su 100 nei primi 2 km: il salto dopo il 2011 è in parte dovuto al cambio di metodo del censimento.</p>') % (
    it(V['1991'][0], 1), it(V['2011'][0], 1), it(V['2023'][0], 1), it(V['1991'][3], 1), it(V['2011'][3], 1), it(V['2023'][3], 1),
    it(mi['1991'], 1), it(mi['2011'], 1), it(mi['2023'], 1), it(RAP['1991'], 1), it(RAP['2011'], 1), it(RAP['2023'], 1), it(q['2021']['0-2 km'], 1))

h = leggi(PAG)
assert 'id="t-profilo"' not in h, 'il grafico nuovo e gia nella pagina'
# 1) CSS
h = sost(h, '.fig details.piu .in p{margin:0 0 .55em}\n</style>', '.fig details.piu .in p{margin:0 0 .55em}\n' + CSS + '\n</style>')
# 2) le tre griglie e la loro legenda escono, il profilo entra nello stesso punto (passo 1)
a = h.index('<section class="step" id="p1">')
b = h.index('<section class="step" id="p2">')
s1 = h[a:b]
i = s1.index('<div class="chart reveal"><div class="str"><div class="str-t"><b>1991: 14% delle case del centro</b>')
j = s1.index('<details class="piu">')
assert s1[i:j].count('<svg') == 3 and s1[i:j].count('class="leg"') == 1, 'le tre griglie non sono dove le cerco'
s1 = s1[:i] + HTML + '\n  ' + s1[j:]
# 3) «Di più»: i numeri (vecchio testo sostituito, il numero vero resta)
s1 = sost(s1, '<p>Nel 1991 le case senza residenti erano il 14%, nel 2011 una su nove (11%). Nel 2023 sono 30.795 case su 113.859.</p>', DETT)
# 4) fonte e metodo accanto al grafico
s1 = sost(s1, 'sommati per i 10 quartieri del centro. Pagina <a href="../case-vuote/">Case senza residenti</a>.</div>',
          'sommati per i 10 quartieri del centro; per il profilo, i quartieri sono raggruppati per distanza dal Duomo del loro punto centrale (CC BY 4.0). '
          'Pagina <a href="../case-vuote/">Case senza residenti</a>.'
          '<span class="lim">Dal 2021 il censimento usa registri e campioni invece del conteggio porta a porta: il salto dopo il 2011 è in parte dovuto al metodo. '
          '&laquo;Senza residenti&raquo; vuol dire vuota oppure usata da chi non ha la residenza lì.</span></div>')
h = h[:a] + s1 + h[b:]
# 5) limiti dei dati: il passo 1 dice anche cosa e' una «fascia»
h = sost(h, 'l&rsquo;ordine di grandezza regge, il confronto preciso no.</li><li><b>Passo 2, affitti brevi:</b>',
         'l&rsquo;ordine di grandezza regge, il confronto preciso no. Nel profilo ogni quartiere sta in una fascia di distanza (0&ndash;2, 2&ndash;4, 4&ndash;6, oltre 6 km) secondo il suo punto centrale: i quartieri a cavallo di un confine non si dividono. &laquo;Periferia&raquo; qui vuol dire oltre 6 km dal Duomo.</li><li><b>Passo 2, affitti brevi:</b>')
assert 'class="leg"><span><i style="background:#E30613"></i>Case senza residenti' not in h
scrivi(PAG, h)
