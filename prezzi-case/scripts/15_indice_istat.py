r"""Indice ISTAT dei prezzi delle abitazioni (IPAB): capitolo "Le case vendute davvero: l'indice ISTAT".
Fonti (tutte locali, nessuna richiesta online):
  - ISTAT, Prezzi delle abitazioni (IPAB), abitazioni acquistate dalle famiglie (CC BY 4.0), scarico del 2 dicembre 2026,
    in istat_scarico_2026-12\raw\:
      143_497_DF_DCSP_IPAB_6__4terr_015146.csv   trimestrali dal 2010, base 2025 = 100   (serie usata)
      143_497_DF_DCSP_IPAB_7__4terr_015146.csv   medie annue dal 2010, base 2025 = 100   (serie usata)
      143_497_DF_DCSP_IPAB_1__4terr_015146.csv   trimestrali 2010-2024, base 2015 = 100  (solo controllo)
      143_497_DF_DCSP_IPAB_3__4terr_015146.csv   pesi di case nuove ed esistenti, solo Italia
    Territori nel file: IT = Italia, ITC45 = provincia (citta' metropolitana) di Milano. Le altre grandi citta' non ci sono.
    MEASURE 4 = indice, 7 = variazione sullo stesso trimestre dell'anno prima. PURCHASES_DWELLINGS: ALL, NEW_DW, EXST_DW.
  - Inflazione: ISTAT, FOI senza tabacchi (00ST), Italia, mensile raccordato 2025 = 100: prezzi-case\pulito\foi_mensile.csv,
    la stessa serie che la pagina usa per gli "euro di oggi" (la crea 03_istat_foi.py dai CSV ISTAT).
    Controllo con lo scarico ISTAT: 169_750_DF_DCSP_FOI2B2025_1 e 169_746_DF_DCSP_FOI2B2015_1 (medie annue).
  - Quotazioni OMI: docs\prezzi-case\data\serie_zone.csv (gia' nella pagina): prezzo di mezzo di ogni zona per semestre.
    Si usano le 31 zone che esistono dal 2014 con gli stessi confini (presenti in tutti i semestri), in euro di allora.
Metodo:
  - ogni serie IPAB e' divisa per la sua media annua 2015 (file _7) e moltiplicata per 100: 2015 = 100.
  - inflazione tolta: indice del trimestre / media dei 3 mesi del FOI; poi 2015 = 100. Per l'anno: media annua / FOI annuo.
  - quotazioni: mediana delle 31 zone in ogni semestre, divisa per la media dei due semestri 2015.
  - le crescite del titolo e delle note usano le MEDIE ANNUE (2015 e 2025), non un solo trimestre.
Controlli (il programma si ferma se non tornano):
  1. media dei 4 trimestri (_6) = media annua pubblicata (_7), scarto <= 0,06, per ogni anno 2010-2025, area e tipo;
  2. secondo file: la crescita 2015-2024 nella vecchia base 2015 (_1) coincide con quella nella base 2025 (scarto <= 0,5 punti;
     per le case nuove <= 1 punto, perche' l'ISTAT le ha riviste un po' nel passaggio di base);
  3. FOI: la media annua 2015/2025 della serie mensile coincide con il rapporto delle medie annue ISTAT dello scarico;
  4. quotazioni: 31 zone in ogni semestre dal 2014/2 al 2026/1.
Uscite NUOVE in docs\prezzi-case\data\: indice_istat_trimestri.csv, indice_istat_pagina.json
Uso: python -I -X utf8 15_indice_istat.py <cartella milano-in-dati>
"""
import sys, os, csv, json, statistics

R = sys.argv[1]
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'prezzi-case', 'data')
AREE = {'ITC45': 'mi', 'IT': 'it'}
TIPI = {'ALL': '', 'NEW_DW': '_nuove', 'EXST_DW': '_esistenti'}


def leggi(nome):
    with open(os.path.join(RAW, nome), encoding='utf-8') as f:
        return list(csv.DictReader(f))


def serie(nome, misura='4'):
    """{(area, tipo): {periodo: (valore, stato)}}"""
    out = {}
    for r in leggi(nome):
        if r['MEASURE'] == misura and r['OBS_VALUE'] != '':
            out.setdefault((r['REF_AREA'], r['PURCHASES_DWELLINGS']), {})[r['TIME_PERIOD']] = (float(r['OBS_VALUE']), r['OBS_STATUS'])
    return out


Q = serie('143_497_DF_DCSP_IPAB_6__4terr_015146.csv')
A = serie('143_497_DF_DCSP_IPAB_7__4terr_015146.csv')
YOY = serie('143_497_DF_DCSP_IPAB_6__4terr_015146.csv', '7')
Q15 = serie('143_497_DF_DCSP_IPAB_1__4terr_015146.csv')
assert set(Q) == {(a, t) for a in AREE for t in TIPI}, sorted(Q)

# ---------- controllo 1: media dei trimestri = media annua ----------
mx1 = 0
for k, s in Q.items():
    for anno in range(2010, 2026):
        v = [s['%d-Q%d' % (anno, t)][0] for t in range(1, 5)]
        d = abs(sum(v) / 4 - A[k][str(anno)][0])
        mx1 = max(mx1, d)
        assert d <= 0.06, (k, anno, sum(v) / 4, A[k][str(anno)])
print('controllo 1: media dei trimestri = media annua, scarto massimo %.3f' % mx1)

# ---------- controllo 2: base 2015 contro base 2025 ----------
mx2 = 0
for k, s in Q15.items():
    a15 = sum(s['2015-Q%d' % t][0] for t in range(1, 5)) / 4
    a24 = sum(s['2024-Q%d' % t][0] for t in range(1, 5)) / 4
    g_old = a24 / a15 * 100
    g_new = A[k]['2024'][0] / A[k]['2015'][0] * 100
    mx2 = max(mx2, abs(g_old - g_new))
    print('  %s %s: 2024 su 2015 = %.1f (base 2015) / %.1f (base 2025)' % (k[0], k[1], g_old, g_new))
    # le case totali devono tornare entro mezzo punto; le nuove (poche vendite, riviste di piu') entro un punto
    assert abs(g_old - g_new) <= (0.5 if k[1] != 'NEW_DW' else 1.0), (k, g_old, g_new)
print('controllo 2: crescita 2015-2024 nella base 2015 e nella base 2025, scarto massimo %.2f punti' % mx2)

# ---------- inflazione ----------
FOI = {}
with open(os.path.join(R, 'prezzi-case', 'pulito', 'foi_mensile.csv'), encoding='utf-8') as f:
    for r in csv.DictReader(f):
        FOI[r['mese']] = float(r['indice_raccordato_2025_100'])


def foi_q(p):
    a, t = int(p[:4]), int(p[-1])
    m = ['%d-%02d' % (a, 3 * (t - 1) + i) for i in (1, 2, 3)]
    return sum(FOI[x] for x in m) / 3 if all(x in FOI for x in m) else None


def foi_a(anno):
    m = ['%d-%02d' % (anno, i) for i in range(1, 13)]
    return sum(FOI[x] for x in m) / 12


# controllo 3: con le medie annue ISTAT dello scarico (FOI senza tabacchi, Italia)
fa = {}
for nome in ('169_750_DF_DCSP_FOI2B2025_1__4terr_015146.csv', '169_746_DF_DCSP_FOI2B2015_1__4terr_015146.csv'):
    for r in leggi(nome):
        if r['REF_AREA'] == 'IT' and r['ECOICOP_2' if 'ECOICOP_2' in r else 'E_COICOP_REV_ISTAT'] == '00ST' and r['MEASURE'] == '4':
            fa[(r['DATA_TYPE'], r['TIME_PERIOD'])] = float(r['OBS_VALUE'])
# base 2015 (codice 56): 2025 / 2016; serie mensile raccordata: 2025 / 2016
g_ist = fa[('56', '2025')] / fa[('56', '2016')]
g_men = foi_a(2025) / foi_a(2016)
assert abs(g_ist - g_men) < 0.003, (g_ist, g_men)
# 2015 nella base 2010 (codice 12) contro il 2016 nella base 2015: il raccordo dell'anno 2015 = 100
g_ist2 = fa[('56', '2016')] / 100
g_men2 = foi_a(2016) / foi_a(2015)
assert abs(g_ist2 - g_men2) < 0.003, (g_ist2, g_men2)
print('controllo 3: FOI 2016-2025 %.4f (ISTAT) / %.4f (serie mensile); 2015-2016 %.4f / %.4f' % (g_ist, g_men, g_ist2, g_men2))

# ---------- quotazioni OMI: 31 zone stabili ----------
zs = {}
with open(os.path.join(OUT, 'serie_zone.csv'), encoding='utf-8') as f:
    for r in csv.DictReader(f):
        zs.setdefault(r['zona_ultimo_semestre'], {})[r['semestre']] = float(r['prezzo_nominale_eur_m2'])
sem = sorted({s for z in zs.values() for s in z})
stabili = [z for z, v in zs.items() if all(s in v for s in sem)]
assert len(stabili) == 31 and sem[0] == '2014/2' and sem[-1] == '2026/1', (len(stabili), sem[0], sem[-1])
omi = {s: statistics.median(zs[z][s] for z in stabili) for s in sem}
omi15 = (omi['2015/1'] + omi['2015/2']) / 2
print('controllo 4: 31 zone in tutti i semestri dal %s al %s; mediana 2015 = %.1f euro/m2' % (sem[0], sem[-1], omi15))


# ---------- serie 2015 = 100 ----------
def base15(k):
    return A[k]['2015'][0]


f15 = foi_a(2015)
per = sorted(Q[('IT', 'ALL')])
righe = []
for p in per:
    r = {'p': p, 'prov': Q[('ITC45', 'ALL')][p][1] == 'p'}
    for a, ka in AREE.items():
        for t, kt in TIPI.items():
            r[ka + kt] = round(Q[(a, t)][p][0] / base15((a, t)) * 100, 1)
        fq = foi_q(p)
        r[ka + '_reale'] = round(Q[(a, 'ALL')][p][0] / fq / (base15((a, 'ALL')) / f15) * 100, 1) if fq else None
    righe.append(r)


def cresc(a, t, y0, y1, reale=False):
    v0, v1 = A[(a, t)][str(y0)][0], A[(a, t)][str(y1)][0]
    if reale:
        v0, v1 = v0 / foi_a(y0), v1 / foi_a(y1)
    return round(v1 / v0 - 1, 4)


def omi_a(y):
    return (omi['%d/1' % y] + omi['%d/2' % y]) / 2


ipab_a = {y: A[('ITC45', 'ALL')][str(y)][0] for y in range(2010, 2026)}
pesi = {}
for r in leggi('143_497_DF_DCSP_IPAB_3__4terr_015146.csv'):
    if r['PURCHASES_DWELLINGS'] == 'NEW_DW':
        pesi[r['TIME_PERIOD']] = float(r['OBS_VALUE'])
ult = per[-1]
sintesi = {
    'anni': [2015, 2025],
    'mi': cresc('ITC45', 'ALL', 2015, 2025), 'it': cresc('IT', 'ALL', 2015, 2025),
    'mi_reale': cresc('ITC45', 'ALL', 2015, 2025, True), 'it_reale': cresc('IT', 'ALL', 2015, 2025, True),
    'foi': round(foi_a(2025) / foi_a(2015) - 1, 4),
    'mi_2010_2015': cresc('ITC45', 'ALL', 2010, 2015), 'it_2010_2015': cresc('IT', 'ALL', 2010, 2015),
    'mi_2010_2025': cresc('ITC45', 'ALL', 2010, 2025), 'it_2010_2025': cresc('IT', 'ALL', 2010, 2025),
    'mi_nuove': cresc('ITC45', 'NEW_DW', 2015, 2025), 'mi_esistenti': cresc('ITC45', 'EXST_DW', 2015, 2025),
    'it_nuove': cresc('IT', 'NEW_DW', 2015, 2025), 'it_esistenti': cresc('IT', 'EXST_DW', 2015, 2025),
    'mi_nuove_2010_2015': cresc('ITC45', 'NEW_DW', 2010, 2015), 'mi_esistenti_2010_2015': cresc('ITC45', 'EXST_DW', 2010, 2015),
    'peso_nuove_it': {'2015': pesi['2015'], '2025': pesi['2025']},
    'omi': round(omi_a(2025) / omi15 - 1, 4), 'omi_eur': [omi15, omi_a(2025)], 'omi_zone': len(stabili),
    'omi_2015_2021': round(omi_a(2021) / omi15 - 1, 4), 'ipab_2015_2021': round(ipab_a[2021] / ipab_a[2015] - 1, 4),
    'omi_2021_2025': round(omi_a(2025) / omi_a(2021) - 1, 4), 'ipab_2021_2025': round(ipab_a[2025] / ipab_a[2021] - 1, 4),
    'ultimo': {'p': ult, 'prov': Q[('ITC45', 'ALL')][ult][1] == 'p',
               'mi_su_anno': YOY[('ITC45', 'ALL')][ult][0], 'it_su_anno': YOY[('IT', 'ALL')][ult][0]},
}
# controllo di coerenza: la variazione sull'anno pubblicata torna con gli indici (arrotondamenti a un decimale)
p4 = '%d-Q%s' % (int(ult[:4]) - 1, ult[-1])
calc = (Q[('ITC45', 'ALL')][ult][0] / Q[('ITC45', 'ALL')][p4][0] - 1) * 100
assert abs(calc - sintesi['ultimo']['mi_su_anno']) < 0.2, (calc, sintesi['ultimo'])

pagina = {
    'fonte': 'ISTAT, Prezzi delle abitazioni (IPAB), abitazioni acquistate dalle famiglie, CC BY 4.0, scarico del 2 dicembre 2026. '
             'Indici riportati a 2015 = 100 (media annua). Inflazione: ISTAT, FOI senza tabacchi, Italia. Quotazioni: Agenzia delle Entrate, OMI (CC BY 4.0), '
             'mediana delle 31 zone di Milano con gli stessi confini dal 2014, euro di allora.',
    'trimestri': righe,
    'quotazioni': [{'s': s, 'eur': omi[s], 'v': round(omi[s] / omi15 * 100, 1)} for s in sem],
    'sintesi': sintesi,
}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'indice_istat_pagina.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(pagina, f, ensure_ascii=False, separators=(',', ':'))
campi = ['p', 'prov', 'mi', 'mi_nuove', 'mi_esistenti', 'mi_reale', 'it', 'it_nuove', 'it_esistenti', 'it_reale']
nomi = ['trimestre', 'provvisorio', 'milano_provincia', 'milano_nuove', 'milano_esistenti', 'milano_inflazione_tolta',
        'italia', 'italia_nuove', 'italia_esistenti', 'italia_inflazione_tolta']
with open(os.path.join(OUT, 'indice_istat_trimestri.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(nomi)
    for r in righe:
        w.writerow([('si' if r[c] else '') if c == 'prov' else ('' if r[c] is None else r[c]) for c in campi])
print(json.dumps(sintesi, ensure_ascii=False, indent=1))
