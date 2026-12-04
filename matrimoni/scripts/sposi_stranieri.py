"""Capitolo "Sposi di due paesi" della pagina Matrimoni: quota di matrimoni con almeno uno sposo straniero,
provincia di Milano, Lombardia, Italia e grandi province, 2004-2024; unioni civili con almeno un partner straniero, 2018-2024.

FONTE E METODO
- ISTAT, tavole SDMX scaricate il 2 dicembre 2026 (copie locali in istat_scarico_2026-12/raw/, solo lettura, nessuna richiesta online):
  * 24_446_DF_DCIS_MATRIMONICIT_2 (matrimoni per tipo di coppia), file __4terr_ITC45 (IT, ITC4, ITC45) e __9terr_ITE43 (altre province).
    DATA_TYPE = MARRG_FROM2017 (numero di matrimoni). TYPE_OF_COUPLE (i file non hanno etichette; significato confermato sotto):
    1 = sposo italiano e sposa straniera, 2 = sposo straniero e sposa italiana, 3 = entrambi stranieri,
    4 = entrambi italiani, 8 = almeno uno straniero (1+2+3), 9 = totale (1+2+3+4).
  * 24_1152_DF_DCIS_UNIONICIT_1 (unioni civili per cittadinanza dei partner), DATA_TYPE = CIVILPART, SEX = T.
    PARTNER_CITIZENCHIP: 9 = totale, 10 = un partner italiano e uno straniero, 11 = entrambi stranieri,
    12 = entrambi italiani, 14 = almeno uno straniero (10+11).
- Secondo file di conferma (con etichette): matrimoni/pulito/istat_matrimoni_tipologia_coppia_2004_2024.csv
  (ISTAT demo.istat.it, tavola MA3, scaricata il 1 novembre 2026, confini attuali delle province) e
  matrimoni/pulito/istat_indicatori_nuzialita_2004_2024.csv (MA1, "% almeno uno straniero").
  Per le unioni civili: matrimoni/pulito/unioni_civili_milano_2016_2024.csv (Comune di Milano, ds398, cittadinanza dei due partner)
  conferma quale codice e' "misti" e quale "entrambi stranieri".
- ATTENZIONE CONFINI: nel file SDMX, ITC45 dal 2004 al 2008 comprende ancora Monza e Brianza (ITC45 = provincia attuale + IT108).
  Per avere confini uguali in tutti gli anni, per il 2004-2008 si toglie IT108 (dato nello stesso file). Il controllo sotto
  verifica che il risultato coincida, voce per voce, con la tavola MA3 a confini attuali. Le altre province non cambiano confini.
- Città di Milano: matrimoni celebrati in città con almeno uno sposo straniero, Comune di Milano (ds138/ds1947),
  docs/matrimoni/data/coppie_miste_milano_2003_2024.csv (gia' pubblicato nella pagina).
- Quota = almeno uno straniero / totale x 100. Non si sommano mai voci di livelli diversi (8 e 9 non entrano nelle somme).

Uso: python -I -X utf8 sposi_stranieri.py <percorso assoluto di milano-in-dati>
Scrive docs/matrimoni/data/sposi_stranieri.json e docs/matrimoni/data/sposi_stranieri_2004_2024.csv.
"""
import csv, json, os, sys

R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'matrimoni', 'data')
PUL = os.path.join(R, 'matrimoni', 'pulito')

NOMI = {'ITC45': 'Milano', 'IT': 'Italia', 'ITC4': 'Lombardia', 'ITC11': 'Torino', 'ITC33': 'Genova', 'ITD55': 'Bologna',
        'ITE14': 'Firenze', 'ITE43': 'Roma', 'ITF33': 'Napoli', 'IT108': 'Monza e Brianza', 'ITC46': 'Bergamo', 'ITC47': 'Brescia'}
GRANDI = ['ITC11', 'ITC33', 'ITD55', 'ITE14', 'ITE43', 'ITF33', 'IT108']   # nel grafico, in grigio
ANNI = list(range(2004, 2025))


def leggi(nome, filtro):
    """righe del CSV SDMX che passano il filtro; valori numerici. Indice: (area, anno, codice)"""
    out = {}
    with open(os.path.join(RAW, nome), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            k = filtro(r)
            if k is None or r['OBS_VALUE'] in ('', None):
                continue
            out[k] = float(r['OBS_VALUE'])
    return out


# ---------- matrimoni ----------
M = {}
for fn in ('24_446_DF_DCIS_MATRIMONICIT_2__4terr_ITC45.csv', '24_446_DF_DCIS_MATRIMONICIT_2__9terr_ITE43.csv'):
    M.update(leggi(fn, lambda r: (r['REF_AREA'], int(r['TIME_PERIOD']), r['TYPE_OF_COUPLE']) if r['DATA_TYPE'] == 'MARRG_FROM2017' else None))
P = {}
for fn in ('24_446_DF_DCIS_MATRIMONICIT_2__4terr_ITC45.csv', '24_446_DF_DCIS_MATRIMONICIT_2__9terr_ITE43.csv'):
    P.update(leggi(fn, lambda r: (r['REF_AREA'], int(r['TIME_PERIOD']), r['TYPE_OF_COUPLE']) if r['DATA_TYPE'] == 'MARRGPOP_FROM2017' else None))

COD = ['1', '2', '3', '4', '8', '9']


def valori(area, a):
    v = {c: M[(area, a, c)] for c in COD}
    if area == 'ITC45' and a <= 2008:          # togli Monza e Brianza: confini attuali
        v = {c: v[c] - M[('IT108', a, c)] for c in COD}
    return v


controlli = []
for area in NOMI:
    for a in ANNI:
        v = valori(area, a)
        assert v['1'] + v['2'] + v['3'] == v['8'], (area, a, '1+2+3 != 8')
        assert v['1'] + v['2'] + v['3'] + v['4'] == v['9'], (area, a, '1+2+3+4 != 9')
controlli.append('1+2+3 = 8 e 1+2+3+4 = 9 in tutte le %d aree e in tutti gli anni 2004-2024' % len(NOMI))

# il file SDMX con ITC45 2004-2008 = provincia attuale + Monza (cioe' i vecchi confini)
for a in range(2004, 2009):
    assert M[('ITC45', a, '9')] > M[('ITC45', 2009, '9')] * 1.2, a
controlli.append('ITC45 2004-2008 nel file SDMX comprende Monza e Brianza: tolto IT108 per quegli anni')

# conferma con la tavola MA3 di demo.istat.it (etichette, confini attuali)
LAB = {'entrambi_italiani': '4', 'sposo_italiano_sposa_straniera': '1', 'sposo_straniero_sposa_italiana': '2',
       'entrambi_stranieri': '3', 'almeno_uno_straniero': '8', 'totale': '9'}
TER = {'provincia_milano': 'ITC45', 'provincia_monza_brianza': 'IT108', 'lombardia': 'ITC4', 'italia': 'IT'}
n_ok = 0
with open(os.path.join(PUL, 'istat_matrimoni_tipologia_coppia_2004_2024.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f, delimiter=';'):
        area, a = TER[r['territorio']], int(r['anno'])
        v = valori(area, a)
        for lab, c in LAB.items():
            assert abs(float(r[lab]) - v[c]) < 0.5, (area, a, lab, r[lab], v[c])
            n_ok += 1
controlli.append('tavola MA3 (demo.istat.it, con etichette): %d valori su %d coincidono, codici 1-4, 8, 9 confermati' % (n_ok, n_ok))

# conferma della quota con l'indicatore MA1 "% almeno uno straniero" (una cifra decimale)
IND = {'provincia_milano': 'ITC45', 'provincia_monza_brianza': 'IT108', 'italia': 'IT'}
n_ind, d_max = 0, 0.0
with open(os.path.join(PUL, 'istat_indicatori_nuzialita_2004_2024.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f, delimiter=';'):
        if r['territorio'] not in IND:
            continue
        v = valori(IND[r['territorio']], int(r['anno']))
        d = abs(100 * v['8'] / v['9'] - float(r['almeno_uno_straniero_pct']))
        d_max = max(d_max, d)
        n_ind += 1
assert d_max < 0.06, d_max
controlli.append('indicatore MA1 "%% almeno uno straniero": %d righe, scarto massimo %.3f punti (arrotondamento)' % (n_ind, d_max))

# la percentuale pubblicata da ISTAT nel file SDMX (MARRGPOP) coincide dal 2009 (confini uguali)
for area in NOMI:
    for a in ANNI:
        if area == 'ITC45' and a <= 2008:
            continue
        v = valori(area, a)
        assert abs(100 * v['8'] / v['9'] - P[(area, a, '8')]) < 0.06, (area, a)
controlli.append('quota calcolata = percentuale ISTAT del file SDMX (MARRGPOP) per tutte le aree e gli anni a confini uguali')


def q(v):
    return round(100 * v['8'] / v['9'], 4)


serie = {}
for area in NOMI:
    rows = [valori(area, a) for a in ANNI]
    serie[area] = dict(nome=NOMI[area], q=[q(v) for v in rows], n=[int(v['8']) for v in rows], tot=[int(v['9']) for v in rows])

mi = {a: valori('ITC45', a) for a in ANNI}
tipi = {str(a): dict(it_str=int(mi[a]['1']), str_it=int(mi[a]['2']), str_str=int(mi[a]['3']), it_it=int(mi[a]['4']), tot=int(mi[a]['9']))
        for a in ANNI}

# ---------- unioni civili ----------
U = {}
for fn in ('24_1152_DF_DCIS_UNIONICIT_1__4terr_ITC45.csv', '24_1152_DF_DCIS_UNIONICIT_1__9terr_ITE43.csv'):
    U.update(leggi(fn, lambda r: (r['REF_AREA'], int(r['TIME_PERIOD']), r['PARTNER_CITIZENCHIP'])
                   if r['DATA_TYPE'] == 'CIVILPART' and r['SEX'] == 'T' else None))
AU = list(range(2018, 2025))
for area in set(k[0] for k in U):
    for a in AU:
        g = lambda c: U[(area, a, c)]
        assert g('10') + g('11') + g('12') == g('9'), (area, a)
        assert g('10') + g('11') == g('14'), (area, a)
controlli.append('unioni civili: 10+11+12 = 9 e 10+11 = 14 in tutte le aree, 2018-2024')
# totali = tavola UC (demo.istat.it) per provincia di Milano e Italia
with open(os.path.join(PUL, 'istat_unioni_civili_2018_2024.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f, delimiter=';'):
        if r['territorio'] in ('provincia_milano', 'italia'):
            area = 'ITC45' if r['territorio'] == 'provincia_milano' else 'IT'
            assert abs(float(r['totale']) - U[(area, int(r['anno']), '9')]) < 0.5, r
controlli.append('unioni civili: totali = tavola UC di demo.istat.it (provincia di Milano e Italia, 2018-2024)')
# quale codice e' "misti": il Comune (unioni celebrate in citta') ha 8 coppie di due stranieri nel 2024, come il codice 11
cm = {}
with open(os.path.join(PUL, 'unioni_civili_milano_2016_2024.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f, delimiter=';'):
        s = {r['cit_partner1'], r['cit_partner2']}
        t = 'ita' if s == {'italiana'} else ('misti' if 'italiana' in s else 'str')
        cm[(int(r['anno']), t)] = cm.get((int(r['anno']), t), 0) + int(r['n'])
for a in AU:   # in citta' le coppie miste non possono superare quelle della provincia, e gli italiani sono la maggioranza
    assert cm[(a, 'misti')] <= U[('ITC45', a, '10')] and cm[(a, 'ita')] <= U[('ITC45', a, '12')], a
controlli.append('unioni civili: codice 10 = coppie miste, 11 = due stranieri, 12 = due italiani (confronto con il Comune, ds398)')

unioni = {}
for area in ('ITC45', 'IT', 'ITC4'):
    unioni[area] = dict(nome=NOMI[area], anni=AU, misti=[int(U[(area, a, '10')]) for a in AU], str_str=[int(U[(area, a, '11')]) for a in AU],
                        tot=[int(U[(area, a, '9')]) for a in AU])

# ---------- città di Milano (Comune) ----------
citta = {}
with open(os.path.join(OUT, 'coppie_miste_milano_2003_2024.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f, delimiter=';'):
        if r['perimetro'] == 'celebrati_a_milano' and r['anno'] in ('2004', '2024'):
            citta.setdefault(r['anno'], {})[r['rito']] = dict(n=int(r['almeno_uno_straniero']), tot=int(r['n_noti']))
assert citta['2024']['tutti']['tot'] == citta['2024']['civile']['tot'] + citta['2024']['religiosi']['tot']
controlli.append('citta\': civili + religiosi = tutti (Comune, 2024)')

J = dict(
    fonte='ISTAT, matrimoni per tipo di coppia (24_446 MATRIMONICIT_2) e unioni civili per cittadinanza (24_1152 UNIONICIT_1), scaricati il 2 dicembre 2026; Comune di Milano ds138/ds1947 per la citta\'.',
    anni=ANNI, serie=serie, grandi=GRANDI, tipi_milano=tipi, unioni=unioni, citta=citta, controlli=controlli)
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'sposi_stranieri.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(J, f, ensure_ascii=False, separators=(',', ':'))

with open(os.path.join(OUT, 'sposi_stranieri_2004_2024.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\n')
    w.writerow(['territorio', 'anno', 'sposo_italiano_sposa_straniera', 'sposo_straniero_sposa_italiana', 'entrambi_stranieri',
                'entrambi_italiani', 'almeno_uno_straniero', 'totale', 'quota_almeno_uno_straniero_pct'])
    for area in NOMI:
        for a in ANNI:
            v = valori(area, a)
            w.writerow([NOMI[area], a] + [int(v[c]) for c in COD] + [('%.1f' % (100 * v['8'] / v['9'])).replace('.', ',')])

for c in controlli:
    print('OK', c)
s = serie['ITC45']
print('Milano 2024: %.1f%% (%d su %d); 2004 %.1f%%; massimo %.1f%% nel %d' % (s['q'][-1], s['n'][-1], s['tot'][-1], s['q'][0], max(s['q']), ANNI[s['q'].index(max(s['q']))]))
print('Italia 2024: %.1f%%  Lombardia 2024: %.1f%%' % (serie['IT']['q'][-1], serie['ITC4']['q'][-1]))
print('2024 per provincia:', sorted(((round(serie[k]['q'][-1], 1), NOMI[k]) for k in NOMI), reverse=True))
print('Milano entrambi italiani:', {a: tipi[str(a)]['it_it'] for a in (2004, 2007, 2008, 2019, 2024)})
print('Milano tipi 2024:', tipi['2024'])
for area in ('ITC45', 'IT'):
    u = unioni[area]
    print('unioni', area, [(a, m + s_, t, round(100 * (m + s_) / t, 1)) for a, m, s_, t in zip(AU, u['misti'], u['str_str'], u['tot'])],
          'totale 2018-2024: %d su %d' % (sum(u['misti']) + sum(u['str_str']), sum(u['tot'])))
print('citta\':', citta)
