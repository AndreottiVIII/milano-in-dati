r"""Dati del capitolo «Case care e paghe alte: chi resta fuori» della pagina «Chi arriva e chi lascia Milano» (arrivi-partenze).
Rifà da capo le scoperte 6 e 7 di istat_scarico_2026-12\analisi\correlazioni\CORRELAZIONI.md.

Fonti (tutte locali, nessuna richiesta online): ISTAT, scarico del 2 dicembre 2026, istat_scarico_2026-12\raw\, CC BY 4.0.
  - 143_497_DF_DCSP_IPAB_7__4terr_015146.csv  indice dei prezzi delle abitazioni acquistate dalle famiglie, medie annue,
    base 2025 = 100, MEASURE 4 = indice, PURCHASES_DWELLINGS ALL = tutte le case. Territori: IT, ITC45 (provincia di Milano).
  - 143_497_DF_DCSP_IPAB_6__4terr_015146.csv  lo stesso indice per trimestre (solo controllo).
  - 22_293_DF_DCIS_INDDEMOG1_1__4terr_015146.csv e __15terr_058091.csv  indicatori demografici:
    NMIGRATEIN = tasso migratorio interno (iscritti da altri comuni d'Italia meno cancellati per altri comuni, ogni 1.000 residenti),
    NMIGRATEAB = tasso migratorio con l'estero, TMIGRATE = tasso migratorio totale. Per l'Italia NMIGRATEIN vale 0 ogni anno.
    Per una provincia il «tasso interno» conta solo gli spostamenti con comuni FUORI dalla provincia: i traslochi tra Milano e
    l'hinterland non ci sono.
  - 533_957_DF_DCSC_RACLI_15__4terr_015146.csv e __15terr_058091.csv  paga oraria lorda dei dipendenti delle imprese private,
    HOUWAG_ENTEMP_MED_MI = mediana, CONTARCTUAL_OCCUPATION 99 = tutte le qualifiche, per provincia del posto di lavoro.
  - 533_957_DF_DCSC_RACLI_10__*  la stessa paga per paese di nascita: COUNTRY_BIRTH WORLD deve dare gli stessi valori (controllo).
  - 22_289_DF_DCIS_POPRES1_1__ITC45_ITC4_IT.csv  residenti al 1° gennaio, provincia di Milano (per passare da «ogni 1.000» a persone).

Metodo.
  Scoperta 6 (una provincia, 16 anni, 2010-2025): indice delle case riportato a 2015 = 100 (diviso la media 2015) accanto al
  tasso migratorio interno. Correlazione di Pearson sui livelli, con la prova «tolgo un anno», di Spearman, senza la tendenza
  lineare (residui di una retta sul tempo per tutte e due le serie) e sulle variazioni da un anno all'altro (indice: punti;
  saldo: per mille), anche qui togliendo un anno. Si parte dal 2010 perché l'indice ISTAT inizia nel 2010 e perché da allora
  Monza e Brianza è provincia a sé (la provincia di Milano ha i confini di oggi).
  Scoperta 7 (10 province, un momento): paga oraria mediana 2023 (ultimo anno RACLI) e media del tasso migratorio interno
  2023-2025. Retta dei minimi quadrati sulle nove province senza Milano, Milano «attesa» = valore della retta alla paga di Milano.
  Prova «tolgo una provincia» sulle nove. Stesso conto per il periodo 2015-2019 con la paga del 2017 (anno di mezzo).
  Persone: (attesa - vera) / 1000 * residenti medi della provincia al 1° gennaio 2023-2025.

Controlli (il programma si ferma se uno non torna):
  1. il tasso interno dell'Italia è 0 in ogni anno (è un saldo interno: si annulla);
  2. tasso interno + tasso estero = tasso totale entro 0,15 per mille (provincia di Milano, 2010-2025) -- se lo scarto è più
     grande, il controllo stampa lo scarto e si ferma;
  3. secondo file: la media dei quattro trimestri (IPAB_6) coincide con la media annua (IPAB_7) entro 0,06;
  4. secondo file: la paga di RACLI_15 (tutte le qualifiche) coincide con RACLI_10 (tutti i paesi di nascita) per le 10 province
     e tutti gli anni;
  5. la crescita dell'indice 2015-2025 coincide con quella già pubblicata nella pagina prezzi-case (indice_istat_pagina.json).

Uscite in docs\arrivi-partenze\data\: case_paghe_saldo.json (letto dalla pagina) e case_paghe_saldo.csv (da scaricare).
Uso: python -I -X utf8 popolazione\scripts\ap3_case_paghe_saldo.py
"""
import csv, json, os
import numpy as np
from scipy import stats

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'arrivi-partenze', 'data')
P10 = [('ITC45', 'Milano'), ('IT108', 'Monza e Brianza'), ('ITD55', 'Bologna'), ('ITC46', 'Bergamo'), ('ITC47', 'Brescia'),
       ('ITC11', 'Torino'), ('ITE43', 'Roma'), ('ITC33', 'Genova'), ('ITE14', 'Firenze'), ('ITF33', 'Napoli')]
ANNI = list(range(2010, 2026))


def leggi(nome):
    with open(os.path.join(RAW, nome), encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def r_(a, b):
    return float(stats.pearsonr(a, b)[0])


def loo(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = [r_(np.delete(a, i), np.delete(b, i)) for i in range(len(a))]
    return [round(min(v), 2), round(max(v), 2)]


# ---------- indice dei prezzi delle case ----------
ip = {}
for r in leggi('143_497_DF_DCSP_IPAB_7__4terr_015146.csv'):
    if r['MEASURE'] == '4' and r['PURCHASES_DWELLINGS'] == 'ALL' and r['OBS_VALUE']:
        ip.setdefault(r['REF_AREA'], {})[int(r['TIME_PERIOD'])] = float(r['OBS_VALUE'])
q = {}
for r in leggi('143_497_DF_DCSP_IPAB_6__4terr_015146.csv'):
    if r['MEASURE'] == '4' and r['PURCHASES_DWELLINGS'] == 'ALL' and r['OBS_VALUE']:
        q.setdefault((r['REF_AREA'], int(r['TIME_PERIOD'][:4])), []).append(float(r['OBS_VALUE']))
for (a, y), v in q.items():  # controllo 3
    if len(v) == 4 and y in ip.get(a, {}):
        assert abs(sum(v) / 4 - ip[a][y]) <= 0.06, ('IPAB_6 contro IPAB_7', a, y, sum(v) / 4, ip[a][y])
casa = {y: ip['ITC45'][y] / ip['ITC45'][2015] * 100 for y in ANNI}
casa_it = {y: ip['IT'][y] / ip['IT'][2015] * 100 for y in ANNI}
pub = json.load(open(os.path.join(R, 'docs', 'prezzi-case', 'data', 'indice_istat_pagina.json'), encoding='utf-8'))['sintesi']['mi']
assert abs(casa[2025] / 100 - 1 - pub) < 0.0005, ('crescita 2015-2025 diversa da prezzi-case', casa[2025], pub)  # controllo 5

# ---------- tassi migratori ----------
dm = {}
for fn in ('22_293_DF_DCIS_INDDEMOG1_1__4terr_015146.csv', '22_293_DF_DCIS_INDDEMOG1_1__15terr_058091.csv'):
    for r in leggi(fn):
        if r['DATA_TYPE'] in ('NMIGRATEIN', 'NMIGRATEAB', 'TMIGRATE') and r['OBS_VALUE'] != '':
            dm[(r['REF_AREA'], r['DATA_TYPE'], int(r['TIME_PERIOD']))] = float(r['OBS_VALUE'])
for y in range(2002, 2026):  # controllo 1
    assert dm[('IT', 'NMIGRATEIN', y)] == 0, ('Italia, saldo interno non zero', y)
scarti = {y: round(dm[('ITC45', 'NMIGRATEIN', y)] + dm[('ITC45', 'NMIGRATEAB', y)] - dm[('ITC45', 'TMIGRATE', y)], 2) for y in ANNI}
print('controllo 2, interno + estero - totale:', scarti)
assert all(abs(v) <= 0.15 for v in scarti.values()), scarti
sal = {y: dm[('ITC45', 'NMIGRATEIN', y)] for y in ANNI}
est = {y: dm[('ITC45', 'NMIGRATEAB', y)] for y in ANNI}

# ---------- scoperta 6 ----------
x = np.array([casa[y] for y in ANNI]); s = np.array([sal[y] for y in ANNI])
t = np.arange(len(ANNI))
xd = x - np.polyval(np.polyfit(t, x, 1), t); sd = s - np.polyval(np.polyfit(t, s, 1), t)
dx = np.diff(x); ds = np.diff(s)
rel = np.array([casa[y] / casa_it[y] * 100 for y in ANNI])
S6 = {
    'n_anni': len(ANNI), 'anni': [ANNI[0], ANNI[-1]],
    'r_livelli': round(r_(x, s), 2), 'r_livelli_togliendo_un_anno': loo(x, s),
    'spearman_livelli': round(float(stats.spearmanr(x, s)[0]), 2),
    'r_senza_tendenza': round(r_(xd, sd), 2),
    'r_variazioni': round(r_(dx, ds), 2), 'r_variazioni_togliendo_un_anno': loo(dx, ds), 'n_variazioni': len(dx),
    'spearman_variazioni': round(float(stats.spearmanr(dx, ds)[0]), 2),
    'r_prezzo_su_italia': round(r_(rel, s), 2),
}
i20 = ANNI.index(2020) - 1  # variazione 2019 -> 2020, l'anno del Covid
S6['r_variazioni_senza_2020'] = round(r_(np.delete(dx, i20), np.delete(ds, i20)), 2)
S6['p_livelli'] = round(float(stats.pearsonr(x, s)[1]), 4)
S6['p_variazioni'] = round(float(stats.pearsonr(dx, ds)[1]), 4)
# anni di prezzi bassi e alti
S6['saldo_2013'] = sal[2013]; S6['saldo_2025'] = sal[2025]; S6['saldo_2020'] = sal[2020]; S6['saldo_2019'] = sal[2019]
S6['estero_2025'] = est[2025]
S6['basso'] = {'anni': [2013, 2018], 'casa': [round(min(casa[y] for y in range(2013, 2019)), 1), round(max(casa[y] for y in range(2013, 2019)), 1)],
               'saldo': [min(sal[y] for y in range(2013, 2019)), max(sal[y] for y in range(2013, 2019))]}
S6['alto'] = {'anni': [2024, 2025], 'casa': [round(casa[2024], 1), round(casa[2025], 1)], 'saldo': [sal[2024], sal[2025]]}
# gli anni in cui i prezzi salgono di più e quello che fa il saldo
var = [{'anno': ANNI[i + 1], 'd_casa': round(float(dx[i]), 1), 'd_saldo': round(float(ds[i]), 1)} for i in range(len(dx))]
S6['concordi'] = sum(1 for v in var if (v['d_casa'] > 0) != (v['d_saldo'] > 0) and v['d_saldo'] != 0)  # prezzo su e saldo giù, o il contrario

# ---------- scoperta 7 ----------
def paga(pref):
    out = {}
    for fn in (pref + '__4terr_015146.csv', pref + '__15terr_058091.csv'):
        for r in leggi(fn):
            if r['DATA_TYPE'] != 'HOUWAG_ENTEMP_MED_MI' or not r['OBS_VALUE']:
                continue
            if r.get('CONTARCTUAL_OCCUPATION', '99') != '99' or r.get('COUNTRY_BIRTH', 'WORLD') != 'WORLD':
                continue
            if r.get('ECON_ACTIVITY_NACE_2007', '0010') != '0010' or r.get('EMPLOYESS_CLASS', 'TOTAL') != 'TOTAL':
                continue
            if r.get('SEX', '9') != '9' or r.get('AGE', 'TOTAL') != 'TOTAL':
                continue
            out[(r['REF_AREA'], int(r['TIME_PERIOD']))] = float(r['OBS_VALUE'])
    return out
pg = paga('533_957_DF_DCSC_RACLI_15'); pg10 = paga('533_957_DF_DCSC_RACLI_10')
for c, _ in P10:  # controllo 4
    for y in range(2014, 2024):
        assert abs(pg[(c, y)] - pg10[(c, y)]) < 0.005, ('RACLI_15 contro RACLI_10', c, y, pg[(c, y)], pg10[(c, y)])

pop = {}
for r in leggi('22_289_DF_DCIS_POPRES1_1__ITC45_ITC4_IT.csv'):
    if r['REF_AREA'] == 'ITC45' and r['DATA_TYPE'] == 'JAN' and r['SEX'] == '9' and r['AGE'] == 'TOTAL' and r['MARITAL_STATUS'] == '99':
        pop[int(r['TIME_PERIOD'])] = int(r['OBS_VALUE'])


def incrocio(anno_paga, anni_saldo):
    pv = [{'cod': c, 'nome': n, 'paga': pg[(c, anno_paga)], 'saldo': round(sum(dm[(c, 'NMIGRATEIN', y)] for y in anni_saldo) / len(anni_saldo), 2)} for c, n in P10]
    xa = np.array([p['paga'] for p in pv]); ya = np.array([p['saldo'] for p in pv])
    x9, y9 = xa[1:], ya[1:]
    sl, ic = np.polyfit(x9, y9, 1)
    att = sl * xa[0] + ic
    loo9 = {pv[i + 1]['nome']: round(r_(np.delete(x9, i), np.delete(y9, i)), 2) for i in range(9)}
    return {'anno_paga': anno_paga, 'anni_saldo': [anni_saldo[0], anni_saldo[-1]], 'province': pv,
            'r_dieci': round(r_(xa, ya), 2), 'r_nove': round(r_(x9, y9), 2), 'spearman_nove': round(float(stats.spearmanr(x9, y9)[0]), 2),
            'r_nove_togliendo_una': loo9, 'r_nove_min_max': [min(loo9.values()), max(loo9.values())],
            'retta': {'pendenza': round(float(sl), 3), 'intercetta': round(float(ic), 3)},
            'milano_attesa': round(float(att), 1), 'milano_vera': round(float(ya[0]), 1)}

S7 = incrocio(2023, [2023, 2024, 2025])
S7b = incrocio(2017, [2015, 2016, 2017, 2018, 2019])
res = sum(pop[y] for y in (2023, 2024, 2025)) / 3
S7['persone_anno'] = int(round((S7['milano_attesa'] - S7['milano_vera']) / 1000 * res, -3))
S7['residenti_medi'] = int(round(res))
S7['paga_milano_su_seconda'] = round(S7['province'][0]['paga'] - max(p['paga'] for p in S7['province'][1:]), 2)

out = {
    'fonte': 'ISTAT (CC BY 4.0), scarico del 2 dicembre 2026: prezzi delle abitazioni (IPAB), indicatori demografici (tasso migratorio interno), '
             'retribuzioni dei dipendenti delle imprese private (RACLI), residenti al 1° gennaio. Calcoli di Milano in dati.',
    'anni': [{'anno': y, 'indice_case': round(casa[y], 1), 'indice_case_italia': round(casa_it[y], 1), 'saldo_interno': sal[y], 'saldo_estero': est[y]} for y in ANNI],
    'variazioni': var,
    'scoperta6': S6,
    'scoperta7': S7,
    'scoperta7_2015_2019': {k: S7b[k] for k in ('anno_paga', 'anni_saldo', 'r_dieci', 'r_nove', 'milano_attesa', 'milano_vera')},
}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'case_paghe_saldo.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'case_paghe_saldo.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\n')
    w.writerow(['tabella', 'territorio', 'anno', 'indice_case_2015_100', 'saldo_interno_per_mille', 'saldo_estero_per_mille', 'paga_oraria_mediana_euro'])
    for a in out['anni']:
        w.writerow(['anno per anno', 'provincia di Milano', a['anno'], a['indice_case'], a['saldo_interno'], a['saldo_estero'], ''])
    for p in S7['province']:
        w.writerow(['dieci province (saldo medio 2023-2025)', p['nome'], 2023, '', p['saldo'], '', p['paga']])

print(json.dumps({k: v for k, v in S6.items()}, ensure_ascii=False))
print(json.dumps({k: v for k, v in S7.items() if k != 'province'}, ensure_ascii=False))
print([(p['nome'], p['paga'], p['saldo']) for p in S7['province']])
print('2015-2019:', out['scoperta7_2015_2019'])
print('variazioni:', var)
