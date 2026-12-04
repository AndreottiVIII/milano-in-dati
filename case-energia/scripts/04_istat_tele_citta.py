"""Teleriscaldamento: Milano e le altre grandi citta' presenti nei file ISTAT, per la pagina "Quanto consumano le case".
Uso: python -I -X utf8 04_istat_tele_citta.py <cartella progetto milano-in-dati>

FONTE (file locali, scaricati da ISTAT il 2 dicembre 2026, licenza CC BY 4.0; nessuna richiesta di dati online):
  istat_scarico_2026-12/raw/609_1_DF_DCCV_URBANENV_10__mi.csv          teleriscaldamento, comune di Milano (015146)
  istat_scarico_2026-12/raw/609_1_DF_DCCV_URBANENV_10__6terr_058091.csv teleriscaldamento, Torino 001272, Genova 010025,
                                                                        Bologna 037006, Firenze 048017, Roma 058091, Napoli 063049
  istat_scarico_2026-12/raw/22_315_DF_DCIS_POPORESBIL1_24__6terr_058091.csv  bilancio demografico delle sei citta' (BEG = residenti al 1 gennaio)
  istat_scarico_2026-12/raw/DF_DCSS_POPRES_SERIES_TV_1__4terr_015146.csv     residenti di Milano al 31 dicembre (censimento permanente)
  Etichette e note ufficiali (metadati letti da esploradati.istat.it il 4/12/2026, copie in case-energia/raw/istat_metadati/):
    INHACDIS     "abitanti serviti da teleriscaldamento"
    INHACDIS100  "abitanti serviti da teleriscaldamento - per 100 residenti"
    RESVOLM3     "volumetria residenziale servita da teleriscaldamento - metri cubi"
    TOTVOLM3     "volumetria totale servita da teleriscaldamento - metri cubi"
    TVOLM3INH    "volumetria totale servita da teleriscaldamento - metri cubi per abitante"
    Nota TIPO_DATO_AMB__INHACDIS_N1 (su INHACDIS e INHACDIS100): "I dati presenti nella tavola sono stime calcolate
    a partire dalla volumetria residenziale."

CHI CONTA TRA I "SERVITI"
  Non sono persone contate una per una: ISTAT stima gli abitanti serviti dai metri cubi di case allacciate.
  Il programma lo mostra: RESVOLM3 / INHACDIS = metri cubi di casa per abitante servito, fra 130 e 148 secondo citta' e anno.

METODO E CONTROLLI
  1. Il totale torna con i residenti: abitanti serviti / residenti medi dell'anno (media fra 1 gennaio e 31 dicembre) x 100
     deve dare la quota ISTAT entro l'arrotondamento (0,05 punti, piu' 0,02 di margine), per ogni citta' e ogni anno.
     I residenti vengono da file diversi da quello del teleriscaldamento (secondo file che conferma).
  2. Abitanti serviti <= residenti.
  3. TOTVOLM3 / residenti medi = TVOLM3INH (metri cubi per abitante) entro l'arrotondamento.
  4. Volumetria residenziale <= volumetria totale.
  5. I numeri di Milano sono identici a quelli gia' nella pagina (docs/case-energia/data/istat_energia.json).
  Mai sommate voci di livelli diversi; nessuna somma fra citta'.
Scrive docs/case-energia/data/teleriscaldamento_citta.json e teleriscaldamento_citta.csv."""
import sys, os, json, csv

R = sys.argv[1]
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'case-energia', 'data')
NOMI = {'015146': 'Milano', '001272': 'Torino', '010025': 'Genova', '037006': 'Bologna',
        '048017': 'Firenze', '058091': 'Roma', '063049': 'Napoli'}


def righe(nome):
    with open(os.path.join(RAW, nome), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


tel = {}  # (citta, codice) -> {anno: valore}
for nome in ('609_1_DF_DCCV_URBANENV_10__mi.csv', '609_1_DF_DCCV_URBANENV_10__6terr_058091.csv'):
    for r in righe(nome):
        if r['OBS_VALUE'] == '':
            continue
        tel.setdefault((r['REF_AREA'], r['DATA_TYPE']), {})[int(r['TIME_PERIOD'])] = float(r['OBS_VALUE'])

# residenti al 31 dicembre di ogni anno
dic = {}
for r in righe('22_315_DF_DCIS_POPORESBIL1_24__6terr_058091.csv'):
    if r['FREQ'] == 'A' and r['SEX'] == '9' and r['DATA_TYPE'] == 'BEG':
        dic[(r['REF_AREA'], int(r['TIME_PERIOD']) - 1)] = float(r['OBS_VALUE'])  # 1 gennaio a = 31 dicembre a-1
for r in righe('DF_DCSS_POPRES_SERIES_TV_1__4terr_015146.csv'):
    if r['REF_AREA'] == '015146':
        dic[('015146', int(r['TIME_PERIOD']))] = float(r['OBS_VALUE'])


def medi(c, a):
    return (dic[(c, a - 1)] + dic[(c, a)]) / 2


anni = sorted(tel[('015146', 'INHACDIS')])
citta = []
for c, n in NOMI.items():
    serie = []
    for a in anni:
        ab = tel[(c, 'INHACDIS')][a]
        pct = tel[(c, 'INHACDIS100')][a]
        rv, tv, tvi = tel[(c, 'RESVOLM3')][a], tel[(c, 'TOTVOLM3')][a], tel[(c, 'TVOLM3INH')][a]
        res = medi(c, a)
        mio = 100 * ab / res
        assert abs(mio - pct) <= 0.07, (n, a, mio, pct)                      # controllo 1
        assert ab <= res, (n, a)                                             # controllo 2
        assert abs(tv / res - tvi) <= 0.07, (n, a, tv / res, tvi)            # controllo 3
        assert rv <= tv, (n, a)                                              # controllo 4
        m3ab = rv / ab if ab else None
        serie.append({'a': a, 'ab': round(ab), 'pct': pct, 'm3ab_tot': tvi, 'res_quota': round(100 * rv / tv, 1) if tv else None,
                      'residenti_medi': round(res), 'm3_casa_per_servito': round(m3ab, 1) if m3ab else None})
        print(f'{n:8} {a}: serviti {ab:>9,.0f}  quota ISTAT {pct:>5}  rifatta {mio:6.2f}  residenti medi {res:>11,.0f}'
              f'  m3 totali/ab {tvi:>5} (rifatto {tv / res:6.2f})  m3 di casa per servito {m3ab or 0:6.1f}')
    citta.append({'cod': c, 'n': n, 'serie': serie})

# controllo 5: Milano uguale alla pagina
pag = json.load(open(os.path.join(OUT, 'istat_energia.json'), encoding='utf-8'))
mi = [x for x in citta if x['cod'] == '015146'][0]['serie']
for p, q in zip(pag['tele'], mi):
    assert (p['a'], p['ab'], p['pct']) == (q['a'], q['ab'], q['pct']), (p, q)
print('Milano: identico a istat_energia.json')

m3 = [s['m3_casa_per_servito'] for x in citta for s in x['serie'] if s['m3_casa_per_servito']]
ultimo = anni[-1]
m3u = [s['m3_casa_per_servito'] for x in citta for s in x['serie'] if s['a'] == ultimo and s['m3_casa_per_servito']]
print(f'metri cubi di casa per abitante servito: da {min(m3)} a {max(m3)} (tutti gli anni); nel {ultimo} da {min(m3u)} a {max(m3u)}')

citta.sort(key=lambda x: -x['serie'][-1]['pct'])
out = {'meta': {'fonte': "ISTAT, Dati ambientali nelle citta', teleriscaldamento (609_1_DF_DCCV_URBANENV_10) e bilancio demografico; scarico 2/12/2026",
                'anni': anni, 'mancanti': [a for a in range(anni[0], anni[-1] + 1) if a not in anni],
                'nota_istat': 'I dati presenti nella tavola sono stime calcolate a partire dalla volumetria residenziale.',
                'm3_casa_per_servito_ultimo': [min(m3u), max(m3u)]},
       'citta': citta}
with open(os.path.join(OUT, 'teleriscaldamento_citta.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'teleriscaldamento_citta.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['citta', 'anno', 'abitanti_serviti_stimati', 'serviti_ogni_100_residenti', 'm3_edifici_serviti_per_abitante', 'quota_m3_residenziali_pct'])
    for x in citta:
        for s in x['serie']:
            w.writerow([x['n'], s['a'], s['ab'], str(s['pct']).replace('.', ','), str(s['m3ab_tot']).replace('.', ','),
                        '' if s['res_quota'] is None else str(s['res_quota']).replace('.', ',')])
print('scritto', OUT)
