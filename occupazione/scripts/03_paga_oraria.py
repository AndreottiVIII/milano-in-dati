"""Paga oraria dei dipendenti privati per paese di nascita: dati del capitolo «Quanto vale un'ora di lavoro».
Uso: python -I -X utf8 occupazione/scripts/03_paga_oraria.py
Scrive docs/occupazione/data/paga_oraria.json (letto dalla pagina) e paga_oraria.csv (da scaricare).

Fonte: ISTAT, esploradati (SDMX), registro sulle retribuzioni dei dipendenti delle imprese private (RACLI),
licenza CC BY 4.0. File locali dello scarico del 2 dicembre 2026 (istat_scarico_2026-12/raw/), nessuna richiesta online:
- 533_957_DF_DCSC_RACLI_10__4terr_015146.csv e __15terr_058091.csv: paga oraria per paese di nascita, province
  (IT, ITC4, ITC45 nel primo; nove province di confronto nel secondo), 2014-2023;
- 533_957_DF_DCSC_RACLI_8__4terr_015146.csv: per sesso (controllo del totale);
- 533_957_DF_DCSC_RACLI_9__4terr_015146.csv: per classe di eta' (IT, ITC4, ITC45);
- 533_957_DF_DCSC_RACLI_2__4terr_015146.csv: paga per paese di nascita incrociato con sesso, solo Italia.
Metodo: valori gia' calcolati da ISTAT, in euro lordi per ora retribuita.
  DATA_TYPE: HOUWAG_ENTEMP_MED_MI = mediana, _FIRD_ = primo decile (sotto sta il 10% pagato meno),
  _NIND_ = nono decile (sopra sta il 10% pagato di piu'), _AV_ = media (non usata nella pagina).
  COUNTRY_BIRTH: IT = nati in Italia, WRL_X_ITA = nati all'estero, WORLD = tutti.
  Divario % = (1 - nati all'estero / nati in Italia) * 100.
Nessun file incrocia il paese di nascita con eta', titolo di studio o mestiere; con il sesso solo per l'Italia intera.
Controlli (si ferma se uno non torna):
  1. per ogni territorio, anno e misura il valore di tutti sta tra nati in Italia e nati all'estero;
  2. decili in ordine: primo decile < mediana < nono decile;
  3. il totale (tutti) della tavola per nascita e' uguale al totale delle tavole per sesso e per eta' (IT, ITC4, ITC45);
  4. secondo file: la tavola 2 (Italia, tutti i settori e le classi) da' le stesse mediane della tavola 10 per l'Italia.
"""
import csv, json, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'occupazione', 'data')
os.makedirs(OUT, exist_ok=True)


def leggi(pref):
    """Tutte le righe dei file che iniziano con pref + '__' (senza doppioni)."""
    viste, righe = set(), []
    for f in sorted(os.listdir(RAW)):
        if not f.startswith(pref + '__'):
            continue
        with open(os.path.join(RAW, f), encoding='utf-8-sig', newline='') as h:
            for r in csv.DictReader(h):
                k = tuple(r.get(c) for c in ('REF_AREA', 'DATA_TYPE', 'SEX', 'AGE', 'EDU_LEV_HIGHEST', 'COUNTRY_BIRTH', 'CONTARCTUAL_OCCUPATION',
                                               'ECON_ACTIVITY_NACE_2007', 'EMPLOYESS_CLASS', 'TIME_PERIOD'))
                if k in viste:
                    continue
                viste.add(k)
                righe.append(r)
    assert righe, pref
    return righe


TER = [('ITC45', 'Milano'), ('IT108', 'Monza e Brianza'), ('ITD55', 'Bologna'), ('ITE43', 'Roma'), ('ITC33', 'Genova'),
       ('ITE14', 'Firenze'), ('ITC11', 'Torino'), ('ITC46', 'Bergamo'), ('ITC47', 'Brescia'), ('ITF33', 'Napoli'),
       ('ITC4', 'Lombardia'), ('IT', 'Italia')]
MIS = {'HOUWAG_ENTEMP_MED_MI': 'med', 'HOUWAG_ENTEMP_FIRD_MI': 'd1', 'HOUWAG_ENTEMP_NIND_MI': 'd9'}
NAS = {'IT': 'it', 'WRL_X_ITA': 'estero', 'WORLD': 'tutti'}
ANNI = [str(a) for a in range(2014, 2024)]

# ---- tavola 10: paese di nascita, province ----
v = {}  # (ter, mis, nas, anno) -> valore
for r in leggi('533_957_DF_DCSC_RACLI_10'):
    if r['DATA_TYPE'] not in MIS:
        continue
    assert (r['SEX'], r['AGE'], r['EDU_LEV_HIGHEST'], r['ECON_ACTIVITY_NACE_2007']) == ('9', 'TOTAL', '99', '0010'), r
    v[(r['REF_AREA'], MIS[r['DATA_TYPE']], NAS[r['COUNTRY_BIRTH']], r['TIME_PERIOD'])] = float(r['OBS_VALUE'])
for t, _ in TER:
    for m in MIS.values():
        for a in ANNI:
            it, es, tu = (v[(t, m, n, a)] for n in ('it', 'estero', 'tutti'))
            assert min(it, es) <= tu <= max(it, es), ('controllo 1', t, m, a)  # 1
    for a in ANNI:
        for n in NAS.values():
            assert v[(t, 'd1', n, a)] < v[(t, 'med', n, a)] < v[(t, 'd9', n, a)], ('controllo 2', t, n, a)  # 2

# ---- tavole 8 (sesso) e 9 (eta'): totale uguale; eta' per Milano ----
eta = {}
for pref, dim, tot in (('533_957_DF_DCSC_RACLI_8', 'SEX', '9'), ('533_957_DF_DCSC_RACLI_9', 'AGE', 'TOTAL')):
    for r in leggi(pref):
        if r['DATA_TYPE'] != 'HOUWAG_ENTEMP_MED_MI':
            continue
        if r[dim] == tot:
            assert abs(float(r['OBS_VALUE']) - v[(r['REF_AREA'], 'med', 'tutti', r['TIME_PERIOD'])]) < 0.005, ('controllo 3', pref, r['REF_AREA'], r['TIME_PERIOD'])  # 3
        elif dim == 'AGE' and r['TIME_PERIOD'] == '2023':
            eta.setdefault(r['REF_AREA'], {})[r['AGE']] = float(r['OBS_VALUE'])

# ---- tavola 2: Italia, nascita per sesso (tutti i settori, tutte le qualifiche e classi di impresa) ----
sesso = {}
for r in leggi('533_957_DF_DCSC_RACLI_2'):
    if (r['DATA_TYPE'], r['CONTARCTUAL_OCCUPATION'], r['ECON_ACTIVITY_NACE_2007'], r['EMPLOYESS_CLASS']) != ('HOUWAG_ENTEMP_MED_MI', '99', '0010', 'TOTAL'):
        continue
    x = float(r['OBS_VALUE'])
    if r['SEX'] == '9':
        assert abs(x - v[('IT', 'med', NAS[r['COUNTRY_BIRTH']], r['TIME_PERIOD'])]) < 0.005, ('controllo 4', r['COUNTRY_BIRTH'], r['TIME_PERIOD'])  # 4
    elif r['TIME_PERIOD'] == '2023':
        sesso.setdefault({'1': 'uomini', '2': 'donne'}[r['SEX']], {})[NAS[r['COUNTRY_BIRTH']]] = x


def gap(it, es):
    # 4 decimali: la pagina arrotonda a 1 decimale e non deve arrotondare due volte (11,148 -> 11,1, non 11,15 -> 11,2)
    return round((1 - es / it) * 100, 4)


terr = []
for t, n in TER:
    e = {'cod': t, 'nome': n}
    for m in MIS.values():
        e[m] = {k: v[(t, m, k, '2023')] for k in ('it', 'estero', 'tutti')}
        e[m]['gap'] = gap(e[m]['it'], e[m]['estero'])
    terr.append(e)
serie = {'anni': [int(a) for a in ANNI],
         'it': [v[('ITC45', 'med', 'it', a)] for a in ANNI],
         'estero': [v[('ITC45', 'med', 'estero', a)] for a in ANNI]}
serie['gap'] = [gap(a, b) for a, b in zip(serie['it'], serie['estero'])]
for k in sesso.values():
    k['gap'] = gap(k['it'], k['estero'])

J = {'fonte': 'ISTAT, registro RACLI, paga oraria lorda dei dipendenti delle imprese private; scarico del 2 dicembre 2026; CC BY 4.0',
     'anno': 2023, 'territori': terr, 'serie_milano': serie,
     'italia_sesso': sesso,
     'eta_milano': {'15-29': eta['ITC45']['Y15-29'], '30-49': eta['ITC45']['Y30-49'], '50+': eta['ITC45']['Y_GE50']}}
with open(os.path.join(OUT, 'paga_oraria.json'), 'w', encoding='utf-8', newline='') as o:
    json.dump(J, o, ensure_ascii=False, separators=(',', ':'))

with open(os.path.join(OUT, 'paga_oraria.csv'), 'w', encoding='utf-8', newline='') as o:
    w = csv.writer(o, delimiter=';', lineterminator='\n')
    w.writerow(['anno', 'codice', 'territorio', 'misura', 'nati_in_italia', 'nati_all_estero', 'tutti'])
    NM = {'med': 'mediana', 'd1': 'primo decile', 'd9': 'nono decile'}
    for t, n in TER:
        for a in ANNI:
            for m in MIS.values():
                w.writerow([a, t, n, NM[m], v[(t, m, 'it', a)], v[(t, m, 'estero', a)], v[(t, m, 'tutti', a)]])

mi = terr[0]
print('Milano 2023 mediana:', mi['med'], '| d1:', mi['d1'], '| d9:', mi['d9'])
print('Italia 2023 mediana:', terr[-1]['med'])
print('Ordine per divario mediano:', [(e['nome'], e['med']['gap']) for e in sorted(terr, key=lambda e: -e['med']['gap'])])
print('Serie Milano divario:', serie['gap'])
print('Italia per sesso:', sesso, '| eta Milano:', J['eta_milano'])
print('Controlli 1-4 superati.')
