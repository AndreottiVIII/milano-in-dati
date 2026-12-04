"""Regime patrimoniale degli sposi: quota di matrimoni in comunione dei beni, provincia di Milano, Italia, Lombardia
e grandi province, 2004-2024 (pagina Matrimoni).

FONTE E METODO
- ISTAT, tavola SDMX 24_186_DF_DCIS_MATRDEMO_8 (matrimoni per regime patrimoniale e titolo di studio degli sposi),
  scaricata il 2 dicembre 2026; copie locali in istat_scarico_2026-12/raw/ (solo lettura, nessuna richiesta online):
  file __4terr_ITC45 (IT, ITC4, ITC45) e __9terr_ITE43 (altre province).
  Si usano solo le righe con titolo di studio 99 (tutti) per lo sposo e per la sposa; DATA_TYPE = MARRG_FROM2017.
  MARIT_PROPER_SYSTEMS: ALL = totale, COMLS e COMPS = le due voci. I file non hanno etichette: quale delle due e' la
  comunione si ricava dal confronto con un secondo file che le etichette le ha (sotto).
- Secondo file di conferma (con etichette): matrimoni/pulito/istat_indicatori_nuzialita_2004_2024.csv, cioe' la tavola MA1
  di demo.istat.it (scaricata il 1 novembre 2026, confini attuali), colonna «Regime di comunione dei beni - %»
  (campo jownpp_110 del file grezzo matrimoni/raw/istat_demo/ma1_q3_indicatori_*.json). Copre provincia di Milano,
  provincia di Monza e Brianza e Italia, 2004-2024.
- ATTENZIONE CONFINI (come nel capitolo «Sposi di due paesi», scripts/sposi_stranieri.py): nel file SDMX ITC45 dal 2004
  al 2008 comprende ancora Monza e Brianza. Per quegli anni si toglie IT108 (dato nello stesso file), voce per voce.
  Il controllo sotto verifica che il risultato coincida con la tavola MA1 a confini attuali. Le altre province non cambiano.
- Quota = COMPS / ALL x 100. Non si sommano mai voci di livelli diversi (ALL non entra nelle somme).

Uso: python -I -X utf8 comunione_beni.py <percorso assoluto di milano-in-dati>
Scrive docs/matrimoni/data/comunione_beni.json e docs/matrimoni/data/comunione_beni_2004_2024.csv.
"""
import csv, json, os, sys

R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'matrimoni', 'data')
PUL = os.path.join(R, 'matrimoni', 'pulito')

NOMI = {'ITC45': 'Milano', 'IT': 'Italia', 'ITC4': 'Lombardia', 'ITC11': 'Torino', 'ITC33': 'Genova', 'ITD55': 'Bologna',
        'ITE14': 'Firenze', 'ITE43': 'Roma', 'ITF33': 'Napoli', 'IT108': 'Monza e Brianza', 'ITC46': 'Bergamo', 'ITC47': 'Brescia'}
GRANDI = ['ITC11', 'ITC33', 'ITD55', 'ITE14', 'ITE43', 'IT108']   # nel grafico, in grigio (Napoli a parte)
ANNI = list(range(2004, 2025))
COD = ['ALL', 'COMLS', 'COMPS']

M = {}
for fn in ('24_186_DF_DCIS_MATRDEMO_8__4terr_ITC45.csv', '24_186_DF_DCIS_MATRDEMO_8__9terr_ITE43.csv'):
    with open(os.path.join(RAW, fn), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            if (r['DATA_TYPE'] != 'MARRG_FROM2017' or r['EDU_LEV_BRIDEGROOM'] != '99' or r['EDU_LEV_BRIDE'] != '99'
                    or r['MARRIAGE_RITE'] != 'ALL' or r['MONTH_CELEBRATION'] != 'YEAR' or r['MARITAL_STATUS_BRIDEGRO'] != '99'
                    or r['MARITAL_STATUS_BRIDE'] != '99' or r['OBS_VALUE'] in ('', None)):
                continue
            k = (r['REF_AREA'], int(r['TIME_PERIOD']), r['MARIT_PROPER_SYSTEMS'])
            assert k not in M or M[k] == float(r['OBS_VALUE']), k   # nessun doppione in disaccordo
            M[k] = float(r['OBS_VALUE'])


# totali dei matrimoni dal file per tipo di coppia (MATRIMONICIT_2, codice 9 = totale), gia' usato nella pagina
T = {}
for fn in ('24_446_DF_DCIS_MATRIMONICIT_2__4terr_ITC45.csv', '24_446_DF_DCIS_MATRIMONICIT_2__9terr_ITE43.csv'):
    with open(os.path.join(RAW, fn), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            if r['DATA_TYPE'] == 'MARRG_FROM2017' and r['TYPE_OF_COUPLE'] == '9':
                T[(r['REF_AREA'], int(r['TIME_PERIOD']))] = float(r['OBS_VALUE'])

# indicatore MA1 (demo.istat.it, confini attuali): % comunione per provincia di Milano, Monza e Brianza, Italia
IND = {'provincia_milano': 'ITC45', 'provincia_monza_brianza': 'IT108', 'italia': 'IT'}
MA1 = {}
with open(os.path.join(PUL, 'istat_indicatori_nuzialita_2004_2024.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f, delimiter=';'):
        if r['territorio'] in IND:
            MA1[(IND[r['territorio']], int(r['anno']))] = float(r['comunione_beni_pct'])

VECCHI = range(2004, 2010)   # in QUESTO file ITC45 ha i vecchi confini (con Monza) fino al 2009, e IT108 manca prima del 2010


def valori(area, a):
    v = {c: M[(area, a, c)] for c in COD}
    if area == 'ITC45' and a in VECCHI:
        # togli Monza e Brianza: totale dal file per tipo di coppia, comunione = totale x % MA1 di Monza (stima, +-1-2 matrimoni)
        tot_mb = T[('IT108', a)]
        com_mb = round(tot_mb * MA1[('IT108', a)] / 100)
        v = {'ALL': v['ALL'] - tot_mb, 'COMPS': v['COMPS'] - com_mb, 'COMLS': v['COMLS'] - (tot_mb - com_mb)}
    return v


controlli = []
# vecchi confini: nel file per tipo di coppia ITC45 comprende Monza fino al 2008 (gia' visto in sposi_stranieri.py);
# in questo file fino al 2009. Il totale 2009 lo dimostra: qui ITC45 = ITC45 + IT108 dell'altro file.
for a in VECCHI:
    assert ('IT108', a, 'ALL') not in M, a
    atteso = T[('ITC45', a)] if a <= 2008 else T[('ITC45', a)] + T[('IT108', a)]
    assert M[('ITC45', a, 'ALL')] == atteso, a
controlli.append('ITC45 2004-2009 in questo file = provincia attuale + Monza e Brianza (nel 2009: %d = %d + %d, totali del file per '
                 'tipo di coppia); Monza e Brianza tolta per quegli anni' % (M[('ITC45', 2009, 'ALL')], T[('ITC45', 2009)], T[('IT108', 2009)]))
for area in NOMI:
    for a in ANNI:
        if area == 'IT108' and a in VECCHI:
            continue
        v = valori(area, a)
        assert v['COMLS'] + v['COMPS'] == v['ALL'], (area, a)
        atteso = T[(area, a)] - (T[('IT108', a)] if area == 'ITC45' and a <= 2008 else 0)
        assert v['ALL'] == atteso, (area, a, v['ALL'], atteso)
controlli.append('COMLS + COMPS = totale, e totale = file per tipo di coppia (24_446 MATRIMONICIT_2), in tutte le aree e gli anni '
                 '(Monza e Brianza dal 2010)')

# conferma con l'indicatore MA1 «Regime di comunione dei beni - %» (demo.istat.it, etichette, confini attuali, 1 decimale).
# Prova piena dal 2010 (nessuna stima): COMPS coincide, COMLS no.
n_ind, d_comps, d_comls = 0, 0.0, 0.0
for (area, a), x in MA1.items():
    if a in VECCHI:
        continue
    v = valori(area, a)
    d_comps = max(d_comps, abs(100 * v['COMPS'] / v['ALL'] - x))
    d_comls = max(d_comls, abs(100 * v['COMLS'] / v['ALL'] - x))
    n_ind += 1
assert n_ind == 45, n_ind
assert d_comps < 0.06, d_comps          # COMPS = comunione, entro l'arrotondamento
assert d_comls > 10, d_comls            # COMLS non lo e'
controlli.append('indicatore MA1 «Regime di comunione dei beni - %%» (demo.istat.it), 2010-2024: %d valori (Milano, Monza e Brianza, '
                 'Italia), COMPS coincide con scarto massimo %.3f punti (arrotondamento); COMLS se ne allontana fino a %.1f punti. '
                 'Quindi COMPS = comunione' % (n_ind, d_comps, d_comls))
# Italia anche 2004-2009 (confini nazionali fissi)
d_it = max(abs(100 * valori('IT', a)['COMPS'] / valori('IT', a)['ALL'] - MA1[('IT', a)]) for a in VECCHI)
assert d_it < 0.06, d_it
# Milano 2004-2009 a confini attuali (dopo aver tolto Monza con la stima) = MA1 della provincia di Milano
d_mi = max(abs(100 * valori('ITC45', a)['COMPS'] / valori('ITC45', a)['ALL'] - MA1[('ITC45', a)]) for a in VECCHI)
assert d_mi < 0.07, d_mi
controlli.append('2004-2009: Italia coincide con MA1 (scarto %.3f); provincia di Milano a confini attuali, tolta Monza, coincide '
                 'con MA1 (scarto massimo %.3f punti)' % (d_it, d_mi))
# stesso controllo sul file grezzo JSON (provincia di Milano), per escludere errori di copia nel file pulito
with open(os.path.join(R, 'matrimoni', 'raw', 'istat_demo', 'ma1_q3_indicatori_provincia_milano.json'), encoding='utf-8') as f:
    js = json.load(f)
tit = {c['data']: c['title'] for c in js['datatable']['columns']}
assert tit['jownpp_110'] == 'Regime di comunione dei beni - %', tit['jownpp_110']
for r in js['datatable']['data']:
    v = valori('ITC45', int(r['anno']))
    assert abs(100 * v['COMPS'] / v['ALL'] - float(r['jownpp_110'].replace(',', '.'))) < 0.06, r['anno']
controlli.append('file grezzo MA1 (JSON) della provincia di Milano: colonna jownpp_110 = «Regime di comunione dei beni - %», coincide')


def q(v):
    return round(100 * v['COMPS'] / v['ALL'], 4)


serie = {}
for area in NOMI:
    rows = [None if (area == 'IT108' and a in VECCHI) else valori(area, a) for a in ANNI]   # Monza e Brianza solo dal 2010
    serie[area] = dict(nome=NOMI[area], q=[q(v) if v else None for v in rows], n=[int(v['COMPS']) if v else None for v in rows],
                       tot=[int(v['ALL']) if v else None for v in rows])

J = dict(
    fonte='ISTAT, matrimoni per regime patrimoniale (24_186 MATRDEMO_8), scaricati il 2 dicembre 2026; '
          'conferma: ISTAT demo.istat.it, tavola MA1 (indicatori di nuzialita\').',
    anni=ANNI, serie=serie, grandi=GRANDI, controlli=controlli)
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'comunione_beni.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(J, f, ensure_ascii=False, separators=(',', ':'))

with open(os.path.join(OUT, 'comunione_beni_2004_2024.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\n')
    w.writerow(['territorio', 'anno', 'comunione_dei_beni', 'separazione_dei_beni', 'totale', 'quota_comunione_pct'])
    for area in NOMI:
        for a in ANNI:
            if area == 'IT108' and a in VECCHI:
                continue
            v = valori(area, a)
            w.writerow([NOMI[area], a, int(v['COMPS']), int(v['COMLS']), int(v['ALL']),
                        ('%.1f' % (100 * v['COMPS'] / v['ALL'])).replace('.', ',')])

for c in controlli:
    print('OK', c)
for area in NOMI:
    s = serie[area]
    print('%-16s' % s['nome'], ' '.join('%d:%s' % (a, '-' if s['q'][i] is None else '%.1f' % s['q'][i]) for i, a in enumerate(ANNI) if a % 5 == 4 or a == 2010),
          '(n 2024 %d su %d)' % (s['n'][-1], s['tot'][-1]))
# anno in cui Milano supera l'Italia
for i, a in enumerate(ANNI):
    print(a, round(serie['ITC45']['q'][i], 1), round(serie['IT']['q'][i], 1), round(serie['ITF33']['q'][i], 1),
          'MI>IT' if serie['ITC45']['q'][i] > serie['IT']['q'][i] else '')
