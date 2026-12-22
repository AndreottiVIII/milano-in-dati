# -*- coding: utf-8 -*-
"""Dati del capitolo «Milano in Europa» (pagina reati). Fonti: Eurostat, CC BY 4.0, file interi scaricati il 22/12/2026 in reati/raw/:
crim_gen_reg (reati registrati dalla polizia per provincia NUTS 3) e demo_r_pjanaggr3 (abitanti al 1 gennaio); geo_labels.tsv (nomi GEO).
Regola: province con almeno 1 milione di abitanti; tasso = reati / abitanti * 100.000. Scrive docs/reati/data/europa.json (pagina)
ed europa_province_2023.csv (file da scaricare). Uso: python -I -X utf8 reati/scripts/dati_reati_europa.py  (ripartibile)"""
import gzip, sys, os, re, io, json
sys.stdout.reconfigure(encoding='utf-8')
QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(QUI))
R = os.path.join(BASE, 'reati', 'raw')
DATA = os.path.join(BASE, 'docs', 'reati', 'data')
def leggi(t):
    f = gzip.open(os.path.join(R, t + '.tsv.gz'), 'rt', encoding='utf-8'); h = f.readline().rstrip('\n').split('\t')
    dims = h[0].split('\\')[0].split(','); anni = [a.strip() for a in h[1:]]
    for l in f:
        p = l.rstrip('\n').split('\t'); k = dict(zip(dims, p[0].split(','))); v = {}
        for a, x in zip(anni, p[1:]):
            m = re.match(r'\s*(-?[\d.]+)', x)
            if m: v[a] = float(m.group(1))
        yield k, v
NOMI_IT = {'ITC4C': 'Milano', 'ITI43': 'Roma', 'ITC11': 'Torino', 'ITF33': 'Napoli', 'ES300': 'Madrid', 'ES511': 'Barcellona',
           'FR101': 'Parigi', 'DE300': 'Berlino', 'DE212': 'Monaco di Baviera', 'AT130': 'Vienna', 'BE100': 'Bruxelles', 'DE600': 'Amburgo',
           'FRK26': 'Lione (Rodano)', 'FRL04': 'Marsiglia (Bocche del Rodano)', 'PT170': 'Lisbona', 'HU110': 'Budapest', 'CZ010': 'Praga',
           'ES523': 'Valencia', 'PL911': 'Varsavia', 'RO321': 'Bucarest', 'SE110': 'Stoccolma', 'ITG12': 'Palermo', 'ITF47': 'Bari',
           'ITH55': 'Bologna', 'ITC47': 'Brescia', 'ITI14': 'Firenze', 'DEA23': 'Colonia', 'FR106': 'Seine-Saint-Denis (Parigi nord)',
           'ITG17': 'Catania', 'ITF35': 'Salerno', 'FR108': "Val-d'Oise (Parigi)", 'FR105': 'Hauts-de-Seine (Parigi ovest)',
           'FR107': 'Val-de-Marne (Parigi sud)', 'ES613': 'Cordova', 'ES618': 'Siviglia', 'ES617': 'Malaga', 'ITC33': 'Genova', 'SE224': 'Skåne (Malmö)', 'FI1B1': 'Helsinki', 'DEA11': 'Düsseldorf', 'DE929': 'Hannover'}
lab = {}
for l in io.open(os.path.join(R, 'geo_labels.tsv'), encoding='utf-8'):
    p = l.rstrip('\n').split('\t')
    if len(p) >= 2: lab[p[0]] = p[1]
nome = lambda g: NOMI_IT.get(g, lab.get(g, g))
pop = {k['geo']: v for k, v in leggi('demo_r_pjanaggr3') if k.get('sex') == 'T' and k.get('age') == 'TOTAL'}
TIPI = {'ICCS0502': 'furti', 'ICCS0401': 'rapine', 'ICCS050211': 'furti di veicoli', 'ICCS05012': 'furti in casa', 'ICCS0101': 'omicidi volontari'}
dati = {}
for k, v in leggi('crim_gen_reg'):
    if k['unit'] == 'NR' and k['iccs'] in TIPI: dati.setdefault(k['iccs'], {})[k['geo']] = v
out = dict(fonte='Eurostat crim_gen_reg e demo_r_pjanaggr3, CC BY 4.0', anno=2023, tipi={}, serie={}, copertura={})
for c, nm in TIPI.items():
    for A in [str(a) for a in range(2008, 2024)]:
        cl = []
        for g, v in dati[c].items():
            if len(g) == 5 and A in v and g in pop and pop[g].get(A, 0) >= 1_000_000:
                cl.append(dict(geo=g, nome=nome(g), paese=g[:2], t=v[A] / pop[g][A] * 1e5, n=int(v[A])))
        cl.sort(key=lambda d: -d['t'])
        for i, d in enumerate(cl): d['pos'] = i + 1; d['tasso'] = round(d.pop('t'), 1)
        if A == '2023' and cl:
            vv = sorted(d['tasso'] for d in cl); out.setdefault('mediana', {})[nm] = vv[len(vv) // 2] if len(vv) % 2 else (vv[len(vv) // 2 - 1] + vv[len(vv) // 2]) / 2
        pos = next((d['pos'] for d in cl if d['geo'] == 'ITC4C'), None)
        out['copertura'].setdefault(nm, {})[A] = dict(province=len(cl), paesi=len({d['paese'] for d in cl}), pos_milano=pos,
                                                      tasso_milano=next((d['tasso'] for d in cl if d['geo'] == 'ITC4C'), None))
        if A == '2023': out['tipi'][nm] = cl
    s = {}
    for g in ('ITC4C', 'FR101', 'BE100', 'DEA23', 'DE600', 'DE300', 'ES511', 'ES300', 'ITI43', 'ITF33', 'AT130', 'ITC11'):
        v = dati[c].get(g, {})
        s[nome(g)] = {a: round(v[a] / pop[g][a] * 1e5, 1) for a in sorted(v) if g in pop and a in pop[g] and pop[g][a] > 0}
    out['serie'][nm] = s
for nm in TIPI.values():
    cl = out['tipi'][nm]; mi = next((d for d in cl if d['geo'] == 'ITC4C'), None)
    print(nm, '| 2023: province', len(cl), 'paesi', len({d['paese'] for d in cl}), '| Milano', mi and (mi['pos'], mi['tasso'], mi['n']))
    print('   prime 6:', [(d['nome'], d['tasso']) for d in cl[:6]])
    print('   Milano negli anni:', {a: (x['pos_milano'], x['province']) for a, x in out['copertura'][nm].items()})
print('furti, serie:', {k: (v.get('2008'), v.get('2019'), v.get('2023')) for k, v in out['serie']['furti'].items()})
print('mediane 2023:', out['mediana'])
print('paesi nei furti 2023:', sorted({d['paese'] for d in out['tipi']['furti']}))
# file per la pagina: per ogni reato [nome, paese, tasso] gia in ordine di classifica
CHIAVI = [('furti', 'furti'), ('rapine', 'rapine'), ('veicoli', 'furti di veicoli'), ('omicidi', 'omicidi volontari')]
pag = dict(anno=2023, reati={k: [[d['nome'], d['paese'], d['tasso']] for d in out['tipi'][n]] for k, n in CHIAVI},
           milano={k: {a: [x['pos_milano'], x['province']] for a, x in out['copertura'][n].items() if x['pos_milano']} for k, n in CHIAVI})
os.makedirs(DATA, exist_ok=True)
json.dump(pag, io.open(os.path.join(DATA, 'europa.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
righe = {}
for k, n in CHIAVI:
    for d in out['tipi'][n]:
        righe.setdefault((d['geo'], d['nome'], d['paese']), {})[k] = d['tasso']
io.open(os.path.join(DATA, 'europa_province_2023.csv'), 'w', encoding='utf-8', newline='\n').write(
    'codice_nuts3,provincia,paese,' + ','.join(k + '_ogni_100mila' for k, _ in CHIAVI) + '\n'
    + ''.join('%s,"%s",%s,%s\n' % (g, nm, p, ','.join(str(v.get(k, '')) for k, _ in CHIAVI)) for (g, nm, p), v in sorted(righe.items())))
print('->', DATA)
