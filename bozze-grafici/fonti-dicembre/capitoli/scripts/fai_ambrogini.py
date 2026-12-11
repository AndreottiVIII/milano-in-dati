"""SOSTITUZIONE nella pagina Tutti gli Ambrogini (ambrogini), giro opus-5 del 11/12/2026, prototipo j08 «Negli anni Cinquanta e Sessanta gli Ambrogini erano in media
73 l'anno» (_idee/giro_2026-12-10/grafici-opus-5/prototipi/j08-*): il grafico ad aree impilate in cinque colori (#ch-anni, sezione «Anno per anno») diventa una colonna
per anno in un solo blu, con le medaglie d'oro in blu scuro alla base, gli anni con l'elenco incompleto in chiaro e un gradino nero con la media di ogni decennio.
Il tocco su un anno resta quello di oggi (linea guida + riquadro con i cinque tipi di premio). Parte da docs/ambrogini/index.html ATTUALE (SOLA LETTURA).
Nessun dato nuovo: usa docs/ambrogini/data/anni.json (AN.anni) e riepilogo.json, gia' caricati dalla pagina.
Scrive bozze-grafici/fonti-dicembre/capitoli/ambrogini/index.html (da copiare in docs/ambrogini/index.html) e l'anteprima docs/anteprima/fc-ambrogini/.
Riprende da dove e' arrivato: riserva5_ambrogini.json (altezze misurate) se esiste. Uso: python -I -X utf8 fai_ambrogini.py"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
PAG = 'ambrogini'
JS = open(os.path.join(QUI, 'cap_ambrogini.js'), encoding='utf-8').read()

# --- numeri del titolo ricalcolati dai file di dati
A = json.load(open(os.path.join(_patch.R, 'docs', PAG, 'data', 'anni.json'), encoding='utf-8'))['anni']
RP = json.load(open(os.path.join(_patch.R, 'docs', PAG, 'data', 'riepilogo.json'), encoding='utf-8'))
m = lambda a, b: sum(r['tot'] for r in A if a <= r['a'] <= b and not r['parz']) / len([r for r in A if a <= r['a'] <= b and not r['parz']])
dec = {}
for d in range(1940, 2030, 10):
    v = [r['tot'] for r in A if d <= r['a'] < d + 10 and not r['parz']]
    if v: dec[d] = sum(v) / len(v)
oro = sum(r['cat'][0] + r['cat'][1] + r['cat'][2] for r in A); tot = sum(r['tot'] for r in A)
assert round(m(1950, 1969)) == 73 and round(m(2016, 2026)) == 40 and RP['picco'] == 140 and RP['anno_picco'] == 1953 and tot == RP['totale'] == 4693 and oro == 2131
assert max(v for d, v in dec.items() if d > 1950) < 70 and min((v, d) for d, v in dec.items() if d > 1950)[1] == 2020 and round(dec[1950]) == 89
print('numeri:', round(m(1950, 1969)), round(m(2016, 2026)), RP['picco'], tot, oro, round(dec[1950]), round(dec[2020]))
TITOLO = 'Negli anni Cinquanta e Sessanta gli Ambrogini erano in media 73 l’anno, con un massimo di 140 nel 1953. Dal 2016 sono circa 40'

h = leggi(PAG)
assert "'Argento e altre'" in h and 'id="nn-anni"' in h, 'la pagina pubblicata dovrebbe avere ancora il grafico ad aree'
assert 'medie dei decenni' not in h, 'il grafico nuovo e gia nella pagina'
# 1) HTML sopra e sotto il grafico
h = sost(h, '<p class="sub">Ogni anno, le benemerenze divise per tipo di premio. Tocca un anno per i numeri.</p>',
         '<p class="sub">Benemerenze civiche consegnate ogni anno, dal 1946 al 2026. Tocca un anno per i numeri, divisi per tipo di premio.</p>')
h = sost(h, 'aria-label="Grafico ad aree: benemerenze civiche per anno e per tipo di premio, dal 1946 al 2026"',
         'aria-label="Colonne: benemerenze civiche per anno dal 1946 al 2026, con le medaglie d’oro in blu scuro e la media di ogni decennio. Il massimo è del 1953, 140; negli ultimi anni sono circa 40"')
h = sost(h, '  <ul class="notes" id="nt-anni"></ul>\n', '')
h = sost(h, 'Dati tutti controllati con Wikipedia (CC BY-SA 4.0).</p>',
         'Dati tutti controllati con Wikipedia (CC BY-SA 4.0). Negli anni in chiaro l’elenco ha dei vuoti: le medie dei decenni non li contano.</p>')
# 2) codice: il grafico ad aree (e il suo annoTip a colori) lascia il posto alle colonne
a = h.index('/* ---------- 1. anni: aree sovrapposte ---------- */')
b = h.index('/* ---------- 2a. donne: linea ---------- */')
assert a < b and h.count('function anni(){') == 1 and h.count('function annoTip(a){') == 1
h = h[:a] + JS + h[b:]
h = sost(h, "var COL=[C.ora,C.m3,C.m5,C.m2,C.gry];       /* grande, oro, memoria, attestato, argento e altre (ordine dei dati) */\n", '')
# il titolo veniva scritto dentro donne(): ora lo scrive anni()
a = h.index("  (function(){var S=AN.anni,m=function(x,y){")
b = h.index("\n", a)
assert "$('t-anni').textContent" in h[a:b]
h = h[:a] + h[b + 1:]
# 3) elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-anni">Negli anni Cinquanta e Sessanta le benemerenze erano in media 73 l’anno, con un massimo di 140 nel 1953; dal 2016 sono circa 40 l’anno</a></li>',
         '<li><a href="#t-anni">%s</a></li>' % TITOLO)
# 4) limiti dei dati
h = sost(h, 'Nel grafico sono segnati con un punto sotto l’anno.', 'Nel grafico sono le colonne in colore più chiaro.')
LIM = "    '<b>La media del decennio.</b> È la media delle benemerenze all’anno, senza gli anni con l’elenco incompleto: gli anni Quaranta sono solo tre anni (1946-48), gli anni Venti sette (fino al 2026). La colonna in blu scuro conta le medaglie d’oro in senso stretto (grande medaglia, medaglia d’oro, medaglia d’oro alla memoria): sono '+f0(stretto)+' voci su '+f0(RP.totale)+'.',\n"
h = prima_di(h, "    '<b>Argento e altre benemerenze:</b>", LIM)
# 5) spazio riservato: dal file delle altezze misurate, se c'e'
RJ = os.path.join(QUI, 'riserva5_ambrogini.json')
n0 = h.count('#ch-anni:not(:has(*)){min-height:300px}')
assert n0 == 2, n0
if os.path.exists(RJ):
    R_ = json.load(open(RJ, encoding='utf-8'))
    parti = h.split('#ch-anni:not(:has(*)){min-height:300px}')
    nuovi = ['#lg-anni:not(:has(*)){min-height:%dpx}#ch-anni:not(:has(*)){min-height:%dpx}' % (R_[w]['lg-anni'], R_[w]['ch-anni']) for w in ('375', '1280')]
    h = parti[0] + nuovi[0] + parti[1] + nuovi[1] + parti[2]
else:
    h = h.replace('#ch-anni:not(:has(*)){min-height:300px}', '#ch-anni:not(:has(*)){min-height:294px}')
scrivi(PAG, h)
print(TITOLO)
