"""Capitolo «Milano in Europa» per la pagina reati (scelto da Davide il 22/12/2026): quattro strisce, un trattino per provincia
europea con più di un milione di abitanti. Sta dopo «Milano e le altre città». Dati: docs/reati/data/europa.json, da
reati/scripts/dati_reati_europa.py. Parte da docs/reati/index.html ATTUALE (sola lettura), scrive la bozza
bozze-grafici/fonti-dicembre/capitoli/reati/index.html + l'anteprima docs/anteprima/fc-reati/.
Uso: python -I -X utf8 fai_reati.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
from cap4_comune import monta
PAG = 'reati'
h = leggi(PAG)
assert 'id="europa"' not in h, 'la pagina pubblicata ha gia il capitolo'
D = json.load(open(os.path.join(R, 'docs', PAG, 'data', 'europa.json'), encoding='utf-8'))
F = [x[0] for x in D['reati']['furti']]
assert F[:4] == ['Parigi', 'Bruxelles', 'Colonia', 'Milano'] and len(F) == 101
assert [x[1] for x in D['reati']['veicoli'][:4]] == ['IT'] * 4

h = monta(h, PAG,
    prima='<h2 id="prima">',
    statico_prima='<li><a href="#t-rango">Milano è salita',
    statico=['<a href="#t-eur">Milano è quarta su 101 grandi province europee per furti denunciati</a>'],
    limiti_prima=None, limiti=[
        '<b>L’Europa: ogni paese conta a modo suo.</b> Leggi, abitudini di denuncia e modi di registrare cambiano da paese a paese, ed Eurostat avverte di non leggere questi confronti come una classifica secca. Valgono di più tra province dello stesso paese.',
        '<b>L’Europa: territori diversi.</b> La provincia di Milano è tutta la città metropolitana. Parigi, Bruxelles, Colonia, Berlino e Amburgo sono la sola città, che di solito ha più furti dei comuni intorno. Ci sono solo le province con più di un milione di abitanti e con il dato del 2023.',
        '<b>L’Europa: la Spagna non torna.</b> I numeri spagnoli per provincia sembrano incompleti: nei furti del 2023 Madrid ha 458 denunce ogni 100.000 abitanti e Barcellona 1.167, contro 3.560 di Milano; nel 2008 Barcellona ne dava 11. Con dati completi la posizione di Milano potrebbe cambiare.',
        '<b>L’Europa: che cosa è un furto.</b> La voce dei furti di Eurostat non comprende i furti con effrazione, compresi quelli in casa, contati a parte: per questo il numero non è quello dei furti dell’Istat usato nel resto della pagina. Il tasso è sui residenti, senza turisti e pendolari.'],
    metodo_prima=None, metodo=[
        '<b>Milano in Europa.</b> Reati registrati dalla polizia per provincia (Eurostat), divisi per gli abitanti al 1 gennaio, per 100.000. Province con almeno un milione di abitanti. Nei furti Milano era 4ª anche nel 2018 (su 100 province con il dato), 5ª nel 2019 e 17ª nel 2020, l’anno del Covid.'],
    parole_prima=None, parole='<dt>Provincia in Europa</dt><dd>Le zone con cui Eurostat confronta i paesi: per l’Italia sono le province e le città metropolitane; in altri paesi possono essere una sola città.</dd>\n',
    file_li='<li><a href="data/europa_province_2023.csv">Le grandi province d’Europa nel 2023: furti, rapine, furti di auto e moto, omicidi</a></li>',
    fonte=' Capitolo «Milano in Europa»: Eurostat, reati registrati dalla polizia per provincia (crim_gen_reg) e popolazione (demo_r_pjanaggr3), licenza CC BY 4.0, scaricati il 22 dicembre 2026 da <a href="https://ec.europa.eu/eurostat">ec.europa.eu/eurostat</a>.',
    css='.fig h4.sh{font-size:.98rem;line-height:1.2;margin:14px 0 2px;font-weight:750}.fig h4.sh span{font-weight:500;color:var(--mut);white-space:nowrap}.fig details.piu td small{color:var(--mut);display:block;font-size:12px}',
    alte={'ch-europa': (451, 413)})
scrivi(PAG, h)
