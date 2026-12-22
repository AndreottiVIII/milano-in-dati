"""Capitolo sui punti di ricarica in Europa per la pagina case-energia (scelto da Davide il 22/12/2026): uno sciame di pallini, uno per
provincia europea con più di un milione di abitanti (punti pubblici ogni 100.000 abitanti, 2025). Sta in «E fuori casa», dopo le
postazioni del Comune. Dati: docs/case-energia/data/ricarica_europa.json, da case-energia/scripts/dati_ricarica.py.
Parte da docs/case-energia/index.html ATTUALE (sola lettura), scrive la bozza bozze-grafici/fonti-dicembre/capitoli/case-energia/
+ l'anteprima docs/anteprima/fc-case-energia/.
Uso: python -I -X utf8 fai3_case-energia.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
from cap4_comune import monta
PAG = 'case-energia'
h = leggi(PAG)
assert 'id="ch-ricarica"' not in h, 'la pagina pubblicata ha gia il capitolo'
D = json.load(open(os.path.join(R, 'docs', PAG, 'data', 'ricarica_europa.json'), encoding='utf-8'))
G = {g[0]: g for g in D['grandi']}
assert round(G['Amsterdam'][4] / G['Amsterdam'][3]) == 64 and 545 <= G['Milano'][4] / G['Milano'][3] <= 555 and D['pos_italia'] == 1

h = monta(h, PAG,
    prima='<div class="fig">\n  <h3 id="t-tele">',
    statico_prima='<li><a href="#t-tele">',
    statico=['<a href="#t-ricarica">Ad Amsterdam c’è un punto di ricarica ogni 64 abitanti, in provincia di Milano uno ogni 550</a>'],
    limiti_prima=None, limiti=[
        '<b>Punti di ricarica in Europa.</b> Eurostat li chiama ancora «statistiche in sviluppo»: i paesi li raccolgono in modo diverso e la serie parte dal 2023. Sono i punti pubblici, anche in parcheggi e supermercati; le prese di casa e dei condomini non ci sono.',
        '<b>Punti di ricarica: territori diversi.</b> Per Milano è la città metropolitana intera, non il comune. Le province non hanno la stessa forma: alcune sono quasi solo città (Parigi, Berlino), altre comprendono molta campagna. Il dato non dice quanto è potente un punto né quanto è usato.'],
    metodo_prima=None, metodo=[
        '<b>Punti di ricarica in Europa.</b> Punti pubblici per provincia (Eurostat) diviso i residenti, per 100.000; «uno ogni» è il contrario. Solo le province con almeno un milione di abitanti. La posizione per numero di punti è tra tutte le %s province con il dato.' % '{:,}'.format(D['n_province']).replace(',', '.')],
    parole_prima=None, parole='<dt>Punto di ricarica</dt><dd>Una presa a cui si carica un’auto alla volta: una colonnina ne ha di solito due.</dd>\n',
    file_li='<li><a href="data/ricarica_europa.csv">Punti di ricarica nelle grandi province d’Europa, 2025</a></li>',
    fonte=' Eurostat, punti di ricarica per auto elettriche per provincia (road_if_rchtot, «statistiche in sviluppo») e popolazione (demo_r_pjanaggr3), licenza CC BY 4.0, scaricati il 22 dicembre 2026 da <a href="https://ec.europa.eu/eurostat">ec.europa.eu/eurostat</a>.',
    css='.lg i.dot{border-radius:50%}', alte={'ch-ricarica': (277, 214)})
scrivi(PAG, h)
