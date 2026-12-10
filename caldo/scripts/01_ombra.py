"""Ombra sui marciapiedi di Milano per quartiere (NIL) e per CAP, dal file di Zenodo (CC BY 4.0) delle mappe dell'ombra sui percorsi pedonali
(Gu, Beuster, Liu, Van Leeuwen, Venverloo, Duarte, Nature Communications 2026): una quota di ombra (0-1) per sezione di censimento 2021, con i residenti della sezione.
Ogni sezione ha un punto (il punto interno del suo poligono più grande) assegnato al quartiere (confini semplificati del Comune, docs/caldo/data/nil.geojson)
e alla zona CAP (zone ricostruite della pagina Redditi); la media è pesata sui residenti. Redditi per CAP: MEF, come nella pagina Redditi (anno d'imposta 2024).
Scrive file NUOVI in docs/caldo/data/: ombra_quartieri.json, ombra_quartieri.csv, ombra_cap_redditi.csv.
Uso: python -I -X utf8 01_ombra.py"""
import os, json, csv
import numpy as np, pandas as pd, shapefile
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
SHP = os.path.join(R, 'caldo', 'raw', 'Milan', 'Milan_overlap.shp')
D = os.path.join(R, 'docs')
OUT = os.path.join(D, 'caldo', 'data')
rd = shapefile.Reader(SHP)
cols = [f[0] for f in rd.fields[1:]]
sez = {}
for sr in rd.shapeRecords():
    rec = dict(zip(cols, sr.record))
    g = shape(sr.shape.__geo_interface__)
    k = rec['SEZ21_ID']
    s = sez.setdefault(k, {'sh': rec['Average sh'], 'pop': rec['Total Popu'], 'g': []})
    s['g'].append(g)
print('sezioni', len(sez))
def punto(gs):
    g = max(gs, key=lambda x: x.area)
    return g.representative_point()
for k, s in sez.items(): s['p'] = punto(s['g'])
def assegna(file, chiave):
    gj = json.load(open(file, encoding='utf-8'))
    feats = gj['features']; polys = [shape(f['geometry']) for f in feats]
    tree = STRtree(polys)
    ass = {}; fuori = 0
    for k, s in sez.items():
        idx = [i for i in tree.query(s['p']) if polys[i].contains(s['p'])]
        if idx: ass[k] = feats[idx[0]]['properties']
        else:
            i = int(tree.nearest(s['p'])); d = polys[i].distance(s['p']) * 111000
            if d < 300: ass[k] = feats[i]['properties']
            else: fuori += 1
    print(file.split(os.sep)[-1], 'sezioni assegnate', len(ass), 'fuori', fuori)
    return ass
nil = assegna(os.path.join(OUT, 'nil.geojson'), 'i')
cap = assegna(os.path.join(D, 'redditi', 'data', 'cap_zone_ricostruite.geojson'), 'cap')
def agg(ass, key):
    d = {}
    for k, p in ass.items():
        s = sez[k]; a = d.setdefault(p[key], {'w': 0.0, 'sw': 0.0, 'n': 0, 'pop': 0, 'sotto50': 0})
        a['w'] += s['pop'] * s['sh']; a['pop'] += s['pop']; a['n'] += 1
        if s['sh'] < 0.5: a['sotto50'] += s['pop']
    return d
A_nil = agg(nil, 'i'); A_cap = agg(cap, 'cap')
# città intera
P = sum(s['pop'] for s in sez.values()); W = sum(s['pop'] * s['sh'] for s in sez.values())
cl = [0.0] * 5; EDG = [0.5, 0.6, 0.7, 0.8]
sezs = sorted(sez.values(), key=lambda s: s['sh'])
for s in sez.values():
    c = sum(1 for e in EDG if s['sh'] >= e); cl[c] += s['pop']
sez_cl = [0] * 5
for s in sez.values(): sez_cl[sum(1 for e in EDG if s['sh'] >= e)] += 1
citta = {'sezioni': len(sez), 'residenti': int(P), 'ombra_media_pesata': round(W / P * 100, 1), 'ombra_media_semplice': round(float(np.mean([s['sh'] for s in sez.values()])) * 100, 1),
         'sezioni_sotto_30': int(sum(1 for s in sez.values() if s['sh'] < 0.3)), 'residenti_sotto_50': int(sum(s['pop'] for s in sez.values() if s['sh'] < 0.5)),
         'classi_bordi': [50, 60, 70, 80], 'residenti_per_classe': [int(x) for x in cl], 'sezioni_per_classe': sez_cl}
print(citta)
nomi_nil = {f['properties']['i']: f['properties']['n'] for f in json.load(open(os.path.join(OUT, 'nil.geojson'), encoding='utf-8'))['features']}
NIL = [{'i': i, 'n': nomi_nil[i], 'o': round(a['w'] / a['pop'] * 100, 1), 'pop': int(a['pop']), 'sez': a['n'], 'sotto50': round(a['sotto50'] / a['pop'] * 100, 1)} for i, a in sorted(A_nil.items()) if a['pop'] > 0]
print('NIL con dato', len(NIL), 'su', len(nomi_nil)); print('senza dato', [nomi_nil[i] for i in nomi_nil if i not in A_nil])
# redditi per CAP (MEF, pagina Redditi), anno d'imposta 2024
rc = pd.read_csv(os.path.join(D, 'redditi', 'data', 'cap_milano.csv'), dtype={'cap': str}); rc = rc[rc.anno_imposta == 2024].set_index('cap')
zn = pd.read_csv(os.path.join(D, 'redditi', 'data', 'cap_nomi_zone.csv'), dtype=str).set_index('cap').zona.to_dict()
CAP = [{'cap': c, 'zona': zn.get(c, ''), 'o': round(a['w'] / a['pop'] * 100, 1), 'pop': int(a['pop']), 'sez': a['n'], 'red': round(float(rc.loc[c, 'media_nominale'])), 'contr': int(rc.loc[c, 'contribuenti'])} for c, a in sorted(A_cap.items()) if a['pop'] > 0 and c in rc.index]
x = np.array([c['o'] for c in CAP]); y = np.array([c['red'] for c in CAP])
r = float(np.corrcoef(x, y)[0, 1]); rs = float(pd.Series(x).corr(pd.Series(y), method='spearman'))
print('CAP', len(CAP), 'correlazione (Pearson)', round(r, 2), 'Spearman', round(rs, 2))
print('CAP ombra min/max', min(CAP, key=lambda c: c['o']), max(CAP, key=lambda c: c['o']))
J = {'citta': citta, 'nil': NIL, 'cap': CAP, 'corr_cap': {'pearson': round(r, 2), 'spearman': round(rs, 2)}, 'anno_reddito': 2024,
     'fonte': 'Mappe dell\'ombra sui percorsi pedonali: Gu et al., Zenodo 10.5281/zenodo.17972371 (CC BY 4.0). Redditi per CAP: MEF, anno d\'imposta 2024.'}
json.dump(J, open(os.path.join(OUT, 'ombra_quartieri.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'ombra_quartieri.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['quartiere_NIL', 'ombra_media_marciapiedi_per_cento', 'residenti_nelle_sezioni', 'sezioni_di_censimento', 'residenti_in_sezioni_con_meno_del_50_per_cento_di_ombra_per_cento'])
    for n in NIL: w.writerow([n['n'], n['o'], n['pop'], n['sez'], n['sotto50']])
with open(os.path.join(OUT, 'ombra_cap_redditi.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['CAP', 'zona', 'ombra_media_marciapiedi_per_cento', 'residenti_nelle_sezioni', 'reddito_medio_per_contribuente_2024_euro', 'contribuenti_2024'])
    for c in CAP: w.writerow([c['cap'], c['zona'], c['o'], c['pop'], c['red'], c['contr']])
print(os.path.getsize(os.path.join(OUT, 'ombra_quartieri.json')))
