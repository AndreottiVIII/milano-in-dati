"""Turisti, passo 11: alberghi e posti letto per categoria (stelle) nel comune di Milano, 2013-2025.
Uso: python -I -X utf8 turisti/scripts/11_alberghi_categorie.py      (dalla radice del repo, o con il percorso del repo come argomento)

FONTE
  ISTAT, "Capacita' degli esercizi ricettivi" (dataflow 122_54_DF_DCSC_TUR_1, dati annuali per comune), licenza CC BY 4.0.
  File CSV scaricati il 2 dicembre 2026 dal servizio SDMX dell'ISTAT in istat_scarico_2026-12/raw/
  (qui si leggono soltanto, nessuna richiesta in rete):
    - 122_54_DF_DCSC_TUR_1__mi.csv            solo il comune di Milano (file principale);
    - 122_54_DF_DCSC_TUR_1__4terr_015146.csv  comune, Citta' metropolitana, Lombardia, Italia (secondo file, per il controllo).
  Codice del comune: 015146.

METODO
  Alberghi = voce HOTELLIKE (esercizi alberghieri, attivita' 55.1). Le categorie sono 1, 2, 3, 4 e 5 stelle (5 stelle
  comprende il 5 stelle lusso) e le residenze turistico-alberghiere (RES): la loro somma e' il totale degli alberghi.
  Per ogni categoria e anno: numero di esercizi (NUM_EST), posti letto (BEDS), camere (BED_RMS).
  La serie per categoria e' quella con attivita' 551, dal 2013 al 2025. Prima del 2013 l'ISTAT pubblica le categorie
  con un altro codice di attivita' (551_553): non si mescolano e non si usano.
  Altri esercizi = voce OTHER con attivita' 552_553 (case e appartamenti per vacanze, B&B, ostelli, campeggi, agriturismi,
  case per ferie...). Nel 2025 il loro numero triplica (9.442 -> 29.973) per il nuovo codice nazionale degli alloggi:
  il 2025 e' scritto a parte (voce "altri_esercizi_2025") e la pagina non lo usa come crescita.

CONTROLLI (il programma si ferma se uno non torna)
  1. Ogni anno: 1+2+3+4+5 stelle + residenze = totale alberghi, per esercizi, posti letto, camere e bagni.
  2. Ogni anno: alberghi + altri esercizi = totale degli esercizi (ALL, 551_553), per esercizi e posti letto.
  3. Ogni anno: la somma delle voci degli altri esercizi (B&B, case vacanza, ostelli...) = altri esercizi.
  4. Secondo file: per il comune ogni valore del file a 4 territori e' uguale al file del solo comune.
  5. Ogni categoria e anno: Citta' metropolitana >= comune (il comune sta dentro la Citta' metropolitana).

Output: docs/turisti/data/alberghi.json (file nuovo: non sostituisce nessun file della pagina).
"""
import json, os, sys
import pandas as pd

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(ROOT, 'docs', 'turisti', 'data', 'alberghi.json')
ANNI = [str(a) for a in range(2013, 2026)]
CAT = [('5_5P_STARSHOTELS', '5'), ('4_STARSHOTELS', '4'), ('3_STARSHOTELS', '3'), ('2_STARSHOTELS', '2'),
       ('1_STARSHOTELS', '1'), ('RES', 'res')]
ALTRI = ['BNB', 'CAMP_VILL', 'DWELLINGS', 'FARMHOUSES', 'HOMES', 'HOSTELS', 'MNTREF', 'OTHERACCNEC']
K = ['REF_AREA', 'DATA_TYPE', 'TYPE_ACCOMMODATION', 'ECON_ACTIVITY_NACE_2007', 'SIZE_BY_NUMBER_ROOMS', 'TIME_PERIOD']


def leggi(nome):
    d = pd.read_csv(os.path.join(RAW, nome), dtype=str, usecols=K + ['OBS_VALUE'])
    d['OBS_VALUE'] = pd.to_numeric(d['OBS_VALUE'], errors='coerce')
    assert not d.duplicated(K).any(), nome
    return d


mi = leggi('122_54_DF_DCSC_TUR_1__mi.csv')
q4 = leggi('122_54_DF_DCSC_TUR_1__4terr_015146.csv')
assert set(mi.REF_AREA) == {'015146'}
V = mi[mi.SIZE_BY_NUMBER_ROOMS == 'TOT'].set_index(['DATA_TYPE', 'TYPE_ACCOMMODATION', 'ECON_ACTIVITY_NACE_2007', 'TIME_PERIOD']).OBS_VALUE


def v(dt, tipo, nace, anno, zero=False):
    x = V.get((dt, tipo, nace, anno))
    if x is None or pd.isna(x):
        assert zero, (dt, tipo, nace, anno)
        return 0
    assert x == int(x)
    return int(x)


# ---------- controlli ----------
n = {'c1': 0, 'c2': 0, 'c3': 0, 'c4': 0, 'c5': 0}
for a in ANNI:
    for dt in ['NUM_EST', 'BEDS', 'BED_RMS', 'BTH_RMS']:
        s = sum(v(dt, c, '551', a) for c, _ in CAT)
        assert s == v(dt, 'HOTELLIKE', '551', a), ('categorie = alberghi', dt, a, s)
        n['c1'] += 1
    for dt in ['NUM_EST', 'BEDS']:
        assert v(dt, 'HOTELLIKE', '551', a) + v(dt, 'OTHER', '552_553', a) == v(dt, 'ALL', '551_553', a), ('alberghi + altri = tutti', dt, a)
        n['c2'] += 1
        s = sum(v(dt, x, '552_553', a, zero=True) for x in ALTRI)
        assert s == v(dt, 'OTHER', '552_553', a), ('voci altri = altri', dt, a, s)
        n['c3'] += 1
# secondo file: comune nel file a 4 territori = file del solo comune (NaN uguale a NaN)
x4 = q4[q4.REF_AREA == '015146'].set_index(K).OBS_VALUE
xm = mi.set_index(K).OBS_VALUE
assert set(x4.index) == set(xm.index), 'righe diverse tra i due file'
x4 = x4.reindex(xm.index)
assert ((x4 == xm) | (x4.isna() & xm.isna())).all(), 'valori diversi tra i due file'
n['c4'] = int(xm.notna().sum())
cm = q4[(q4.REF_AREA == 'ITC45') & (q4.SIZE_BY_NUMBER_ROOMS == 'TOT') & (q4.ECON_ACTIVITY_NACE_2007 == '551')].set_index(['DATA_TYPE', 'TYPE_ACCOMMODATION', 'TIME_PERIOD']).OBS_VALUE
for a in ANNI:
    for dt in ['NUM_EST', 'BEDS']:
        for c, _ in CAT + [('HOTELLIKE', 'tot')]:
            assert cm[(dt, c, a)] >= v(dt, c, '551', a), ('CM >= comune', dt, c, a)
            n['c5'] += 1

# ---------- dati ----------
cat = {}
for c, k in CAT + [('HOTELLIKE', 'tot')]:
    cat[k] = {'alberghi': [v('NUM_EST', c, '551', a) for a in ANNI],
              'posti_letto': [v('BEDS', c, '551', a) for a in ANNI],
              'camere': [v('BED_RMS', c, '551', a) for a in ANNI]}
A24 = ANNI[:-1]
out = {
    'nota': 'Capacita\' degli esercizi ricettivi del comune di Milano (ISTAT). Ogni lista segue "anni". '
            'Chiavi: 5, 4, 3, 2, 1 = stelle (5 comprende il 5 stelle lusso); res = residenze turistico-alberghiere; '
            'tot = tutti gli alberghi (somma delle categorie). altri_esercizi = fuori dagli alberghi, solo fino al 2024: '
            'il 2025 e\' a parte perche\' cambia il conteggio (nuovo codice nazionale degli alloggi).',
    'anni': [int(a) for a in ANNI],
    'categorie': cat,
    'altri_esercizi': {'anni': [int(a) for a in A24],
                       'esercizi': [v('NUM_EST', 'OTHER', '552_553', a) for a in A24],
                       'posti_letto': [v('BEDS', 'OTHER', '552_553', a) for a in A24]},
    'altri_esercizi_2025': {'esercizi': v('NUM_EST', 'OTHER', '552_553', '2025'), 'posti_letto': v('BEDS', 'OTHER', '552_553', '2025'),
                            'avviso': 'non confrontabile con gli anni prima'},
    'citta_metropolitana_5_stelle': {'alberghi': [int(cm[('NUM_EST', '5_5P_STARSHOTELS', a)]) for a in ANNI],
                                     'posti_letto': [int(cm[('BEDS', '5_5P_STARSHOTELS', a)]) for a in ANNI]},
    'controlli': {
        'categorie_uguale_totale_alberghi': n['c1'],
        'alberghi_piu_altri_uguale_tutti': n['c2'],
        'voci_altri_uguale_altri': n['c3'],
        'secondo_file_4_territori_uguale_valori': n['c4'],
        'citta_metropolitana_maggiore_o_uguale': n['c5'],
        'esito': 'tutti i controlli tornano',
    },
    'fonte': 'ISTAT, Capacita\' degli esercizi ricettivi, 122_54_DF_DCSC_TUR_1 (CC BY 4.0), scaricato il 2 dicembre 2026',
    'generato_da': 'turisti/scripts/11_alberghi_categorie.py',
}
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    f.write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))

# riepilogo a schermo
c5, t = cat['5'], cat['tot']
print('5 stelle: alberghi', c5['alberghi'][0], '->', c5['alberghi'][-1], '| posti letto', c5['posti_letto'][0], '->', c5['posti_letto'][-2], '(2024) ->', c5['posti_letto'][-1], '(2025)')
print('5 stelle camere 2024 -> 2025:', c5['camere'][-2], '->', c5['camere'][-1],
      '| letti per camera', round(c5['posti_letto'][-2] / c5['camere'][-2], 2), round(c5['posti_letto'][-1] / c5['camere'][-1], 2))
print('tutti gli alberghi:', t['alberghi'][0], '->', t['alberghi'][-1], '| posti letto', t['posti_letto'][0], '->', t['posti_letto'][-1])
print('controlli:', out['controlli'])
print('scritto', OUT, os.path.getsize(OUT), 'byte')
