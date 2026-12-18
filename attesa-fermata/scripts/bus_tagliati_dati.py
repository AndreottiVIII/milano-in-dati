# -*- coding: utf-8 -*-
"""
Capitolo «I tram e i bus tagliati» (pagina attesa-fermata): prepara il file dati del sito
docs/attesa-fermata/data/bus_2016_2026.json partendo dal lavoro in _idee/idee_2026-12-19/fiumi-bus/
(programmi b01-b06 in fiumi-bus/script/, metodo in attesa-fermata/NOTE.md).

Ingressi (gia' calcolati, fuori da docs/):
  fiumi-bus/dati/passaggi_2016.json, passaggi_2019.json, passaggi_2026.json  (b02: passaggi per fermata, corse per linea)
  fiumi-bus/dati/quartieri.csv, punti.json, riepilogo.json                    (b03, b04: quartieri, fermate entro 150 m, M4)
  fiumi-bus/dati/verifica_traspol.json                                        (b06: confronto con TRASPOL)
Forme dei quartieri: docs/attesa-fermata/data/risveglio_forme.json (gia' pubblicato), stessa proiezione di b04.
Uscita: un solo file JSON piccolo (sotto 500 KB). Ogni numero dei titoli e' ricontrollato con assert.
Rifarlo: python -I -X utf8 attesa-fermata/scripts/bus_tagliati_dati.py  (riscrive solo il file di uscita)
"""
import csv, json, math, os
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(QUI, '..', '..'))
FB = os.path.join(R, '_idee', 'idee_2026-12-19', 'fiumi-bus', 'dati')
OUT = os.path.join(R, 'docs', 'attesa-fermata', 'data', 'bus_2016_2026.json')
SUP = ('tram', 'filobus', 'bus', 'bus_sub')


def carica(n):
    return json.load(open(os.path.join(FB, n), encoding='utf-8'))


P = {a: carica('passaggi_%s.json' % a) for a in ('2016', '2019', '2026')}
rip = carica('riepilogo.json')
ver = carica('verifica_traspol.json')
punti = carica('punti.json')
Q = list(csv.DictReader(open(os.path.join(FB, 'quartieri.csv'), encoding='utf-8')))

# --- proiezione delle forme (identica a b04 e a risveglio_forme.py)
g = json.load(open(os.path.join(R, 'docs', 'caldo', 'data', 'nil.geojson'), encoding='utf-8'))
pts = [p for f in g['features'] for poly in (f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiPolygon' else [f['geometry']['coordinates']]) for r in poly for p in r]
lo0, lo1 = min(p[0] for p in pts), max(p[0] for p in pts)
la0, la1 = min(p[1] for p in pts), max(p[1] for p in pts)
kx = math.cos(math.radians((la0 + la1) / 2)); sc = 400.0 / ((lo1 - lo0) * kx)
def xy(lon, lat): return [round((lon - lo0) * kx * sc, 1), round((la1 - lat) * sc, 1)]

# --- passaggi di superficie dentro Milano, 2016-2019-2026 (stesso confine NIL di b03)
nil = json.load(open(os.path.join(R, 'docs', 'quartiere', 'data', 'nil.geojson'), encoding='utf-8'))
poly = [(f['properties']['i'], shape(f['geometry'])) for f in nil['features']]
albero = STRtree([x[1] for x in poly])
def quale(lon, lat):
    pt = Point(lon, lat)
    for k in albero.query(pt):
        if poly[k][1].contains(pt): return poly[k][0]
tot = {}
for a, F in P.items():   # come b03: somma per quartiere arrotondata, poi totale
    perq = {}
    for s in F['fermate']:
        i = quale(s['lon'], s['lat'])
        if i is not None: perq[i] = perq.get(i, 0) + sum(s['p'].get(m, 0) for m in SUP)
    tot[a] = sum(round(v) for v in perq.values())
assert tot['2016'] == rip['passaggi_superficie_milano']['2016'] == 487705
assert tot['2026'] == rip['passaggi_superficie_milano']['2026'] == 409597
print('passaggi di superficie a Milano', tot)

# --- corse 6-21 per tipo di mezzo (martedi-giovedi), dai file b02
corse = {a: {m: round(v) for m, v in F['corse_6_21'].items()} for a, F in P.items()}
assert corse['2016']['bus'] == 10288 and corse['2026']['bus'] == 8399 and corse['2019']['bus'] == 10252
assert corse['2016']['tram'] == 4381 and corse['2026']['tram'] == 3523

# --- quartieri
q = [{'i': int(r['id']), 'n': r['quartiere'], 'a': int(r['sup_2016']), 'b': int(r['sup_2026']), 'fa': int(r['fermate_sup_2016']), 'fb': int(r['fermate_sup_2026'])} for r in Q]
assert len(q) == 88 and sum(1 for x in q if x['b'] < x['a']) == 71
assert sum(x['a'] for x in q) == 487705 and sum(x['b'] for x in q) == 409597

# --- fermate (area di 150 m attorno a ogni fermata di superficie del 2016)
p = [xy(s['lon'], s['lat']) + [round(s['p16']), round(s['p26']), s['nome'], int(s['nil']), ' '.join(sorted(set(s['linee16']), key=lambda x: (len(x), x)))] for s in punti]
assert len(p) == 3108
vuote = {x[4] for x in p if x[3] == 0}
assert sum(1 for x in p if x[3] == 0) == 42 and len(vuote) == 29

# --- linee con lo stesso numero nei due anni, e linee che ci sono solo in uno
a16, a26 = P['2016']['corse_linea'], P['2026']['corse_linea']
a19 = P['2019']['corse_linea']
# [linea, mezzo, corse 2016, corse 2026, corse 2019 (null se nel 2019 la linea non c'era con lo stesso numero e mezzo)]
L = [[k.split('|')[0], k.split('|')[1], round(a16[k]), round(a26[k]), round(a19[k]) if k in a19 else None] for k in a16 if k in a26 and not k.endswith('|metro')]
L50 = [x for x in L if x[0] == '50'][0]; assert (L50[2], L50[3]) == (351, 149)
def solo(x, y):   # linee (numero|mezzo) di un anno che non ci sono nell'altro, metro esclusa
    return sorted([k for k in x if k not in y and not k.endswith('|metro')], key=lambda k: (k.split('|')[1], len(k.split('|')[0]), k))
solo16, solo26 = solo(a16, a26), solo(a26, a16)
assert {k.split('|')[0] for k in solo16} == set(rip['linee_solo_2016']) and {k.split('|')[0] for k in solo26} == set(rip['linee_solo_2026'])

# --- stazioni M4
p26 = P['2026']
m4 = [xy(s['lon'], s['lat']) for s in p26['fermate'] if '4|metro' in s['linee']]
assert len(m4) == 21 and rip['m4']['oltre_800m_M4'][2] == -13.1

# --- confronto con TRASPOL (Politecnico), per i limiti dei dati
v16 = ver['feed']['2016 (v109, dal 14/11)']
trasp = {'tabella1_2016': ver['traspol']['tabella1_2016'], 'tabella1_2024': ver['traspol']['tabella1_2024'],
         'noi_2016_lun_ven_6_21': v16['lun_ven_6-21'], 'noi_2016_bus_giorno_intero': v16['lun_ven_giorno']['bus']}
assert trasp['noi_2016_bus_giorno_intero'] == 12176 and trasp['tabella1_2016']['bus'] == 16778

dati = {
    'nota': 'Orari programmati AMAT/ATM (GTFS). 2016: versione 109 dal 14/11/2016; 2019: versione 206 dal 18/11/2019 (archivio pubblico TransitFeeds/OpenMobilityData); '
            '2026: versione 425 dal 26/10/2026, Comune di Milano ds929, CC BY 4.0. Giorno feriale medio = martedi-giovedi. Programma: attesa-fermata/scripts/bus_tagliati_dati.py',
    'giorni': {a: F['giorni'] for a, F in P.items()},
    'tot': tot, 'corse': corse, 'm4': rip['m4'], 'm4xy': m4,
    'q': q, 'p': p, 'L': L, 'solo16': solo16, 'solo26': solo26, 'traspol': trasp,
}
s = json.dumps(dati, ensure_ascii=False, separators=(',', ':'))
open(OUT, 'w', encoding='utf-8', newline='\n').write(s)
kb = os.path.getsize(OUT) / 1024
assert kb < 500, kb
print('scritto', OUT, round(kb), 'KB')
