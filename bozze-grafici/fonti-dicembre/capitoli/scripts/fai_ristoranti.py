"""Grafico «sciame» dei quartieri (k08) al posto delle 18 linee #ch-cambi nella pagina Ristoranti.
Dati: nessun file nuovo, usa docs/ristoranti/data/riepilogo.json (cambi.rows), Comune di Milano CC BY.
Parte da docs/ristoranti/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/ristoranti/.
Uso: python -I -X utf8 fai_ristoranti.py"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap_ristoranti.js'), encoding='utf-8').read()
RISERVA = open(os.path.join(QUI, 'riserva_ristoranti.txt'), encoding='utf-8').read().strip() if os.path.exists(os.path.join(QUI, 'riserva_ristoranti.txt')) else ''
rj = json.load(open(os.path.join(_patch.R, 'docs', 'ristoranti', 'data', 'riepilogo.json'), encoding='utf-8'))
rows = rj['cambi']['rows']; K = rj['cambi']
mil = 100 * (K['n_2026'] / K['n_2019'] - 1)
su = sum(1 for r in rows if r[4] > 0); giu = sum(1 for r in rows if r[4] < 0)
top = max(rows, key=lambda r: r[4])
assert (len(rows), su, giu) == (48, 36, 10) and top[1] == 'ISOLA' and round(top[4]) == 25, (len(rows), su, giu, top)
def f1(x): return ('%.1f' % x).replace('.', ',')
TITOLO = 'In sette anni il registro cresce del %s%%: sale in %d quartieri su %d, cala in %d; Isola +%d%%' % (f1(mil), su, len(rows), giu, round(top[4]))
h = leggi('ristoranti')
CSS = '.ch svg .sw:focus{outline:none}.ch svg .sw:focus-visible circle:first-child{stroke:#0b0d12;stroke-width:2.5}'
h = sost(h, '</style><script src="../menu.js"', CSS + '</style><script src="../menu.js"') if h.count('</style><script src="../menu.js"') == 1 else sost(h, '.tip{position:absolute', CSS + '.tip{position:absolute')
# elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-cambi">In sette anni il registro è cresciuto del 2,5%: da 9.044 a 9.269 pratiche</a></li>', '<li><a href="#t-cambi">%s</a></li>' % TITOLO)
# testi e contenitori del grafico
h = sost(h, 'Variazione dal luglio 2019 a oggi delle pratiche nel registro, per quartiere. A sinistra tutti partono da zero; a destra il punto dove sono arrivati. Si vedono i 7 quartieri che crescono di più e i 7 che calano di più.</p>\n  <div class="ch" id="ch-cambi" role="img" aria-label="Linee che partono dal 2019 e arrivano al 2026: variazione delle pratiche del registro nei quartieri con più e meno cambiamento"></div>',
        'Variazione dal luglio 2019 a oggi delle pratiche nel registro. Un pallino per quartiere (i 48 con almeno 40 pratiche nel 2019): più è a destra, più è cresciuto. Tocca un pallino per il nome.</p>\n  <div class="lg" id="lg-cambi"></div>\n  <div class="ch" id="ch-cambi" role="img" aria-label="Sciame di quartieri"></div>')
h = sost(h, 'Quartiere assegnato dalle coordinate sui confini attuali. Linee blu: crescono; arancio: calano; rossa: tutta Milano.</p>\n</div>',
        'Quartiere assegnato dalle coordinate sui confini attuali. Pallini blu: crescono; arancio: calano; grigi: fermi; riga rossa: tutta Milano.</p>\n  <details style="margin-top:.6em"><summary>Tabella dei dati</summary><div class="in"><div class="tabmax"><table class="kt" id="tab-cambi"></table></div></div></details>\n</div>')
# il codice: via la vecchia funzione, dentro la nuova
a = h.index('/* ---------- 2. cambi 2019-2026: linee che partono da zero ---------- */')
b = h.index('/* ---------- 3. cucine: barre ---------- */')
h = h[:a] + JS.rstrip('\n') + '\n\n' + h[b:]
# limiti dei dati
h = sost(h, "   '<li><b>Fuori da questa pagina</b>", "   '<li><b>Nel grafico dei quartieri le differenze piccole contano poco</b>: i quartieri hanno da 41 a 642 pratiche nel 2019, e nei più piccoli due pratiche in più o in meno spostano il pallino di cinque punti. Per questo sono nominati solo i quattro estremi, e anche quelli vanno letti come ordine di grandezza. Mancano i quartieri con meno di 40 pratiche.</li>'+\n   '<li><b>Fuori da questa pagina</b>")
if RISERVA:
    h = sost(h, '</style><!--/riserva-->', RISERVA + '</style><!--/riserva-->')
scrivi('ristoranti', h)
