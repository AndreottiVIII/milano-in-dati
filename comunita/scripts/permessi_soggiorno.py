"""Nuovi permessi di soggiorno dei cittadini non comunitari, provincia di Milano, 2018-2025.
Fonte: ISTAT, IstatData, dataflow 29_348_DF_DCIS_PERMSOGG1_12 (permessi rilasciati nell'anno, tipo INFLNONEU),
copia scaricata il 30/11/2026 in comunita/raw/istat_permessi/permessi_rilasciati.csv (non fidata: solo lettura, nessun codice eseguito).
La copia ha SOLO: territorio ITC45 (Milano), nuovi permessi dell'anno, sesso, motivo (lavoro, famiglia, studio,
asilo e protezione, altro), fasce di eta' (solo 2025). Mancano: permessi validi al 1 gennaio, paese di cittadinanza, altre province.
Scrive (file nuovi, non tocca quelli esistenti):
  docs/comunita/data/permessi_milano.json            (usato dalla pagina)
  docs/comunita/data/permessi_milano_motivo_sesso.csv  (anno, sesso, motivo, nuovi permessi)
  docs/comunita/data/permessi_milano_eta_2025.csv      (fascia di eta', sesso, nuovi permessi nel 2025)
Controlli: la somma dei motivi e' il totale; maschi + femmine = totale; le fasce di eta' sommano al totale 2025.
Uso: python -I -X utf8 comunita/scripts/permessi_soggiorno.py"""
import csv, json, os, sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(R, 'comunita', 'raw', 'istat_permessi', 'permessi_rilasciati.csv')
OUT = os.path.join(R, 'docs', 'comunita', 'data')

MOTIVI = [('WK', 'lavoro'), ('FAM', 'famiglia'), ('STD', 'studio'), ('ALL1', 'asilo'), ('OTH1', 'altro')]
SESSI = {'1': 'm', '2': 'f', '9': 't'}
ETA = ['Y_UN17', 'Y18-24', 'Y25-29', 'Y30-34', 'Y35-39', 'Y40-44', 'Y45-49', 'Y50-54', 'Y55-59', 'Y_GE60']
ETA_ETICHETTA = {'Y_UN17': 'fino a 17 anni', 'Y18-24': '18-24', 'Y25-29': '25-29', 'Y30-34': '30-34', 'Y35-39': '35-39',
                 'Y40-44': '40-44', 'Y45-49': '45-49', 'Y50-54': '50-54', 'Y55-59': '55-59', 'Y_GE60': '60 e più'}

d = {}
for r in csv.DictReader(open(SRC, encoding='utf-8')):
    assert r['REF_AREA'] == 'ITC45' and r['DATA_TYPE'] == 'INFLNONEU' and r['TYPE_RES_PERMIT'] == 'TOTAL'
    d[(SESSI[r['SEX']], r['TYPE_RES_PERMIT_REASON'], r['AGE'], int(r['TIME_PERIOD']))] = int(r['OBS_VALUE'])

anni = sorted({k[3] for k in d if k[2] == 'TOTAL'})
out = {'anni': anni, 'territorio': 'Milano (codice ISTAT ITC45)'}
for s in 'mft':
    out[s] = {'totale': [d[(s, 'ALL', 'TOTAL', a)] for a in anni]}
    for c, n in MOTIVI:
        out[s][n] = [d[(s, c, 'TOTAL', a)] for a in anni]

# controlli
for i, a in enumerate(anni):
    for s in 'mft':
        somma = sum(out[s][n][i] for _, n in MOTIVI)
        assert somma == out[s]['totale'][i], (a, s, somma, out[s]['totale'][i])
    for n in ['totale'] + [n for _, n in MOTIVI]:
        assert out['m'][n][i] + out['f'][n][i] == out['t'][n][i], (a, n)

eta = {'etichette': [ETA_ETICHETTA[e] for e in ETA]}
for s in 'mft':
    eta[s] = [d[(s, 'ALL', e, 2025)] for e in ETA]
    assert sum(eta[s]) == out[s]['totale'][anni.index(2025)], ('eta', s)
out['eta2025'] = eta

os.makedirs(OUT, exist_ok=True)
json.dump(out, open(os.path.join(OUT, 'permessi_milano.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

with open(os.path.join(OUT, 'permessi_milano_motivo_sesso.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['anno', 'sesso', 'motivo', 'nuovi_permessi'])
    for i, a in enumerate(anni):
        for s, sn in (('m', 'uomini'), ('f', 'donne'), ('t', 'tutti')):
            for n in ['totale'] + [n for _, n in MOTIVI]:
                w.writerow([a, sn, n, out[s][n][i]])
with open(os.path.join(OUT, 'permessi_milano_eta_2025.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['fascia_eta', 'uomini', 'donne', 'tutti'])
    for i, e in enumerate(eta['etichette']):
        w.writerow([e, eta['m'][i], eta['f'][i], eta['t'][i]])

t = out['t']
i25, i24, i19 = anni.index(2025), anni.index(2024), anni.index(2019)
print('anni', anni)
print('totale', t['totale'])
print('2025 su 2024: %+.1f%%; 2025 su 2019: %+.1f%%; 2020 su 2019: %+.1f%%' % (
    100 * (t['totale'][i25] / t['totale'][i24] - 1), 100 * (t['totale'][i25] / t['totale'][i19] - 1),
    100 * (t['totale'][anni.index(2020)] / t['totale'][i19] - 1)))
print('controlli superati')
