"""Sostituzione del grafico #ch-cs1 («La casa è salita più che altrove», le barre casa/cibo per otto aree) nella pagina Quanto costa vivere (costo-vita),
giro opus-4 del 11/12/2026, prototipo i01 «la forbice casa-cibo» (grafici-opus-4/prototipi/i01-la-forbice-casa-cibo.html), poi con un po' di colore
(rosso solo Milano, lilla dove il cibo supera la casa, giallo per il 2022) come chiesto da Davide.
I capitoli «pane dal 1605» (fai_costo-vita.py) e «affitto sul calendario» (fai2_costo-vita.py) sono GIA' pubblicati: questo programma parte dalla pagina
pubblicata ATTUALE docs/costo-vita/index.html (SOLA LETTURA) e non li riapplica. Nessun dato nuovo: usa FO, gia' caricato dalla pagina
(docs/costo-vita/data/foi_voci_aree_2016_2025.json: ISTAT, indici dei prezzi al consumo Foi per provincia, base 2015 = 100, CC BY 4.0).
Scrive bozze-grafici/fonti-dicembre/capitoli/costo-vita/index.html (da copiare in docs/costo-vita/index.html) e l'anteprima docs/anteprima/fc-costo-vita/.
Riprende da dove e' arrivato: riserva3_costo-vita.json (altezze misurate da prova3.py) se esiste.
Uso: python -I -X utf8 fai3_costo-vita.py"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'costo-vita'
JS = open(os.path.join(QUI, 'cap3_costo-vita.js'), encoding='utf-8').read() + '\n'
h = leggi(PAG)
assert 'id="t-cal"' in h and 'id="t-sv1"' in h, 'la pagina pubblicata dovrebbe avere i due capitoli precedenti'
assert 'csForbice' not in h, 'la forbice e gia nella pagina'
# numeri del titolo calcolati dai dati (stessi controlli del programma della pagina)
F = json.load(open(os.path.join(R, 'docs', 'costo-vita', 'data', 'foi_voci_aree_2016_2025.json'), encoding='utf-8'))
mesi = F['mesi']; v = F['v']
gap = {a: v[a]['04'][-1] - v[a]['01'][-1] for a in v}
i21 = mesi.index('2021-06'); i22 = mesi.index('2022-01')
gmax = max(abs(v['Milano']['04'][i] - v['Milano']['01'][i]) for i in range(i21 + 1))
gmin = min(v['Milano']['04'][i] - v['Milano']['01'][i] for i in range(i22, len(mesi)))
assert gmax <= 7 and gmin >= 10 and all(gap[a] < gap['Milano'] for a in gap if a != 'Milano')
TITOLO = 'Fino a metà 2021 a Milano casa e cibo salivano insieme. Poi, nel 2022, la casa è schizzata e la forbice non si è più chiusa: %d punti' % round(gap['Milano'])
print(TITOLO, '| gmax', round(gmax, 1), 'gmin', round(gmin, 1))
# 1) il grafico a barre viene tolto, con il suo codice
a = h.index('function csBarre(){'); b = h.index('function csPunti(){')
assert a < b and h.count('function csBarre(){') == 1
h = h[:a] + JS + h[b:]
h = sost(h, 'draw(csBarre);', 'draw(csForbice);')
# 2) testi e riquadro
h = sost(h, 'Di quanto sono saliti i prezzi dal 2015 a dicembre 2025, in percento, in otto aree: le province di sette grandi città e l’Italia. Le barre partono da zero. «Casa» sono l’affitto, l’acqua, la luce, il gas e gli altri combustibili; «cibo» gli alimentari e le bevande analcoliche.',
         'Di quanto sono saliti i prezzi rispetto al 2015, mese per mese, in otto aree: le province di sette grandi città e l’Italia. La linea scura è la casa (l’affitto, l’acqua, la luce, il gas e gli altri combustibili), quella chiara il cibo (alimentari e bevande analcoliche). Lo spazio tra le due è la forbice. Il numero a destra del nome è la forbice di dicembre 2025, in punti. Tocca un grafico per i numeri di un mese.')
LEG = ('  <div class="lg"><span><i style="background:#f7b4b8"></i><i style="background:#cfe2f3;margin-left:-3px"></i>la forbice: la casa è sopra il cibo</span>'
       '<span><i style="background:#cdb4e0"></i>il cibo è sopra la casa</span><span><i style="background:rgba(255,213,0,.45);border:1px solid #d1b100"></i>il 2022</span></div>\n')
h = sost(h, '  <div class="ch" id="ch-cs1" role="img" aria-label="Barre: aumento dei prezzi dal 2015 al 2025 per la casa e per il cibo, nelle province di sette grandi città e in Italia"></div>',
         LEG + '  <div class="ch" id="ch-cs1" role="img" aria-label="Otto piccoli grafici, uno per area, con l’aumento dei prezzi della casa e del cibo dal 2016 al 2025 e lo spazio tra le due linee colorato; Milano è grande e in rosso"></div>')
h = sost(h, '  <p class="note">Sono aumenti rispetto al 2015, non prezzi: non dicono dove la casa o il cibo costano di più, ma dove sono saliti di più. Milano è la provincia di Milano.</p>',
         '  <p class="note" id="nt-cs1"></p>')
h = sost(h, '<p class="src">Fonte: ISTAT, indici dei prezzi al consumo per le famiglie di operai e impiegati (Foi), mensili dal 2016, base 2015 = 100, per provincia (CC BY 4.0). Dicembre 2025 contro la media del 2015.</p>',
         '<p class="src">Fonte: ISTAT, indici dei prezzi al consumo per le famiglie di operai e impiegati (Foi), mensili dal 2016, base 2015 = 100, per provincia (CC BY 4.0). La forbice è l’aumento della casa meno quello del cibo, in punti. <b>Idea ripresa da:</b> Financial Times (John Burn-Murdoch), «Coronavirus tracked: the latest figures as countries fight the Covid-19 resurgence», 2020-2022: tanti piccoli grafici uguali, sulla stessa scala, con il protagonista in colore.</p>')
# 3) elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-cs1">Dal 2015 la casa è salita del 48% a Milano, più che in ogni altra delle otto aree; il cibo del 27%, meno che in ogni altra</a></li>',
         '<li><a href="#t-cs1">%s</a></li>' % TITOLO)
# 4) limiti dei dati e come è fatto
LIM = ['<b>La forbice è una differenza tra due aumenti.</b> È l’aumento della casa meno quello del cibo, in punti: dice chi è salito di più dal 2015, non quanto costano casa e cibo. «Salivano insieme» vuol dire che fino a giugno 2021 la distanza a Milano non ha mai superato %s punti (soglia scelta da noi); da gennaio 2022 non è mai scesa sotto i %s. Il 2022 giallo è solo l’anno: il gruppo «casa» mescola affitti e bollette, e i dati non dicono quanto pesa ciascuno.' % (('%.1f' % gmax).replace('.', ','), ('%.1f' % gmin).replace('.', ','))]
h = prima_di(h, "  $('limiti-lista').innerHTML=", ''.join("  L.push('%s');\n" % x for x in LIM))
MET = ['<b>La forbice mese per mese.</b> Per ogni area, indice del gruppo «abitazione, acqua, elettricità e combustibili» meno indice degli «alimentari e bevande analcoliche», entrambi con 2015 = 100, da gennaio 2016 a dicembre 2025. La scala è la stessa in tutti i grafici (da −10 a +80): il picco più alto, Milano a novembre 2022, è sotto +80.']
h = prima_di(h, "  $('metodo-lista').innerHTML=", ''.join("  L.push('%s');\n" % x for x in MET))
assert max(max(v[a]['04']) for a in v) - 100 < 80 and min(min(v[a]['04'] + v[a]['01']) for a in v) - 100 > -10
# 5) spazio riservato: altezze misurate
RJ = os.path.join(QUI, 'riserva3_costo-vita.json')
if os.path.exists(RJ):
    R_ = json.load(open(RJ, encoding='utf-8'))
    for k, w in (('375', 0), ('1000', 1)):
        for i, val in R_[k].items():
            pat = re.compile(r'(#%s:not\(:has\(\*\)\)\{min-height:)\d+(px\})' % re.escape(i))
            ms = list(pat.finditer(h))
            if len(ms) == 2:
                m = ms[w]; h = h[:m.start()] + m.group(1) + str(val) + m.group(2) + h[m.end():]
            elif len(ms) == 0:   # riquadro nuovo: si aggiunge nel blocco giusto
                regola = '#%s:not(:has(*)){min-height:%dpx}' % (i, val)
                if w == 0:
                    h = sost(h, '}@media (min-width:600px){#hl:not', regola + '}@media (min-width:600px){#hl:not')
                else:
                    h = sost(h, '}</style><!--/riserva-->', regola + '}</style><!--/riserva-->')
scrivi(PAG, h)
