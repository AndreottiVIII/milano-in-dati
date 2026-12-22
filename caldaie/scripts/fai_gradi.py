"""Gradi giorno di riscaldamento e raffrescamento in provincia di Milano, per il capitolo sul clima della pagina Caldaie.
Fonte: Eurostat, «Cooling and heating degree days by NUTS 3 region - annual data», tavola nrg_chddr2_a (CC BY 4.0),
file intero scaricato il 22/12/2026 (tavola aggiornata da Eurostat l'8/5/2026) e tenuto in caldaie/raw/.
Metodo Eurostat (nota nrg_chdd_esms): riscaldamento = somma di (18 - Tmedia) nei giorni con Tmedia <= 15 °C;
raffrescamento = somma di (Tmedia - 21) nei giorni con Tmedia >= 24 °C; temperature dalla griglia JRC-MARS a 25 km,
media sulla provincia (NUTS 3, ITC4C = Milano).
Uso: python -I -X utf8 caldaie/scripts/fai_gradi.py  ->  bozze-grafici/caldaie-v2/data/gradi.json (non scarica nulla)."""
import gzip, io, os, json, statistics

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(R, 'caldaie', 'raw', 'nrg_chddr2_a.tsv.gz')
OUT = os.path.join(R, 'bozze-grafici', 'caldaie-v2', 'data', 'gradi.json')
ANNI = list(range(1980, 2026))
v = {}
with gzip.open(F, 'rt', encoding='utf-8') as h:
    tempi = [t.strip() for t in h.readline().rstrip('\n').split('\t')[1:]]
    for riga in h:
        p = riga.rstrip('\n').split('\t')
        k = p[0].split(',')
        if k[3] != 'ITC4C':
            continue
        d = {}
        for t, x in zip(tempi, p[1:]):
            x = x.strip().split(' ')[0]
            if x and x != ':':
                d[int(t)] = float(x)
        v[k[2]] = d
hdd = [round(v['HDD'][a], 1) for a in ANNI]
cdd = [round(v['CDD'][a], 1) for a in ANNI]
media = lambda s, a0, a1: statistics.mean(v[s][a] for a in range(a0, a1 + 1))
J = {'anni': ANNI, 'hdd': hdd, 'cdd': cdd,
     'base': {'da': 1980, 'a': 1989, 'hdd': round(media('HDD', 1980, 1989), 1), 'cdd': round(media('CDD', 1980, 1989), 1)},
     'oggi': {'da': 2020, 'a': 2025, 'hdd': round(media('HDD', 2020, 2025), 1), 'cdd': round(media('CDD', 2020, 2025), 1)}}
json.dump(J, io.open(OUT, 'w', encoding='utf-8'), separators=(',', ':'))
print(OUT, os.path.getsize(OUT), 'byte')
print('base', J['base'], 'oggi', J['oggi'])
for s in ('hdd', 'cdd'):
    print(s, 'indice', round(100 * J['oggi'][s] / J['base'][s]), 'min', min(zip(J[s], ANNI)), 'max', max(zip(J[s], ANNI)))
