r"""Compravendite di case a Milano, quota di acquisti con il mutuo, tassi: capitolo "Quante case si vendono, e i mutui".
Fonti (tutte già scaricate in _esplorazione\dati_nuovi\):
  - Agenzia delle Entrate, OMI, Volumi di compravendita (NTN = numero di compravendite normalizzato per quota di proprietà):
      omi_compravendite_completo\def\RES.csv            2011-2024, definitivo (righe MI/cap = Milano città, MI/NonCap = resto della provincia)
      omi_compravendite_completo\prov\RES.csv           2025 e 2026 (1° e 2° trimestre), provvisorio
      omi_compravendite_completo\NTN_abitazioni_PF_*.csv       acquisti di persone fisiche (2023-2026)
      omi_compravendite_completo\NTN_IP_abitazioni_PF_*.csv    di questi, quelli con ipoteca (cioè con mutuo)
      docs\prezzi-case\data\compravendite_milano.csv    2004-2010: serie d'archivio (solo Milano città), già nella pagina
  - BCE, Data Portal: Euribor a 3 mesi (bce_euribor\euribor3m.csv, media mensile); tasso sui nuovi mutui per l'acquisto di
    abitazioni, famiglie, Italia (dataset MIR, dati della Banca d'Italia): bdi_tassi_mutui\mir_it_a2c_tutto.csv.
Metodo:
  - trimestri: NTN come da file; tassi = media dei 3 mesi del trimestre (se mancano mesi il trimestre non c'è).
  - quota con mutuo = NTN con ipoteca / NTN di persone fisiche (stessa area, stesso trimestre; per l'anno: somma / somma).
  - ACCOSTAMENTO vendite-tasso: per ogni trimestre, variazione annua (logaritmo) delle vendite di Milano contro la variazione
    annua del tasso (punti), con il tasso spostato indietro di N trimestri; periodo 2012-2026 (il 2011 resta fuori perché
    confronta due serie diverse), senza 2020-2021 (Covid). Correlazione di Pearson e di Spearman; intervallo al 95% di Pearson con
    bootstrap a blocchi di 4 trimestri (seme fisso 12345, 3000 ripetizioni). Il ritardo è scelto guardando i dati: tutti i ritardi
    0-8 sono scritti nel file, non solo il migliore.
Uscite NUOVE (non toccano i file già online) in docs\prezzi-case\data\:
  compravendite_trimestri.csv       tabella per trimestre (vendite, quote, tassi)
  compravendite_pagina.json         tutti i numeri del capitolo
Uso: python -I -X utf8 13_compravendite_mutui.py <cartella milano-in-dati>
"""
import sys, os, re, csv, json
import numpy as np
from scipy import stats

R = sys.argv[1]
B = os.path.join(R, '_esplorazione', 'dati_nuovi')
OMI = os.path.join(B, 'omi_compravendite_completo')
OUT = os.path.join(R, 'docs', 'prezzi-case', 'data')


def num(s):
    s = s.strip()
    return float(s.replace(',', '.')) if s else None


def leggi_ntn(path, prov, cap, filtro):
    rows = list(csv.reader(open(path, encoding='utf-8-sig'), delimiter=';'))
    h = rows[0]
    out = {}
    for r in rows[1:]:
        if r[2].upper() == prov and r[3].lower() == cap.lower():
            for c, v in zip(h[4:], r[4:]):
                m = re.match(r'(\d{4})_(\d)', c)  # alcune intestazioni hanno refusi (2024_3NTN_PF): conta l'inizio
                if m and filtro(c) and num(v) is not None:
                    out[(int(m.group(1)), int(m.group(2)))] = num(v)
    return out


# ---------- vendite ----------
def ntn_serie(cap):
    d = leggi_ntn(os.path.join(OMI, 'def', 'RES.csv'), 'MI', cap, lambda c: re.fullmatch(r'\d{4}_\d', c) is not None)
    p = leggi_ntn(os.path.join(OMI, 'prov', 'RES.csv'), 'MI', cap, lambda c: c.endswith('_NTN'))
    prov = set(p)
    d.update(p)
    return d, prov


cit, prov_q = ntn_serie('cap')
non, _ = ntn_serie('NonCap')
vecchia = {}
for r in csv.DictReader(open(os.path.join(OUT, 'compravendite_milano.csv'), encoding='utf-8')):
    vecchia[(int(r['anno']), int(r['trimestre']))] = float(r['ntn_capoluogo'])
diff = [k for k in cit if k in vecchia and abs(cit[k] - vecchia[k]) > 0.02]
assert not diff, diff  # la serie nuova deve coincidere con quella già nella pagina
serie_q = {}  # trimestre -> nome serie
full = {}
for k, v in vecchia.items():
    if k[0] <= 2010:
        full[k] = v
        serie_q[k] = 'archivio'
for k, v in cit.items():
    full[k] = v
    serie_q[k] = 'provvisorio' if k in prov_q else 'definitivo'
qs = sorted(full)
assert qs[0] == (2004, 1) and qs[-1] == (2026, 2), (qs[0], qs[-1])
assert len(qs) == 90 and all(((k[0] * 4 + k[1] - 1) == (qs[0][0] * 4 + i)) for i, k in enumerate(qs))

# ---------- persone fisiche e mutui ----------
def pf(nome, cap, ip=False):
    a = 'NTN_IP_abitazioni_PF' if ip else 'NTN_abitazioni_PF'
    d = leggi_ntn(os.path.join(OMI, a + '_2023_2024.csv'), 'MI', cap, lambda c: True)
    d.update(leggi_ntn(os.path.join(OMI, a + '_2025_2026_provv.csv'), 'MI', cap, lambda c: True))
    return d

pf_c, ip_c, pf_n, ip_n = pf('', 'cap'), pf('', 'cap', True), pf('', 'NonCap'), pf('', 'NonCap', True)
assert set(pf_c) == set(ip_c) == set(pf_n) == set(ip_n) and len(pf_c) == 14


# ---------- tassi ----------
def mensile(path, key):
    out = {}
    for r in csv.DictReader(open(path, encoding='utf-8')):
        if r['KEY'] == key:
            out[r['TIME_PERIOD']] = float(r['OBS_VALUE'])
    return out


def trimestrale(m):
    acc = {}
    for ym, v in m.items():
        y, mo = int(ym[:4]), int(ym[5:7])
        acc.setdefault((y, (mo - 1) // 3 + 1), []).append(v)
    return {k: float(np.mean(v)) for k, v in acc.items() if len(v) == 3}

eur_m = mensile(os.path.join(B, 'bce_euribor', 'euribor3m.csv'), 'FM.M.U2.EUR.RT.MM.EURIBOR3MD_.HSTA')
tas_m = mensile(os.path.join(B, 'bdi_tassi_mutui', 'mir_it_a2c_tutto.csv'), 'MIR.M.IT.B.A2C.A.R.A.2250.EUR.N')
eur = trimestrale(eur_m)
tas = trimestrale(tas_m)
print('ultimo mese Euribor', max(eur_m), 'ultimo mese tasso mutui', max(tas_m))

# ---------- tabella per trimestre ----------
def r2(x, n=2):
    return None if x is None else round(x, n)

with open(os.path.join(OUT, 'compravendite_trimestri.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['anno', 'trimestre', 'serie', 'ntn_milano_citta', 'ntn_resto_provincia', 'ntn_citta_persone_fisiche',
                'ntn_citta_con_mutuo', 'quota_mutuo_citta_pct', 'ntn_resto_persone_fisiche', 'ntn_resto_con_mutuo',
                'quota_mutuo_resto_pct', 'euribor_3m_pct', 'tasso_nuovi_mutui_casa_italia_pct'])
    for k in qs:
        qc = 100 * ip_c[k] / pf_c[k] if k in pf_c else None
        qn = 100 * ip_n[k] / pf_n[k] if k in pf_n else None
        w.writerow([k[0], k[1], serie_q[k], r2(full[k]), r2(non.get(k)), r2(pf_c.get(k), 3), r2(ip_c.get(k), 3), r2(qc, 1),
                    r2(pf_n.get(k), 3), r2(ip_n.get(k), 3), r2(qn, 1), r2(eur.get(k), 3), r2(tas.get(k), 3)])


# ---------- annuali ----------
def somma_anno(d, y):
    v = [d.get((y, q)) for q in range(1, 5)]
    return sum(v) if all(x is not None for x in v) else None

def media_anno(d, y):
    v = [d.get((y, q)) for q in range(1, 5)]
    return float(np.mean(v)) if all(x is not None for x in v) else None

annuali = []
for y in range(2004, 2026):
    c = somma_anno(full, y)
    n = somma_anno(non, y)
    annuali.append({'anno': y, 'citta': round(c), 'resto': None if n is None else round(n),
                    'euribor': r2(media_anno(eur, y), 2), 'tasso': r2(media_anno(tas, y), 2)})
AN = {a['anno']: a for a in annuali}
h1_26 = full[(2026, 1)] + full[(2026, 2)]
h1_25 = full[(2025, 1)] + full[(2025, 2)]
massimo = max(annuali, key=lambda a: a['citta'])
minimo = min(annuali, key=lambda a: a['citta'])


def quota(d_ip, d_pf, anni_q):
    return 100 * sum(d_ip[k] for k in anni_q) / sum(d_pf[k] for k in anni_q)

quota_anno = []
for y in (2023, 2024, 2025):
    ks = [(y, q) for q in range(1, 5)]
    quota_anno.append({'anno': y, 'citta': round(quota(ip_c, pf_c, ks), 1), 'resto': round(quota(ip_n, pf_n, ks), 1)})
ks26 = [(2026, 1), (2026, 2)]
quota_h1_26 = {'citta': round(quota(ip_c, pf_c, ks26), 1), 'resto': round(quota(ip_n, pf_n, ks26), 1)}

# ---------- accostamento ----------
rng = np.random.default_rng(12345)

def q_add(k, n):
    t = k[0] * 4 + (k[1] - 1) - n
    return (t // 4, t % 4 + 1)

def dr(d):
    return {k: d[k] - d[q_add(k, 4)] for k in d if q_add(k, 4) in d}

dn = {k: float(np.log(full[k] / full[q_add(k, 4)])) for k in qs if (2012, 1) <= k <= (2026, 2)}

def corr_blocchi(x, y, B_=3000, L=4):
    n = len(x)
    rp = stats.pearsonr(x, y)[0]
    rs = stats.spearmanr(x, y)[0]
    nb = int(np.ceil(n / L))
    bs = []
    for _ in range(B_):
        idx = np.concatenate([np.arange(s, s + L) % n for s in rng.integers(0, n, nb)])[:n]
        if np.std(x[idx]) == 0 or np.std(y[idx]) == 0:
            continue
        bs.append(np.corrcoef(x[idx], y[idx])[0, 1])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return rp, rs, lo, hi

def accosta(nome, tasso_q, senza_covid=True):
    d_r = dr(tasso_q)
    ris = []
    for lag in range(0, 9):
        xs, ys = [], []
        for k, v in dn.items():
            kk = q_add(k, lag)
            if senza_covid and ((2020, 1) <= k <= (2021, 4) or (2020, 1) <= kk <= (2021, 4)):
                continue
            if kk in d_r:
                xs.append(d_r[kk]); ys.append(v)
        if len(xs) < 12:
            continue
        rp, rs, lo, hi = corr_blocchi(np.array(xs), np.array(ys))
        ris.append({'serie': nome, 'ritardo_trimestri': lag, 'n': len(xs), 'pearson': round(rp, 3), 'spearman': round(rs, 3),
                    'ic95_pearson': [round(lo, 3), round(hi, 3)], 'senza_2020_2021': senza_covid})
    return ris

acc = accosta('tasso_nuovi_mutui', tas) + accosta('euribor_3m', eur) + accosta('tasso_nuovi_mutui', tas, False) + accosta('euribor_3m', eur, False)
for a in acc:
    if a['senza_2020_2021'] and a['ritardo_trimestri'] in (0, 2, 3):
        print('%-18s ritardo %d n=%d  P=%+.2f S=%+.2f IC %s' % (a['serie'], a['ritardo_trimestri'], a['n'], a['pearson'], a['spearman'], a['ic95_pearson']))

# ---------- cosa mostra la pagina ----------
trim = [{'a': k[0], 't': k[1], 'n': round(full[k]), 's': serie_q[k][0], 'e': r2(eur.get(k), 2), 'm': r2(tas.get(k), 2)} for k in qs]
nq = {}
for k in sorted(pf_c):
    nq[k] = {'a': k[0], 't': k[1], 'citta': round(100 * ip_c[k] / pf_c[k], 1), 'resto': round(100 * ip_n[k] / pf_n[k], 1)}
best = [a for a in acc if a['serie'] == 'tasso_nuovi_mutui' and a['senza_2020_2021'] and a['ritardo_trimestri'] == 2][0]
eu0 = [a for a in acc if a['serie'] == 'euribor_3m' and a['senza_2020_2021'] and a['ritardo_trimestri'] == 0][0]
eu3 = [a for a in acc if a['serie'] == 'euribor_3m' and a['senza_2020_2021'] and a['ritardo_trimestri'] == 3][0]
d22_23 = AN[2023]['citta'] / AN[2022]['citta'] - 1
prima = (2022, 1); dopo = (2023, 1)
pagina = {
    'meta': {
        'fonte_vendite': 'Agenzia delle Entrate, Osservatorio del Mercato Immobiliare, Volumi di compravendita (NTN); 2004-2010 archivio, 2011-2024 definitivo, 2025-2026 provvisorio',
        'fonte_tassi': 'BCE, Data Portal: Euribor a 3 mesi; tasso sui nuovi mutui per la casa in Italia (statistiche sui tassi bancari, dati della Banca d\'Italia)',
        'ultimo_trimestre_vendite': '2026/2', 'ultimo_mese_euribor': max(eur_m), 'ultimo_mese_tasso_mutui': max(tas_m),
        'licenza': 'La pagina dei volumi di compravendita non scrive una licenza; si usa come le altre banche dati OMI (CC BY 4.0). BCE: uso libero citando la fonte, modifiche dichiarate.'},
    'trimestri': trim,
    'annuali': annuali,
    'h1': {'2025': round(h1_25), '2026': round(h1_26), 'var': h1_26 / h1_25 - 1},
    'massimo': {'anno': massimo['anno'], 'citta': massimo['citta']},
    'minimo': {'anno': minimo['anno'], 'citta': minimo['citta']},
    'var_2022_2023': d22_23,
    'var_t1_2023_su_t1_2022': full[(2023, 1)] / full[(2022, 1)] - 1,
    'var_t4_2024_su_t4_2023': full[(2024, 4)] / full[(2023, 4)] - 1,
    'euribor_medio': {str(y): AN[y]['euribor'] for y in (2021, 2022, 2023, 2024, 2025)},
    'tasso_mutui_medio': {str(y): AN[y]['tasso'] for y in (2021, 2022, 2023, 2024, 2025)},
    'quota_mutuo_trimestri': [nq[k] for k in sorted(nq)],
    'quota_mutuo_anno': quota_anno,
    'quota_mutuo_h1_2026': quota_h1_26,
    'provincia_2024': {'citta': AN[2024]['citta'], 'resto': AN[2024]['resto'], 'rapporto': AN[2024]['resto'] / AN[2024]['citta']},
    'accostamento': {
        'principale': best, 'euribor_ritardo_0': eu0, 'euribor_ritardo_3': eu3,
        'tutti': acc,
        'metodo': 'variazione annua del logaritmo delle vendite di Milano contro variazione annua del tasso (punti), tasso spostato indietro; 2012-2026 senza 2020 e 2021; bootstrap a blocchi di 4 trimestri'}
}
json.dump(pagina, open(os.path.join(OUT, 'compravendite_pagina.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

print('Annuali città:', [(a['anno'], a['citta']) for a in annuali if a['anno'] in (2006, 2012, 2019, 2020, 2022, 2023, 2024, 2025)])
print('Massimo', massimo, 'minimo', minimo, 'H1 25/26', round(h1_25), round(h1_26), '%+.1f%%' % (100 * (h1_26 / h1_25 - 1)))
print('2022->2023 %+.1f%%; T1 2023 su T1 2022 %+.1f%%; T4 2024 su T4 2023 %+.1f%%' % (100 * d22_23, 100 * pagina['var_t1_2023_su_t1_2022'], 100 * pagina['var_t4_2024_su_t4_2023']))
print('Euribor medio', pagina['euribor_medio'], 'tasso mutui medio', pagina['tasso_mutui_medio'])
print('Quota mutuo anno', quota_anno, 'H1 2026', quota_h1_26)
print('Provincia 2024', pagina['provincia_2024'], 'prov. 2012/2022/2024 (città + resto):',
      [AN[y]['citta'] + AN[y]['resto'] for y in (2012, 2022, 2024)])
