"""Prezzo del biglietto (1948-1978) e biglietti venduti (1936-1941, 1995-2010) nel comune di Milano.

I numeri degli Annuari statistici italiani (ASI) sono stati letti guardando l'immagine della pagina (dicembre 2026), non dal testo OCR.
Per ogni riga: volume, pagina del PDF, pagina stampata, tavola. Dove due volumi danno lo stesso anno vale il più recente.
Uscita: docs/cinema-spariti/data/prezzi.json e biglietti.json, più i CSV in cinema-spariti/pulito/.
Uso: python -X utf8 12_prezzi_biglietti.py
"""
import csv, glob, json, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(R, 'docs', 'cinema-spariti', 'data')
PUL = os.path.join(R, 'cinema-spariti', 'pulito')
os.makedirs(OUT, exist_ok=True)

# anno, cinema, taglio capelli uomo, tram o trasporti urbani, taxi (4 persone, 2 km), volume, pag. PDF, pag. stampata, tavola
PREZZI = [
 (1948,   93,  133,  15,  210, '1949-50', 422, 375, '385'),
 (1949,  116,  146,  20,  193, '1952', 408, 348, '342'),
 (1950,  132,  164,  20,  208, '1953', 385, 328, '331'),
 (1951,  144,  214,  21,  223, '1953', 385, 328, '331'),
 (1952,  153,  243,  20,  243, '1953', 385, 328, '331'),
 (1953,  173,  250,  25,  243, '1954', 356, 303, '317'),
 (1954,  180,  273,  25,  223, '1955', 341, 305, '346'),
 (1955,  194,  290,  25,  223, '1956', 388, 352, '377'),
 (1956,  198,  305,  25,  223, '1957', 391, 350, '367'),
 (1957,  199,  312,  30,  223, '1958', 350, 304, '331'),
 (1958,  199,  317,  30,  223, '1959', 379, 312, '341'),
 (1959,  213,  350,  35,  223, '1960', 389, 315, '343'),
 (1960,  233,  350,  35,  223, '1961', 409, 328, '339'),
 (1961,  262,  358,  35,  223, '1962', 432, 356, '342'),
 (1962,  307,  400,  35,  223, '1963', 419, 337, '340'),
 (1963,  323,  425,  36,  223, '1964', 400, 330, '339'),
 (1964,  332,  500,  50,  263, '1965', 426, 349, '346'),
 (1965,  353,  505,  62,  283, '1966', 419, 347, '352'),
 (1966,  383,  574,  70,  283, '1967', 434, 360, '351'),
 (1967,  414,  603,  70,  319, '1968', 377, 301, '319'),
 (1968,  437,  645,  70,  322, '1969', 335, 309, '326'),
 (1969,  476,  663,  70,  322, '1970', 392, 314, '331'),
 (1970,  484,  802,  70,  394, '1971', 381, 305, '309'),
 (1971,  500,  870,  70,  400, '1972', 423, 349, '324'),
 (1972,  533,  935,  70,  400, '1973', 419, 337, '325'),
 (1973,  599, 1162,  70,  456, '1974', 429, 383, '334'),
 (1974,  706, 1361,  73,  531, '1975', 411, 383, '333'),
 (1975,  816, 1642, 100,  617, '1976', 398, 350, '319'),
 (1976, 1241, 1984, 100,  794, '1977', 364, 316, '297'),
 (1977, 1287, 2492, 117, 1006, '1978', 329, 285, '278'),
 (1978, 1404, 3038, 200, 1102, '1979', 348, 302, '287'),
]
assert [p[0] for p in PREZZI] == list(range(1948, 1979))

# anno, biglietti, incasso in migliaia di lire, volume, pag. PDF, pag. stampata
ASI = [
 (1936, 24192078, 54092, '1938', 293, 285),
 (1937, 27855548, 62175, '1939', 343, 321),
 (1938, 29950872, 66597, '1940', 93, 81),
 (1939, 28716234, 64018, '1941', 331, 309),
 (1940, 27483348, 69316, '1942', 188, 170),
 (1941, 28427015, 86582, '1943', 200, 184),
]
# 1998: il file del Comune ripete il 1999; vale ISTAT, Statistiche culturali 1998, tav. 6.11
ISTAT98 = 7525249

pop = {int(r['anno']): int(r['popolazione_calcolata']) for r in csv.DictReader(
    open(os.path.join(R, 'censimenti', 'pulito', 'popolazione_milano_annuale_1880_calcolata.csv'), encoding='utf-8-sig'))}
com = {}
for r in csv.DictReader(open(glob.glob(os.path.join(R, 'cinema-spariti', 'raw', 'comune', 'ds157*', '*.csv'))[0], encoding='utf-8-sig'), delimiter=';'):
    if r['Manifestazioni'].strip().lower() == 'attività cinematografica' and r['Numero Ingressi'].strip():
        com[int(r['ANNO'])] = int(r['Numero Ingressi'].replace('.', ''))
assert com[1998] == com[1999] == 6619809, 'il Comune ha corretto il 1998: rivedere'

big = []
for a, n, inc, vol, pdf, pag in ASI:
    big.append({'a': a, 'n': n, 'pop': pop[a], 't': round(n / pop[a], 2), 'f': 'ISTAT, Annuario statistico italiano %s, p. %d' % (vol, pag), 'pdf': pdf, 'incasso_migliaia_lire': inc})
for a in range(1995, 2011):
    n = ISTAT98 if a == 1998 else com.get(a)
    f = 'ISTAT, Statistiche culturali 1998, tav. 6.11' if a == 1998 else 'Comune di Milano, dati aperti, ds157'
    big.append({'a': a, 'n': n, 'pop': pop[a], 't': round(n / pop[a], 2) if n else None, 'f': f if n else 'dato mancante nel file del Comune'})

json.dump({'nota': 'Biglietti del cinema venduti nel comune di Milano. n = biglietti, pop = residenti (popolazione calcolata, Comune di Milano ds1494), t = biglietti per residente. Dal 1942 al 1994 non c’è il dato per Milano nelle fonti aperte trovate; 2005 manca.', 'anni': big},
          open(os.path.join(OUT, 'biglietti.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
json.dump({'nota': 'Milano, prezzi medi in lire dell’anno. ci = cinema, ca = taglio di capelli da uomo, tr = biglietto del tram o dei trasporti urbani, ta = taxi (4 persone, 2 km). Fonte: ISTAT, Annuario statistico italiano, volume e pagina stampata per ogni anno. Dal gennaio 1953 cambiano le regole di rilevazione: gli anni fino al 1952 non sono confrontabili con i successivi.',
           'anni': [{'a': p[0], 'ci': p[1], 'ca': p[2], 'tr': p[3], 'ta': p[4], 'vol': p[5], 'pag': p[7], 'tav': p[8], 'pdf': p[6]} for p in PREZZI]},
          open(os.path.join(OUT, 'prezzi.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
with open(os.path.join(PUL, 'prezzi_1948_1978.csv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh); w.writerow(['anno', 'cinema_lire', 'taglio_capelli_uomo_lire', 'tram_lire', 'taxi_4persone_2km_lire', 'volume_asi', 'pagina_pdf', 'pagina_stampata', 'tavola']); w.writerows(PREZZI)
with open(os.path.join(PUL, 'biglietti_1936_2010.csv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh); w.writerow(['anno', 'biglietti', 'residenti', 'biglietti_per_residente', 'fonte', 'pagina_pdf'])
    for b in big: w.writerow([b['a'], b['n'] or '', b['pop'], b['t'] if b['t'] is not None else '', b['f'], b.get('pdf', '')])
print('; '.join('%d: %s' % (b['a'], b['t']) for b in big))
for p in PREZZI: print(p[0], p[1], 'capelli %.2f tram %.2f taxi %.2f' % tuple(x / p[1] for x in p[2:5]))
