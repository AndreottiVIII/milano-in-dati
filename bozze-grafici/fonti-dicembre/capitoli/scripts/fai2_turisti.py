"""Capitolo «Il calendario delle fiere» per la pagina turisti (scelto da Davide il 22/12/2026): calendario 2025 (una riga per mese) e
un punto per mese (giornate di fiera, notti dei turisti). Sta dopo «Quanti sono». Dati: docs/turisti/data/fiere.json,
da turisti/scripts/dati_fiere.py. Parte da docs/turisti/index.html ATTUALE (sola lettura) e scrive la bozza
bozze-grafici/fonti-dicembre/capitoli/turisti/index.html + l'anteprima docs/anteprima/fc-turisti/.
Uso: python -I -X utf8 fai2_turisti.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
from cap4_comune import monta
PAG = 'turisti'
h = leggi(PAG)
assert 'id="fiere"' not in h, 'la pagina pubblicata ha gia il capitolo'
# numeri dei titoli, ricontrollati sui dati
D = json.load(open(os.path.join(R, 'docs', PAG, 'data', 'fiere.json'), encoding='utf-8'))
giorni = {x for a, b, _, _ in D['fiere2025'] for x in range(a, min(b, 364) + 1)}
assert len(giorni) == 105 and not any(212 <= x <= 242 for x in giorni), len(giorni)
m = {r[0]: r for r in D['mesi']}
assert 5.5 < m[4][1] / m[7][1] < 6.5 and m[7][2] > m[4][2]
anni = {r[0]: r for r in D['serie']}

h = monta(h, 'turisti',
    prima='<h2 id="da-dove">',
    statico_prima='<li><a href="#t-mappa">Nel 2025 le notti dall',
    statico=['<a href="#t-fiere">Nel 2025 c’è stata almeno una fiera aperta in 105 giorni su 365; ad agosto in nessuno</a>',
             '<a href="#t-fm">Luglio ha un sesto delle fiere di aprile, e più notti di turisti</a>'],
    limiti_prima="   '<b>Le Olimpiadi invernali.</b>",
    limiti=['<b>Fiere contate, non visitatori.</b> Il calendario della Regione non dice quanti visitatori ed espositori ha ogni fiera: il Salone del Mobile e una fiera piccola contano uguale. Le fiere che si tengono insieme (per esempio il Salone del Mobile ed Euroluce) sono contate come fiere diverse.',
            '<b>Il calendario delle fiere non è completo e ha righe doppie.</b> È quello dichiarato alla Regione. Mancano alcune edizioni che si sono tenute: per esempio il Micam di febbraio 2025, a Rho dal 23 al 25. Le righe identiche (Made in Steel compare due volte a ogni edizione) contano una volta sola. «L’Artigiano in fiera» c’è due volte nel 2025 perché dal 29 maggio al 2 giugno si è tenuta la prima edizione estiva. Una riga del 2020 che dura un anno intero è esclusa. Il 2027 è un calendario annunciato.',
            '<b>Fiere e notti.</b> Il confronto è sui totali del mese nel comune di Milano: non dice nulla dei singoli alberghi né delle notti a Rho e nei comuni intorno, dove pure dormono espositori e visitatori. La media dei mesi mette insieme il 2025, che conta anche gli affitti brevi privati, e gli anni prima.'],
    metodo_prima="   '<b>Calcoli.</b>",
    metodo=['<b>Fiere.</b> Righe del calendario regionale con località Rho o Milano. Una giornata di fiera è una fiera aperta per un giorno. Per ogni mese la media delle giornate di fiera e delle notti dei turisti nel 2016-2019 e nel 2022-2025. Il legame tra i dodici mesi è debole (correlazione %s, dove 1 è un legame perfetto e 0 nessuno); confrontando lo stesso mese in anni diversi (96 mesi) è %s.'
            % (('%.2f' % D['r_mesi']).replace('.', ','), ('%.2f' % D['r_scarti']).replace('.', ','))],
    parole_prima='<dt>Euro di oggi</dt>',
    parole='<dt>Giornata di fiera</dt><dd>Una fiera aperta per un giorno: tre fiere aperte insieme per due giorni fanno sei giornate di fiera.</dd>\n',
    file_li='<li><a href="data/fiere_per_anno.csv">Fiere a Rho e in città, anno per anno</a> e <a href="data/fiere_per_mese.csv">giornate di fiera e notti per mese</a></li>',
    fonte=' Calendario delle fiere internazionali, nazionali e regionali, 2016–2027: Regione Lombardia, <a href="https://dati.lombardia.it/d/evp6-cunn">dati.lombardia.it</a> (dataset evp6-cunn), licenza CC0 (pubblico dominio), scaricato il 22 dicembre 2026.',
    css='', alte={'ch-fiere': (618, 618), 'ch-fm': (330, 330)})
scrivi(PAG, h)
