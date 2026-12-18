"""Serie lunga dell'area milanese (Milano + Monza e Brianza + Lodi) e dell'Italia estesa al 2025.
Uso: python -I -X utf8 06_area_2025.py <cartella omicidi> <cartella milano-in-dati> [file_2025.csv]
Scrive docs/omicidi/data/area_milanese_italia_1983_2025.csv (nuovo; il file 1983-2024 resta com'e': lo usa anche il quiz).

FONTI
- docs/omicidi/data/area_milanese_italia_1983_2024.csv (gia' pubblicato, da 03_serie.py e pagina.py) e
  <omicidi>/pulito/serie_lunga_polizia_1983_2024.csv (popolazione media degli anni fino al 2024);
- file_2025.csv (default <omicidi>/raw/istat_delitti_province_ids/df1_HOM_aree_milanesi_2022_2025.csv): ISTAT
  73_67_DF_DCCV_DELITTIPS_1, omicidi volontari consumati (INTENHOM) e tentati (ATTEMPHOM), Italia, Milano, Monza e Brianza,
  Lodi, 2022-2025, scaricato il 18/12/2026:
  https://esploradati.istat.it/SDMXWS/rest/data/73_67_DF_DCCV_DELITTIPS_1/A.ITC45+IT108+ITC49+IT.CRIMEN.INTENHOM+ATTEMPHOM..?startPeriod=2022
  (copia: _idee/corriere_2026-12-18/fonti/raw/istat/delittips_omicidi_area.csv nella cartella principale);
- <omicidi>/raw/istat_popolazione/pop_*.csv (ISTAT, residenti al 1 gennaio, gia' scaricati il 5/11/2026: hanno anche il 1/1/2026).

METODO (lo stesso di 03_serie.py)
- tasso = omicidi / media dei residenti al 1 gennaio dell'anno e dell'anno dopo x 100.000; per l'area le tre province si
  sommano prima al 1 gennaio, poi si fa la media;
- tasso a 5 anni centrato = somma degli omicidi di 5 anni / somma delle popolazioni medie, se ci sono tutti e 5.

CONTROLLI (il programma si ferma se uno fallisce)
1. nel file 2025 gli anni 2022-2024 sono uguali al file pubblicato (omicidi e tentati, area e Italia);
2. la popolazione media del 2024 ricalcolata qui e' uguale a quella della serie pulita, e il tasso 2024 torna;
3. i tassi a 5 anni gia' pubblicati (fino al 2022) non cambiano.
"""
import csv, os, sys, collections
B, ROOT = sys.argv[1], sys.argv[2]
F25 = sys.argv[3] if len(sys.argv) > 3 else os.path.join(B, 'raw', 'istat_delitti_province_ids', 'df1_HOM_aree_milanesi_2022_2025.csv')
D = os.path.join(ROOT, 'docs', 'omicidi', 'data')
NUOVO = 2025
AREA_COD = ('ITC45', 'IT108', 'ITC49')
AREA = 'Area milanese (Milano+Monza+Lodi)'


def check(nome, ok, info=''):
    print(('OK     ' if ok else 'ERRORE ') + nome, info)
    if not ok:
        raise SystemExit(1)


rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig')))
old = rd(os.path.join(D, 'area_milanese_italia_1983_2024.csv'))
cols = list(old[0].keys())
byy = {int(r['anno']): r for r in old}
check('file pubblicato 1983-2024', min(byy) == 1983 and max(byy) == NUOVO - 1 and len(byy) == 42)

# conteggi 2022-2025
cnt = {}
for r in rd(F25):
    if r['DATA_TYPE'] == 'CRIMEN' and r['Y_KNOWN_OFFENDER_IDEN'] == '9' and r['REFERENCE_PERIOD_CRIME'] == 'YRDUR' and r['OBS_VALUE']:
        cnt[(r['REF_AREA'], r['TYPE_CRIME'], int(r['TIME_PERIOD']))] = int(float(r['OBS_VALUE']))
area = lambda t, y: sum(cnt[(c, t, y)] for c in AREA_COD)
diff = []
for y in range(2022, NUOVO):
    for got, exp in ((area('INTENHOM', y), byy[y]['omicidi']), (area('ATTEMPHOM', y), byy[y]['tentati']),
                     (cnt[('IT', 'INTENHOM', y)], byy[y]['italia_omicidi'])):
        if got != int(exp):
            diff.append((y, got, exp))
check('1. 2022-2024 uguali al file pubblicato', not diff, diff)

# popolazione al 1 gennaio (stessa lettura di 03_serie.py: i file successivi prevalgono)
pop = collections.defaultdict(dict)
for fn in ('pop_1982_1991.csv', 'pop_1992_2001.csv', 'pop_2002_2019.csv', 'pop_2019_ult.csv'):
    for r in rd(os.path.join(B, 'raw', 'istat_popolazione', fn)):
        if r['DATA_TYPE'] == 'JAN' and r['OBS_VALUE']:
            pop[r['REF_AREA']][int(r['TIME_PERIOD'])] = int(float(r['OBS_VALUE']))


def somma_pop(aree, y):
    jan = lambda k: sum(pop[a].get(k, 0) for a in aree) or None
    a, b = jan(y), jan(y + 1)
    if a and b:
        return (a + b) / 2
    return a or b


check('residenti al 1/1/2025 e 1/1/2026 per le tre province e l\'Italia',
      all(pop[a].get(k) for a in AREA_COD + ('IT',) for k in (NUOVO, NUOVO + 1)))
serie = rd(os.path.join(B, 'pulito', 'serie_lunga_polizia_1983_2024.csv'))
pm = {(r['territorio'], int(r['anno'])): float(r['popolazione_media']) for r in serie if r['territorio'] in (AREA, 'Italia')}
p24a, p24i = somma_pop(AREA_COD, NUOVO - 1), somma_pop(('IT',), NUOVO - 1)
check('2. popolazione media 2024 uguale alla serie pulita', round(p24a) == pm[(AREA, NUOVO - 1)] and round(p24i) == pm[('Italia', NUOVO - 1)],
      (round(p24a), pm[(AREA, NUOVO - 1)], round(p24i), pm[('Italia', NUOVO - 1)]))
check('2. tasso 2024 torna', round(18 / p24a * 1e5, 2) == float(byy[NUOVO - 1]['tasso']) and round(326 / p24i * 1e5, 2) == float(byy[NUOVO - 1]['italia_tasso']))

p25a, p25i = somma_pop(AREA_COD, NUOVO), somma_pop(('IT',), NUOVO)
pm[(AREA, NUOVO)], pm[('Italia', NUOVO)] = round(p25a), round(p25i)
om = {('a', int(r['anno'])): int(r['omicidi']) for r in old}
om.update({('i', int(r['anno'])): int(r['italia_omicidi']) for r in old})
om[('a', NUOVO)], om[('i', NUOVO)] = area('INTENHOM', NUOVO), cnt[('IT', 'INTENHOM', NUOVO)]


def t5(k, terr, y):
    ys = range(y - 2, y + 3)
    if not all((k, z) in om and (terr, z) in pm for z in ys):
        return ''
    return round(sum(om[(k, z)] for z in ys) / sum(pm[(terr, z)] for z in ys) * 1e5, 3)


diff = [(y, t5('a', AREA, y), byy[y]['tasso_5anni']) for y in range(1985, 2023) if byy[y]['tasso_5anni'] != '' and t5('a', AREA, y) != float(byy[y]['tasso_5anni'])]
diff += [(y, t5('i', 'Italia', y), byy[y]['italia_tasso_5anni']) for y in range(1985, 2023) if byy[y]['italia_tasso_5anni'] != '' and t5('i', 'Italia', y) != float(byy[y]['italia_tasso_5anni'])]
check('3. tassi a 5 anni gia\' pubblicati invariati', not diff, diff[:5])

rows = [dict(r) for r in old]
rows.append({'anno': NUOVO, 'omicidi': om[('a', NUOVO)], 'tentati': area('ATTEMPHOM', NUOVO), 'tasso': round(om[('a', NUOVO)] / p25a * 1e5, 2),
             'tasso_5anni': '', 'italia_omicidi': om[('i', NUOVO)], 'italia_tasso': round(om[('i', NUOVO)] / p25i * 1e5, 2),
             'italia_tasso_5anni': '', 'fonte': 'ISTAT DCCV_DELITTIPS_1 (SDI)'})
for r in rows:  # i tassi a 5 anni che il 2025 rende calcolabili (2023)
    y = int(r['anno'])
    if r['tasso_5anni'] == '':
        r['tasso_5anni'] = t5('a', AREA, y)
    if r['italia_tasso_5anni'] == '':
        r['italia_tasso_5anni'] = t5('i', 'Italia', y)
with open(os.path.join(D, 'area_milanese_italia_1983_2025.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)

z = rows[-1]
print(f"\n2025 area milanese: {z['omicidi']} omicidi ({'+'.join(str(cnt[(c, 'INTENHOM', NUOVO)]) for c in AREA_COD)}), tentati {z['tentati']}, "
      f"popolazione media {round(p25a)}, tasso {z['tasso']} | Italia {z['italia_omicidi']}, tasso {z['italia_tasso']}")
tas = {int(r['anno']): (float(r['tasso']), float(r['italia_tasso'])) for r in rows}
m = lambda a, b, i: sum(tas[y][i] for y in range(a, b + 1)) / (b - a + 1)
for a, b in ((2020, 2024), (NUOVO - 4, NUOVO)):
    print(f"media dei tassi {a}-{b}: area {m(a, b, 0):.4f} (calo da 1990-92 {(m(a, b, 0) / m(1990, 1992, 0) - 1) * 100:.1f}%), "
          f"Italia {m(a, b, 1):.4f} ({(m(a, b, 1) / m(1990, 1992, 1) - 1) * 100:.1f}%)")
print('anni sotto l\'Italia:', sum(1 for y in tas if tas[y][0] < tas[y][1]), 'su', len(tas), '| uguali:', [y for y in tas if tas[y][0] == tas[y][1]],
      '| sopra:', [y for y in tas if tas[y][0] > tas[y][1]])
print('scritto area_milanese_italia_1983_2025.csv,', len(rows), 'anni')
