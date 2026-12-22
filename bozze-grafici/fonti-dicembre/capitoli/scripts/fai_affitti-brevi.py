"""Capitolo «Le notti delle piattaforme» per la pagina affitti-brevi (scelto da Davide il 22/12/2026): colonne 2018-2025 (ospiti
italiani e dall estero) e un punto per grande città (crescita dal 2019, notti per abitante). Sta dopo «Quanto sono cresciuti».
Dati: docs/affitti-brevi/data/piattaforme.json, da affitti-brevi/scripts/dati_piattaforme.py. Parte da docs/affitti-brevi/index.html
ATTUALE (sola lettura), scrive la bozza bozze-grafici/fonti-dicembre/capitoli/affitti-brevi/index.html + l'anteprima
docs/anteprima/fc-affitti-brevi/.
Uso: python -I -X utf8 fai_affitti-brevi.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
from cap4_comune import monta
PAG = 'affitti-brevi'
h = leggi(PAG)
assert 'id="piattaforme"' not in h, 'la pagina pubblicata ha gia il capitolo'
D = json.load(open(os.path.join(R, 'docs', PAG, 'data', 'piattaforme.json'), encoding='utf-8'))
s = {r[0]: r for r in D['serie']}
assert s[2025][3] > 2 * s[2019][3] and D['pos']['2019'] == 21 and D['pos']['2025'] == 12 and D['pos_italia']['2025'] == 2
C = {c[0]: (c[2] / c[1], c[2] / c[3]) for c in D['citta']}
assert all(C['Milano'][0] > C[n][0] for n in ('Roma', 'Parigi', 'Barcellona')) and all(C['Milano'][1] < C[n][1] for n in ('Roma', 'Firenze', 'Venezia'))

h = monta(h, PAG,
    prima='<h2 id="dove">',
    statico_prima='<li><a href="#t-mappa">In 10 quartieri',
    statico=['<a href="#t-piatt">Le notti prenotate sulle piattaforme sono più che raddoppiate dal 2019: la provincia di Milano passa da 21ª a 12ª in Europa</a>',
             '<a href="#t-citta">Dal 2019 Milano cresce più di Roma, Parigi e Barcellona; per abitante resta sotto Roma, Firenze e Venezia</a>'],
    limiti_prima=None, limiti=[
        '<b>Le notti delle piattaforme: che cosa c’è.</b> Solo Airbnb, Booking, Expedia e Tripadvisor, e solo le notti prenotate lì. È la provincia (città metropolitana), non il comune. Sono notti degli ospiti, non case né annunci. In parte sono gli stessi alloggi delle presenze ISTAT: i due numeri non si sommano.',
        '<b>Le notti delle piattaforme: il confronto.</b> Le province non hanno la stessa forma: Parigi è la sola città, altre comprendono molti comuni o località di vacanza. Questo pesa soprattutto sulle notti per abitante. Le 16 città del grafico sono una scelta: altre province crescono di più.'],
    metodo_prima=None, metodo=[
        '<b>Le notti delle piattaforme.</b> Statistiche Eurostat ricavate dai dati che le quattro piattaforme danno alla Commissione europea. La posizione è tra le province con il dato nell’anno. Notti per abitante: notti del 2025 divise per i residenti.'],
    parole_prima=None, parole='<dt>Notti delle piattaforme</dt><dd>Le notti passate dagli ospiti in alloggi prenotati su una piattaforma: due persone per tre notti fanno sei notti.</dd>\n',
    file_li='<li><a href="data/piattaforme_citta.csv">Notti delle piattaforme: Milano anno per anno e 16 grandi città</a></li>',
    fonte=' <b>Eurostat</b>: notti negli alloggi brevi prenotati tramite piattaforme online (tour_ce_oan3) e popolazione (demo_r_pjanaggr3), per provincia, licenza CC BY 4.0, scaricati il 22 dicembre 2026 da <a href="https://ec.europa.eu/eurostat">ec.europa.eu/eurostat</a>.',
    css='', alte={'ch-piatt': (270, 270), 'ch-citta': (380, 380)})
scrivi(PAG, h)
