"""Residenti del censimento 2021 (ISTAT, 7.095 sezioni) portati sulle celle di 250 m.
Metodo: i residenti di ogni sezione si dividono in parti uguali tra i civici residenziali che cadono nella sezione; se non ce ne sono, su un punto interno alla sezione.
Ogni punto prende la cella piu' vicina, il quartiere (NIL) in cui cade e il CAP (del civico, o del civico piu' vicino).
-> m4/out/residenti.csv (cella, nil, cap, residenti)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import *
import pandas as pd
from shapely.geometry import shape, Point
from shapely import STRtree, points
from scipy.spatial import cKDTree
from pyproj import Transformer
g = json.load(open(ROOT + '/censimenti/pulito/geometrie/sezioni_2021_Milano.geojson', encoding='utf-8'))['features']
pop = np.array([float(f['properties']['POP21']) for f in g]); pol = [shape(f['geometry']).buffer(0) for f in g]
c = pd.read_csv(ROOT + '/citta-15-minuti/out/civici_tempi.csv', usecols=['RESIDENZIALE', 'x', 'y', 'CAP'], dtype={'CAP': str})
r = c[c.RESIDENZIALE == 1].reset_index(drop=True)
i, s = STRtree(pol).query(points(r.x, r.y), predicate='intersects')
a = pd.DataFrame({'x': r.x[i].values, 'y': r.y[i].values, 's': s}).drop_duplicates(['x', 'y', 's']).drop_duplicates(['x', 'y'])
n = a.groupby('s').size(); a['p'] = pop[a.s] / a.s.map(n).values
senza = [k for k in range(len(g)) if pop[k] > 0 and k not in n.index]
rp = [pol[k].representative_point() for k in senza]
b = pd.DataFrame({'x': [q.x for q in rp], 'y': [q.y for q in rp], 's': senza, 'p': pop[senza]})
print('residenti', pop.sum(), 'su civici', a.p.sum(), 'su punto interno', b.p.sum(), 'sezioni', len(b))
t = pd.concat([a, b]); t = t[t.p > 0]
z = np.load(S + '/out/celle.npz'); d, t['cella'] = cKDTree(np.c_[z['x'], z['y']]).query(np.c_[t.x, t.y]); print('distanza max dalla cella', d.max())
d, k = cKDTree(np.c_[c.x, c.y]).query(np.c_[t.x, t.y]); t['cap'] = c.CAP.values[k]
F = json.load(open(ROOT + '/docs/quartiere/data/nil.geojson', encoding='utf-8'))['features']
tr = Transformer.from_crs(32632, 4326, always_xy=True); lo, la = tr.transform(t.x.values, t.y.values)
N = [shape(f['geometry']).buffer(0) for f in F]; T = STRtree(N)
pt = points(lo, la); q = T.query(pt, predicate='intersects'); nil = np.full(len(t), -1); nil[q[0]] = q[1]
m = nil < 0; nil[m] = T.nearest(pt[m]); t['nil'] = nil; print('punti fuori dai quartieri', m.sum())
o = t.groupby(['cella', 'nil', 'cap'], as_index=False).p.sum().rename(columns={'p': 'residenti'}); o.to_csv(OUT + '/residenti.csv', index=False)
print(len(o), o.residenti.sum(), 'celle abitate', o.cella.nunique())
