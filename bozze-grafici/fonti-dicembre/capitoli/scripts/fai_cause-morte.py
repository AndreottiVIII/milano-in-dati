"""SOSTITUZIONE nella pagina Di cosa si muore a Milano (cause-morte): la piramide per età #ch-eta («Metà degli uomini muore prima degli 82 anni»)
diventa le due curve cumulate «Nella città metropolitana di Milano, metà degli uomini morti nel 2023 non era arrivata a 82 anni. Per le donne il traguardo di metà è 87»
(prototipo i03, giro grafici-opus-4). Le due viste a bottoni (Aids, «I trentenni») restano com'erano.
Dati: nessun file nuovo, usa D.eta di docs/cause-morte/data/riepilogo.json (ISTAT, morti 2023 per classe di età, CC BY 4.0).
Parte da docs/cause-morte/index.html ATTUALE (sola lettura) e scrive la bozza bozze-grafici/fonti-dicembre/capitoli/cause-morte/index.html + l'anteprima docs/anteprima/fc-cause-morte/.
Uso: python -I -X utf8 fai_cause-morte.py   (dopo misura_g.py si rilancia per mettere lo spazio riservato)"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'cause-morte'
HTML = open(os.path.join(QUI, 'cap_cause-morte.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_cause-morte.js'), encoding='utf-8').read()
RIS = os.path.join(QUI, 'riserva_cause-morte.txt')
h = leggi(PAG)
assert 'id="nt-eta"' not in h, 'la pagina pubblicata ha gia il grafico nuovo'
# 1. il riquadro vecchio (titolo, sottotitolo, piramide, fonte) -> riquadro nuovo
a = h.index('<div class="fig">\n  <h3 id="t-eta"></h3>'); b = h.index('<!-- ============ 2 ============ -->')
assert 'ch-eta' in h[a:b] and h[a:b].count('<div class="fig"') == 1
h = h[:a] + HTML + '\n' + h[b:]
# 2. disegno
a = h.index('/* ---------- 2. età: due istogrammi contrapposti ---------- */'); b = h.index('/* ---------- 3. linee: tasso a parità di età ---------- */')
assert 'function eta()' in h[a:b]
h = h[:a] + JS + h[b:]
# 3. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-eta">Metà degli uomini muore prima degli 82 anni, metà delle donne prima degli 87</a></li>',
         '<li><a href="#t-eta">Nella città metropolitana di Milano, metà degli uomini morti nel 2023 non era arrivata a 82 anni. Per le donne il traguardo di metà è 87</a></li>')
# 4. limiti e metodo
LIM = ('<b>Le curve dell’età alla morte contano i morti di un anno, non una generazione.</b> Dicono a che età si è morti nel 2023, non a che età morirà chi nasce oggi: per quello servirebbero le tavole di mortalità. '
       'ISTAT dà i morti per classi di cinque anni: dentro ogni classe gli anni sono stimati in modo uniforme, quindi i punti di metà (82,3 e 86,8) sono approssimati. Sono i morti della città metropolitana di Milano, assegnati al luogo di residenza, non della sola città.')
h = prima_di(h, "  L.push('<b>Gli anni 2020-2022 sono eccezionali</b>", "  L.push('%s');\n" % LIM)
h = sost(h, 'l’età mediana è calcolata dentro la classe quinquennale. Il totale',
         'l’età mediana è calcolata dentro la classe quinquennale. Le curve mettono in fila i morti dal più giovane al più vecchio e sommano: a ogni età dicono quanti morti su 100 avevano meno di quell’età (l’ultima classe, 95 anni e più, è chiusa a 105). Il totale')
# 5. spazio riservato: altezze misurate da misura_g.py
if os.path.exists(RIS):
    r = open(RIS, encoding='utf-8').read()
    n = re.findall(r'#ch-eta:not\(:has\(\*\)\)\{min-height:(\d+)px\}#nt-eta:not\(:has\(\*\)\)\{min-height:(\d+)px\}', r)
    assert len(n) == 2
    it = iter(n)
    def rim(m):
        a_, b_ = next(it); return '#ch-eta:not(:has(*)){min-height:%spx}#nt-eta:not(:has(*)){min-height:%spx}' % (a_, b_)
    h, k = re.subn(r'#ch-eta:not\(:has\(\*\)\)\{min-height:\d+px\}', rim, h)
    assert k == 2
scrivi(PAG, h)
