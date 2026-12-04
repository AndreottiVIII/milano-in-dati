"""Paga oraria dei dipendenti privati per qualifica (impiegati e dirigenti, operai): dati del capitolo «Ufficio e reparto».
Uso: python -I -X utf8 occupazione/scripts/05_paga_qualifica.py
Scrive docs/occupazione/data/paga_qualifica.json (letto dalla pagina) e paga_qualifica.csv (da scaricare).

Fonte: ISTAT, esploradati (SDMX), licenza CC BY 4.0. File locali dello scarico del 2 dicembre 2026
(istat_scarico_2026-12/raw/), nessuna richiesta online:
- 533_957_DF_DCSC_RACLI_15__4terr_015146.csv e __15terr_058091.csv: registro sulle retribuzioni dei dipendenti delle
  imprese private (RACLI), paga oraria per qualifica contrattuale, dieci province, Lombardia e Italia, 2014-2023;
- 533_957_DF_DCSC_RACLI_10__*: paga oraria per paese di nascita (secondo file, controllo del totale);
- 183_332_DF_DICA_ASIAULOCCP_3__4terr_015146.csv: registro delle unita' locali (ASIA), dipendenti medi annui per
  qualifica, 2017 (ultimo anno del file): solo per dire quanti sono gli operai sul totale dei dipendenti.
Etichette ufficiali (elenco CL_PROFILO_PROF, copia in istat_scarico_2026-12/metadati_xml/; referto VERIFICA_METADATI.md, punto 5):
  CONTARCTUAL_OCCUPATION 1 = «dirigente; impiegato» (i quadri non sono nominati), 6 = «operaio», 7 = «apprendista», 99 = totale.
  Nel registro ASIA le classi sono di piu': 2 dirigente, 3 quadro, 4 impiegato, 6 operaio, 7 apprendista, 27 altro dipendente.
Territorio: provincia dell'unita' locale, cioe' dove si lavora (nota informativa ISTAT sul RACLI). Il file parte dal 2014:
  Monza e Brianza e' gia' separata da Milano in tutti gli anni.
Metodo: valori gia' calcolati da ISTAT, euro lordi per ora retribuita.
  DATA_TYPE: HOUWAG_ENTEMP_MED_MI = mediana, _FIRD_ = primo decile, _NIND_ = nono decile, _AV_ = media.
  Posizione = posto tra le dieci province, dalla paga piu' alta (1) alla piu' bassa (10).
Controlli (si ferma se uno non torna):
  1. tutte le combinazioni ci sono (12 territori x 10 anni x 4 misure x 4 qualifiche) e i valori sono positivi;
  2. per ogni qualifica primo decile < mediana < nono decile;
  3. la media del totale sta tra la media piu' bassa e la piu' alta delle tre qualifiche (deve, e' una media pesata);
  4. secondo file: la mediana del totale (99) e' uguale alla mediana di tutti nella tavola per paese di nascita;
  5. ASIA: dirigenti + quadri + impiegati + operai + apprendisti + altri = totale (scarto sotto 1 dipendente).
"""
import csv, json, os, re
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
META = os.path.join(R, 'istat_scarico_2026-12', 'metadati_xml', 'codelist_CL_PROFILO_PROF.xml')
OUT = os.path.join(R, 'docs', 'occupazione', 'data')


def leggi(pref, chiave):
    viste, righe = set(), []
    for f in sorted(os.listdir(RAW)):
        if not f.startswith(pref + '__'):
            continue
        with open(os.path.join(RAW, f), encoding='utf-8-sig', newline='') as h:
            for r in csv.DictReader(h):
                k = tuple(r[c] for c in chiave)
                if k in viste:
                    continue
                viste.add(k)
                righe.append(r)
    assert righe, pref
    return righe


# etichette ufficiali dei codici, dalla copia locale dell'elenco ISTAT
xml = open(META, encoding='utf-8').read()
ETI = {}
for m in re.finditer(r'<structure:Code id="([^"]+)".*?</structure:Code>', xml, re.S):
    it = re.search(r'<common:Name xml:lang="it">([^<]*)<', m.group(0))
    ETI[m.group(1)] = it.group(1)
assert ETI['1'] == 'dirigente; impiegato' and ETI['6'] == 'operaio' and ETI['7'] == 'apprendista', ETI
assert (ETI['2'], ETI['3'], ETI['4']) == ('dirigente', 'quadro', 'impiegato')

TER = [('ITC45', 'Milano'), ('IT108', 'Monza e Brianza'), ('ITD55', 'Bologna'), ('ITE43', 'Roma'), ('ITC33', 'Genova'),
       ('ITE14', 'Firenze'), ('ITC11', 'Torino'), ('ITC46', 'Bergamo'), ('ITC47', 'Brescia'), ('ITF33', 'Napoli'),
       ('ITC4', 'Lombardia'), ('IT', 'Italia')]
P10 = [t for t, _ in TER[:10]]
MIS = {'HOUWAG_ENTEMP_MED_MI': 'med', 'HOUWAG_ENTEMP_FIRD_MI': 'd1', 'HOUWAG_ENTEMP_NIND_MI': 'd9', 'HOUWAG_ENTEMP_AV_MI': 'media'}
QUA = {'1': 'imp', '6': 'ope', '7': 'app', '99': 'tutti'}
ANNI = [str(a) for a in range(2014, 2024)]

# ---- tavola 15: qualifica ----
v = {}
for r in leggi('533_957_DF_DCSC_RACLI_15', ('REF_AREA', 'DATA_TYPE', 'CONTARCTUAL_OCCUPATION', 'TIME_PERIOD')):
    assert (r['SEX'], r['AGE'], r['EDU_LEV_HIGHEST'], r['COUNTRY_BIRTH'], r['TYPE_OF_CONTRACT'], r['FULL_PART_TIME'],
            r['ECON_ACTIVITY_NACE_2007'], r['EMPLOYESS_CLASS']) == ('9', 'TOTAL', '99', 'WORLD', '9', '9', '0010', 'TOTAL'), r
    v[(r['REF_AREA'], MIS[r['DATA_TYPE']], QUA[r['CONTARCTUAL_OCCUPATION']], r['TIME_PERIOD'])] = float(r['OBS_VALUE'])
assert len(v) == 12 * 10 * 4 * 4 and min(v.values()) > 0, len(v)  # 1
for t, _ in TER:
    for a in ANNI:
        for q in QUA.values():
            assert v[(t, 'd1', q, a)] < v[(t, 'med', q, a)] < v[(t, 'd9', q, a)], ('controllo 2', t, q, a)  # 2
        mm = [v[(t, 'media', q, a)] for q in ('imp', 'ope', 'app')]
        assert min(mm) <= v[(t, 'media', 'tutti', a)] <= max(mm), ('controllo 3', t, a)  # 3

# ---- secondo file: tavola 10 (paese di nascita), totale ----
n4 = 0
for r in leggi('533_957_DF_DCSC_RACLI_10', ('REF_AREA', 'DATA_TYPE', 'SEX', 'AGE', 'EDU_LEV_HIGHEST', 'COUNTRY_BIRTH', 'ECON_ACTIVITY_NACE_2007', 'TIME_PERIOD')):
    if r['DATA_TYPE'] == 'HOUWAG_ENTEMP_MED_MI' and r['COUNTRY_BIRTH'] == 'WORLD':
        assert abs(float(r['OBS_VALUE']) - v[(r['REF_AREA'], 'med', 'tutti', r['TIME_PERIOD'])]) < 0.005, ('controllo 4', r['REF_AREA'], r['TIME_PERIOD'])  # 4
        n4 += 1
assert n4 == 120, n4

# ---- ASIA 2017: quanti operai sui dipendenti ----
asia = {}
for r in leggi('183_332_DF_DICA_ASIAULOCCP_3', ('REF_AREA', 'PERS_EMPL_SIZE_CLASS', 'PROF_STATUS', 'TIME_PERIOD')):
    if r['TIME_PERIOD'] == '2017' and r['PERS_EMPL_SIZE_CLASS'] == 'TOTAL':
        assert (r['DATA_TYPE'], r['ECON_ACTIVITY_NACE_2007'], r['SEX'], r['COUNTRY_BIRTH']) == ('LUEMPYAA', '0010', '9', 'WORLD'), r
        asia.setdefault(r['REF_AREA'], {})[r['PROF_STATUS']] = float(r['OBS_VALUE'])
quote = {}
for t in ('ITC45', 'IT'):
    a = asia[t]
    assert abs(sum(a[k] for k in ('2', '3', '4', '6', '7', '27')) - a['99']) < 1, ('controllo 5', t)  # 5
    quote[t] = {'operai': round(100 * a['6'] / a['99'], 4), 'dir_quadri_imp': round(100 * (a['2'] + a['3'] + a['4']) / a['99'], 4),
                'apprendisti': round(100 * a['7'] / a['99'], 4), 'dipendenti': round(a['99'])}


def posto(q, a, mis='med'):
    """Posizione di Milano tra le dieci province (1 = paga piu' alta)."""
    ordine = sorted(P10, key=lambda t: -v[(t, mis, q, a)])
    return ordine.index('ITC45') + 1


terr = []
for t, n in TER:
    e = {'cod': t, 'nome': n}
    for m in ('med', 'd1', 'd9', 'media'):
        e[m] = {q: v[(t, m, q, '2023')] for q in ('imp', 'ope', 'app', 'tutti')}
    terr.append(e)
serie = {'anni': [int(a) for a in ANNI],
         'posto_imp': [posto('imp', a) for a in ANNI], 'posto_ope': [posto('ope', a) for a in ANNI],
         'mi_ope': [v[('ITC45', 'med', 'ope', a)] for a in ANNI], 'it_ope': [v[('IT', 'med', 'ope', a)] for a in ANNI],
         'mi_imp': [v[('ITC45', 'med', 'imp', a)] for a in ANNI], 'it_imp': [v[('IT', 'med', 'imp', a)] for a in ANNI]}
# rapporto impiegati / operai nelle altre nove province (2023), per il testo
rap = {t: v[(t, 'med', 'imp', '2023')] / v[(t, 'med', 'ope', '2023')] for t in P10}
J = {'fonte': 'ISTAT, registro RACLI, paga oraria lorda dei dipendenti delle imprese private per qualifica; registro ASIA, dipendenti per qualifica 2017; scarico del 2 dicembre 2026; CC BY 4.0',
     'anno': 2023, 'territori': terr, 'serie_milano': serie,
     'rapporto_altre': {'min': round(min(rap[t] for t in P10[1:]), 4), 'max': round(max(rap[t] for t in P10[1:]), 4)},
     'quote_asia_2017': quote}
with open(os.path.join(OUT, 'paga_qualifica.json'), 'w', encoding='utf-8', newline='') as o:
    json.dump(J, o, ensure_ascii=False, separators=(',', ':'))

with open(os.path.join(OUT, 'paga_qualifica.csv'), 'w', encoding='utf-8', newline='') as o:
    w = csv.writer(o, delimiter=';', lineterminator='\n')
    w.writerow(['anno', 'codice', 'territorio', 'misura', 'impiegati_e_dirigenti', 'operai', 'apprendisti', 'tutti'])
    NM = {'med': 'mediana', 'd1': 'primo decile', 'd9': 'nono decile', 'media': 'media'}
    for t, n in TER:
        for a in ANNI:
            for m in ('med', 'd1', 'd9', 'media'):
                w.writerow([a, t, n, NM[m]] + [v[(t, m, q, a)] for q in ('imp', 'ope', 'app', 'tutti')])

mi, it = terr[0], terr[-1]
print('2023 mediana Milano:', mi['med'], '| Italia:', it['med'])
print('ordine impiegati:', [(n, v[(t, 'med', 'imp', '2023')]) for t, n in sorted(TER[:10], key=lambda x: -v[(x[0], 'med', 'imp', '2023')])])
print('ordine operai:', [(n, v[(t, 'med', 'ope', '2023')]) for t, n in sorted(TER[:10], key=lambda x: -v[(x[0], 'med', 'ope', '2023')])])
print('posti Milano impiegati:', serie['posto_imp'], '| operai:', serie['posto_ope'])
print('Milano/Italia operai %:', [round(100 * a / b, 1) for a, b in zip(serie['mi_ope'], serie['it_ope'])])
print('Milano/Italia impiegati %:', [round(100 * a / b, 1) for a, b in zip(serie['mi_imp'], serie['it_imp'])])
print('rapporto imp/ope 2023:', {n: round(rap[t], 2) for t, n in TER[:10]}, 'Italia', round(it['med']['imp'] / it['med']['ope'], 2))
print('operai d1/media/d9 Milano:', mi['d1']['ope'], mi['media']['ope'], mi['d9']['ope'], '| Italia:', it['d1']['ope'], it['media']['ope'], it['d9']['ope'])
print('posti Milano 2023 operai d1/d9/media:', posto('ope', '2023', 'd1'), posto('ope', '2023', 'd9'), posto('ope', '2023', 'media'),
      '| impiegati d1/d9:', posto('imp', '2023', 'd1'), posto('imp', '2023', 'd9'))
print('ASIA 2017:', quote)
print('Controlli 1-5 superati.')
