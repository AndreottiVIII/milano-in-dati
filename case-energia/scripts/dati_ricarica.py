# -*- coding: utf-8 -*-
"""Dati del capitolo sui punti di ricarica in Europa (pagina case-energia).
Fonti Eurostat (CC BY 4.0), file interi scaricati il 22/12/2026 in case-energia/raw/: road_if_rchtot (punti di ricarica per auto elettriche
per provincia NUTS 3, «statistiche in sviluppo»), demo_r_pjanaggr3 (abitanti), geo_labels.tsv (nomi).
Scrive docs/case-energia/data/ricarica_europa.json e ricarica_europa.csv.
Uso: python -I -X utf8 case-energia/scripts/dati_ricarica.py   (ripartibile)"""
import gzip, io, os, re, json
BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = os.path.join(BASE, 'case-energia', 'raw'); DATA = os.path.join(BASE, 'docs', 'case-energia', 'data')
def leggi(t):
    with gzip.open(os.path.join(R, t + '.tsv.gz'), 'rt', encoding='utf-8') as f:
        h = f.readline().rstrip('\n').split('\t'); dims = h[0].split('\\')[0].split(','); anni = [a.strip() for a in h[1:]]
        for l in f:
            p = l.rstrip('\n').split('\t'); k = dict(zip(dims, p[0].split(','))); v = {}
            for a, x in zip(anni, p[1:]):
                m = re.match(r'\s*(-?[\d.]+)', x)
                if m: v[a] = float(m.group(1))
            yield k, v
rc = {}
for k, v in leggi('road_if_rchtot'):
    rc.setdefault(k['acs'], {})[k['geo']] = v
pub = rc['PUB']
pop = {k['geo']: v for k, v in leggi('demo_r_pjanaggr3') if k.get('sex') == 'T' and k.get('age') == 'TOTAL'}
def abit(g):
    for a in ('2025', '2024', '2023'):
        if a in pop.get(g, {}): return pop[g][a]
lab = dict(l.rstrip('\n').split('\t')[:2] for l in io.open(os.path.join(R, 'geo_labels.tsv'), encoding='utf-8') if '\t' in l)
NOMI = {'ITC4C': 'Milano', 'ITI43': 'Roma', 'ITC11': 'Torino', 'ITF33': 'Napoli', 'ITC47': 'Brescia', 'ITH55': 'Bologna', 'ITC46': 'Bergamo',
        'NL32B': 'Amsterdam', 'NL329': 'Amsterdam', 'NL33C': 'Rotterdam', 'NL366': 'Rotterdam', 'BE100': 'Bruxelles', 'BE211': 'Anversa', 'FR101': 'Parigi', 'DE300': 'Berlino',
        'AT130': 'Vienna', 'ES300': 'Madrid', 'ES511': 'Barcellona', 'DE600': 'Amburgo', 'DE212': 'Monaco di Baviera', 'SE110': 'Stoccolma', 'SE232': 'Göteborg',
        'DK011': 'Copenaghen', 'FI1B1': 'Helsinki', 'PT1A0': 'Lisbona', 'PT170': 'Lisbona', 'CZ010': 'Praga', 'HU110': 'Budapest', 'PL911': 'Varsavia', 'SE224': 'Malmö (Skåne)'}
prov = lambda g: len(g) == 5 and g[:2].isalpha() and not g.endswith('ZZZ') and 'Z' not in g[3:]
M = 'ITC4C'
cl = sorted(((v['2025'], g) for g, v in pub.items() if prov(g) and '2025' in v), reverse=True)
paesi = len({g[:2] for _, g in cl})
pos_n = [g for _, g in cl].index(M) + 1
pos_it = [g for _, g in cl if g.startswith('IT')].index(M) + 1
grandi = sorted(((int(n), int(abit(g)), g) for n, g in cl if (abit(g) or 0) >= 1e6), key=lambda x: -x[0] / x[1])
righe = [[NOMI.get(g, lab.get(g, g)), g[:2], round(n / p * 1e5, 1), n, p] for n, p, g in grandi]
pos_ab = [g for _, _, g in grandi].index(M) + 1
out = {'anno': 2025, 'milano': {a: int(x) for a, x in sorted(pub[M].items())},
       'liberi': int(rc['PUB_NRSTR'][M]['2025']), 'limitati': int(rc['PUB_RSTR'][M]['2025']),
       'pos_numero': pos_n, 'n_province': len(cl), 'n_paesi': paesi, 'pos_italia': pos_it, 'pos_abitanti': pos_ab, 'grandi': righe}
os.makedirs(DATA, exist_ok=True)
io.open(os.path.join(DATA, 'ricarica_europa.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
io.open(os.path.join(DATA, 'ricarica_europa.csv'), 'w', encoding='utf-8', newline='\n').write(
    'provincia;paese;punti_ogni_100mila;punti_2025;abitanti\n' + ''.join('%s;%s;%s;%d;%d\n' % (a, b, str(c).replace('.', ','), d, e) for a, b, c, d, e in righe))
print({k: v for k, v in out.items() if k != 'grandi'}); print(len(righe), 'grandi')
for i, x in enumerate(righe):
    if i < 12 or x[1] == 'IT' or x[0] in ('Parigi', 'Berlino', 'Vienna', 'Madrid'): print(i + 1, x[0], x[2], 'uno ogni', round(x[4] / x[3]))
