"""Dai tempi ai dati della pagina -> bozze-grafici/m4-v2/data/m4.json, m4_mappa.json, quartieri.csv, fermate.csv, cap.csv
(e in docs/m4/data/ se la pagina e' pubblicata). Porta a porta = il piu' veloce tra mezzi e piedi. Medie pesate sui residenti (ISTAT 2021)."""
import csv, os, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import *
import pandas as pd
from pyproj import Transformer
from scipy.ndimage import gaussian_filter, zoom
from scipy.spatial import cKDTree
from scipy.stats import rankdata, spearmanr
from shapely.geometry import Polygon, shape
from shapely.ops import transform as stx, unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
warnings.filterwarnings('ignore')
m = motore('con'); lon, lat, nomi = punti(m); wk = leggi('con', 'wk'); T = {s: np.minimum(leggi(s), wk) for s in SCEN}
r = pd.read_csv(OUT + '/residenti.csv', dtype={'cap': str}); pc = r.groupby('cella').residenti.sum().reindex(range(NC), fill_value=0).values; TOT = pc.sum()
NF = json.load(open(ROOT + '/docs/quartiere/data/nil.geojson', encoding='utf-8'))['features']; NIL = [f['properties']['n'] for f in NF]
METE = [('Duomo', 'Duomo'), ('San Babila', 'San Babila'), ('Stazione Centrale', 'Stazione Centrale'), ('Policlinico', 'Policlinico'), ('Università Statale', 'Università Statale'), ('Politecnico (Leonardo)', 'Politecnico'), ('Navigli (Darsena)', 'Darsena'), ('Linate', 'Linate')]
col = [NC + 34 + 20 if a == 'Linate' else NC + nomi.index(a) for a, _ in METE]
RE = {s: (T[s][:, :NC] <= 45) @ pc for s in SCEN}                     # residenti raggiungibili in 45 minuti da ogni punto
def media(v, w): k = np.isfinite(v); return float((v[k] * w[k]).sum() / w[k].sum()) if w[k].sum() > 0 else None
def zona(w):
    a, p = w.cella.values, w.residenti.values; d = {'residenti': int(round(p.sum())), 'min': {}}
    for s in SCEN: d['r45_' + s] = int(round(media(RE[s][a], p)))
    for (_, n), c in zip(METE, col):
        k = np.isfinite(T['con'][a, c]) & np.isfinite(T['senza'][a, c]); d['min'][n] = [None if (v := media(np.where(k, T[s][a, c], np.inf), p)) is None else round(v, 1) for s in SCEN]
    return d
D = {'citta': {'residenti': int(TOT), 'r45': {s: int(round(media(RE[s][:NC], pc))) for s in SCEN}}}
for n in ('Duomo', 'San Babila'):
    c = col[[b for _, b in METE].index(n)]; g = np.where(np.isfinite(T['con'][:NC, c]), T['senza'][:NC, c] - np.where(np.isfinite(T['con'][:NC, c]), T['con'][:NC, c], 0), 0)
    D['citta'][n] = {str(q): int(pc[g >= q].sum()) for q in (5, 10)}
D['mete'] = [n for _, n in METE]
per = {i: zona(w) for i, w in r.groupby('nil')}; D['quartieri'] = [{'n': n, **(per.get(i) or {'residenti': 0})} for i, n in enumerate(NIL)]
FE = {s: np.load(OUT + '/fermate.npz')[s] / 60 for s in SCEN}; D['fermate'] = [{'n': n, 'r45': [int(round(pc[FE[s][i, :NC] <= 45].sum())) for s in SCEN], 'duomo': [round(float(FE[s][i, NC]), 1) for s in SCEN]} for i, (_, n) in enumerate(FERMATE)]
# --- redditi: 38 CAP, imponibile medio per contribuente 2024
red = pd.read_csv(ROOT + '/docs/citta-15-minuti/data/cap_redditi_servizi.csv', dtype={'CAP': str}).set_index('CAP'); cv = pd.read_csv(ROOT + '/citta-15-minuti/out/civici_tempi.csv', usecols=['x', 'y', 'CAP'], dtype={'CAP': str})
TR = Transformer.from_crs(4326, 32632, always_xy=True); fx, fy = TR.transform(lon[NC + 34:], lat[NC + 34:]); con = set(cv.CAP.values[cKDTree(cv[['x', 'y']]).query(np.c_[fx, fy][:20])[1]])   # Linate e' fuori dal Comune
C = []
for cap, w in r.groupby('cap'):
    z = zona(w); q = w.groupby('nil').residenti.sum().sort_values(ascending=False); C.append({'cap': cap, 'zone': [NIL[i] for i in q.index[:2]], 'residenti': z['residenti'], 'reddito': int(round(red.imponibile_medio_2024[cap])), 'contribuenti': int(red.contribuenti_2024[cap]), 'r45': [z['r45_con'], z['r45_senza']], 'm4': cap in con})
C.sort(key=lambda c: c['reddito']); cum = 0; tot = sum(c['residenti'] for c in C)
for c in C: c['g'] = min(int((cum + c['residenti'] / 2) / tot * 5), 4); cum += c['residenti']
D['cap'] = C; D['gruppi'] = []
for g in range(5):
    k = [c for c in C if c['g'] == g]; p = sum(c['residenti'] for c in k); D['gruppi'].append({'residenti': p, 'in_piu': int(round(sum((c['r45'][0] - c['r45'][1]) * c['residenti'] for c in k) / p)), 'reddito': int(round(sum(c['reddito'] * c['contribuenti'] for c in k) / sum(c['contribuenti'] for c in k)))})
z = np.load(S + '/out/celle.npz'); ux, uy = TR.transform(9.19191, 45.46419); km = r.assign(d=np.hypot(z['x'] - ux, z['y'] - uy)[r.cella]).groupby('cap').apply(lambda w: np.average(w.d, weights=w.residenti), include_groups=False)
a, b, d = [rankdata(v) for v in ([c['r45'][0] - c['r45'][1] for c in C], [c['reddito'] for c in C], [km[c['cap']] for c in C])]; res = lambda v: v - np.polyval(np.polyfit(d, v, 1), d)
D['legame'] = {'reddito': round(float(np.corrcoef(a, b)[0, 1]), 2), 'a_pari_distanza_dal_duomo': round(float(np.corrcoef(res(a), res(b))[0, 1]), 2)}
# --- mappa: zone di uguale guadagno, media locale su circa 200 m. Coordinate in decametri da un angolo, y verso il basso
X, Y = z['x'], z['y']; gua = RE['con'][:NC] - RE['senza'][:NC]; LV = [25e3, 50e3, 100e3, 200e3, 300e3, 1e7]; x0, y0 = X.min() - 1000, Y.min() - 1000; ix, iy = ((X - x0) / 250).round().astype(int), ((Y - y0) / 250).round().astype(int)
H = np.zeros((iy.max() + 6, ix.max() + 6)); M = H.copy(); H[iy, ix] = gua; M[iy, ix] = 1; W = gaussian_filter(M, .8); F = np.where(W < .02, 0, gaussian_filter(H, .8) / np.maximum(W, 1e-3)); Z = np.clip(zoom(F, 6, order=3), 0, None)
cs = plt.contourf(np.linspace(x0, x0 + 250 * (H.shape[1] - 1), Z.shape[1]), np.linspace(y0, y0 + 250 * (H.shape[0] - 1), Z.shape[0]), Z, levels=LV)
G = [stx(lambda u, v, w=None: TR.transform(u, v), shape(f['geometry'])).buffer(0) for f in NF]; citta = unary_union([p.buffer(4) for p in G]); ax, ay, bx, by = citta.bounds; bx = max(bx, fx.max())
P = lambda u, v: (round((u - ax) / 10, 1), round((by - v) / 10, 1))
def path(geo): return ''.join('M' + 'L'.join('%g,%g' % P(u, v) for u, v in c.coords) + 'Z' for p in (geo.geoms if hasattr(geo, 'geoms') else [geo]) if p.geom_type == 'Polygon' for c in [p.exterior, *p.interiors])
bande = []
for seg, kin in zip(cs.allsegs, cs.allkinds):
    pol = None
    for s_, kd in zip(seg, kin):
        st = ([int(i) for i in np.where(kd == 1)[0]] if kd is not None else [0]) + [len(s_)]
        for u, v in zip(st[:-1], st[1:]):
            if v - u > 3: q = Polygon(s_[u:v]).buffer(0); pol = q if pol is None else pol.symmetric_difference(q)
    bande.append(path(pol.intersection(citta).simplify(12)))
sh = pd.read_csv(S + '/raw/gtfs/ext_comune_new/shapes.txt', dtype=str); sh = sh[sh.shape_id == 'LINATE AEROPORTO___SAN CRISTOFORO'].copy(); sh['q'] = sh.shape_pt_sequence.astype(int); sh = sh.sort_values('q'); lx, ly = TR.transform(sh.shape_pt_lon.astype(float).values, sh.shape_pt_lat.astype(float).values)
cl = np.digitize(gua, LV[:-1]); mp = {'w': round((bx - ax) / 10), 'h': round((by - ay) / 10), 'citta': path(citta.simplify(15)), 'bande': bande, 'soglie': [int(v / 1000) for v in LV[:-1]], 'abitanti': [int(pc[cl == i].sum()) for i in range(6)],
      'nil': [path(p.simplify(12)) for p in G], 'centri': [P(p.representative_point().x, p.representative_point().y) for p in G], 'linea': 'M' + 'L'.join('%g,%g' % P(u, v) for u, v in zip(lx, ly)), 'fermate': [P(u, v) for u, v in zip(fx, fy)], 'duomo': P(ux, uy)}
dest = [ROOT + '/bozze-grafici/m4-v2/data'] + ([ROOT + '/docs/m4/data'] if os.path.isdir(ROOT + '/docs/m4') else [])
def tab(fn, testa, righe):
    with open(fn, 'w', encoding='utf-8-sig', newline='') as f: w = csv.writer(f, delimiter=';'); w.writerow(testa); w.writerows([['' if v is None else str(v).replace('.', ',') if isinstance(v, float) else v for v in q] for q in righe])
for d_ in dest:
    os.makedirs(d_, exist_ok=True)
    for n, o in (('m4.json', D), ('m4_mappa.json', mp)): open(f'{d_}/{n}', 'w', encoding='utf-8').write(json.dumps(o, ensure_ascii=False, separators=(',', ':')))
    tab(d_ + '/quartieri.csv', ['quartiere', 'residenti_2021', 'residenti_in_45_min_con_M4', 'residenti_in_45_min_senza_M4'] + [f'minuti_{n}_{s}_M4' for n in D['mete'] for s in SCEN], [[q['n'], q['residenti']] + ([q['r45_con'], q['r45_senza']] + [v for n in D['mete'] for v in q['min'][n]] if q['residenti'] else [''] * (2 + 2 * len(D['mete']))) for q in D['quartieri']])
    tab(d_ + '/fermate.csv', ['fermata', 'residenti_in_45_min_con_M4', 'residenti_in_45_min_senza_M4', 'minuti_Duomo_con_M4', 'minuti_Duomo_senza_M4'], [[f['n'], *f['r45'], *f['duomo']] for f in D['fermate']])
    tab(d_ + '/cap.csv', ['CAP', 'quartieri_principali', 'residenti_2021', 'imponibile_medio_2024_euro', 'residenti_in_45_min_con_M4', 'residenti_in_45_min_senza_M4', 'ha_una_fermata_M4'], [[c['cap'], ', '.join(c['zone']), c['residenti'], c['reddito'], *c['r45'], 'si' if c['m4'] else 'no'] for c in C])
print({f: os.path.getsize(dest[0] + '/' + f) for f in os.listdir(dest[0])}); print(D['citta'], D['gruppi'], D['legame'], mp['abitanti'], mp['w'], mp['h'])
