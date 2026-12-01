"""Il terreno si muove? Movimento verticale del suolo di Milano dal servizio europeo EGMS (satelliti radar Sentinel-1).

Uso:  python -I -X utf8 06_egms_suolo.py <zip EGMS L3 ortho verticale> <nil.geojson> <docs/fogne/data>
Esempio (dalla cartella del filone):
  python -I -X utf8 scripts/06_egms_suolo.py ../_esplorazione/dati_nuovi/egms_ortho_vertical/EGMS_L3_E42N24_100km_U_2020_2025_1.zip ../docs/alberi/data/nil.geojson ../docs/fogne/data

Cosa fa
1. Legge a pezzi il CSV dentro lo zip (371 MB): tiene solo i punti dentro il rettangolo di Milano.
2. Porta i punti da ETRS89-LAEA (EPSG:3035) a latitudine e longitudine (pyproj).
3. Tiene i punti dentro il Comune (88 quartieri, confini nil.geojson) e li assegna al quartiere.
4. Per quartiere: punti, copertura, velocita' media e mediana (mm/anno), quota che sale / scende oltre 1 mm/anno.
5. Serie media della citta' nel tempo (spostamento in mm, riportato a zero alla prima data).
6. Accostamento quartiere per quartiere con la falda (Spearman) se ci sono i file falda_* nella stessa cartella.
7. Scrive file leggeri (tutti sotto 2 MB): suolo_quartieri.csv, suolo_serie.csv, suolo.json (la mappa e' per quartiere:
   non serve una griglia di punti).

Riprende da dove si era fermato: la parte lenta (lettura dello zip) e' salvata in una cache accanto allo zip
(egms_milano_cache.npz); se c'e' gia' viene riusata.
"""
import sys, os, json, zipfile, csv, math
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import shape
from pyproj import Transformer
from scipy import stats

ZIP, NIL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
CACHE = os.path.join(os.path.dirname(os.path.abspath(ZIP)), 'egms_milano_cache.npz')

# ---------- confini dei quartieri ----------
gj = json.load(open(NIL, encoding='utf-8'))
NIL_ID, NIL_NAME, NIL_GEOM, NIL_KM2, NIL_AB = [], [], [], [], []
for f in gj['features']:
    NIL_ID.append(f['properties']['i']); NIL_NAME.append(f['properties']['n'])
    NIL_KM2.append(f['properties'].get('km2')); NIL_AB.append(f['properties'].get('ab'))
    NIL_GEOM.append(shape(f['geometry']))
lon0, lat0, lon1, lat1 = shapely.union_all(NIL_GEOM).bounds
T_FWD = Transformer.from_crs(4326, 3035, always_xy=True)
T_INV = Transformer.from_crs(3035, 4326, always_xy=True)
# rettangolo di Milano in EPSG:3035 (con un po' di margine), per scartare in fretta il resto della tessera da 100 km
xs, ys = T_FWD.transform([lon0, lon1, lon0, lon1], [lat0, lat0, lat1, lat1])
BX0, BX1, BY0, BY1 = min(xs) - 500, max(xs) + 500, min(ys) - 500, max(ys) + 500
print('rettangolo EPSG:3035', BX0, BX1, BY0, BY1)

# ---------- lettura a pezzi ----------
if os.path.exists(CACHE):
    z = np.load(CACHE, allow_pickle=True)
    meta, ser, dates = z['meta'], z['ser'], list(z['dates'])
    print('cache letta:', meta.shape, ser.shape)
else:
    zf = zipfile.ZipFile(ZIP)
    nome = [n for n in zf.namelist() if n.endswith('.csv')][0]
    metas, sers, dates, tot = [], [], None, 0
    with zf.open(nome) as fh:
        for ch in pd.read_csv(fh, chunksize=100000):
            tot += len(ch)
            if dates is None:
                dates = [c for c in ch.columns if c.isdigit()]
            m = (ch.easting >= BX0) & (ch.easting <= BX1) & (ch.northing >= BY0) & (ch.northing <= BY1)
            ch = ch[m]
            if len(ch):
                metas.append(ch[['easting', 'northing', 'height_ortho', 'rmse_ts', 'mean_velocity', 'mean_velocity_std']].to_numpy(float))
                sers.append(ch[dates].to_numpy(np.float32))
            print('righe lette', tot, 'tenute', sum(len(a) for a in metas), flush=True)
    meta, ser = np.vstack(metas), np.vstack(sers)
    np.savez_compressed(CACHE, meta=meta, ser=ser, dates=np.array(dates))
print('righe totali nel rettangolo:', len(meta), ' date:', len(dates), dates[0], dates[-1])

# ---------- coordinate geografiche e quartiere ----------
lon, lat = T_INV.transform(meta[:, 0], meta[:, 1])
lon, lat = np.asarray(lon), np.asarray(lat)
quart = np.full(len(meta), -1)
for k, g in enumerate(NIL_GEOM):
    a, b, c, d = g.bounds
    cand = np.where((lon >= a) & (lon <= c) & (lat >= b) & (lat <= d) & (quart < 0))[0]
    if len(cand):
        ins = shapely.contains_xy(g, lon[cand], lat[cand])
        quart[cand[ins]] = k
dentro = quart >= 0
print('punti nel rettangolo', len(meta), ' dentro il Comune', int(dentro.sum()))
meta, ser, lon, lat, quart = meta[dentro], ser[dentro], lon[dentro], lat[dentro], quart[dentro]
v = meta[:, 4]; vstd = meta[:, 5]; rmse = meta[:, 3]

def quota(x, soglia=1.0):
    return float(np.mean(x > soglia)), float(np.mean(x < -soglia))

# ---------- citta' ----------
up, down = quota(v)
citta = {
    'punti': int(len(v)), 'vel_media': float(v.mean()), 'vel_mediana': float(np.median(v)),
    'p10': float(np.percentile(v, 10)), 'p90': float(np.percentile(v, 90)),
    'quota_sopra_1': up, 'quota_sotto_1': down, 'quota_ferma': 1 - up - down,
    'errore_mediano_punto': float(np.median(vstd)), 'errore_p90_punto': float(np.percentile(vstd, 90)),
    'rmse_mediano': float(np.median(rmse)),
}
# media dei quartieri contro media dei punti: stesso risultato? (i quartieri non hanno lo stesso numero di punti)
print('citta', json.dumps(citta, indent=1))

# ---------- quartieri ----------
rows = []
for k in range(len(NIL_GEOM)):
    s = v[quart == k]
    n = len(s)
    r = {'i': NIL_ID[k], 'quartiere': NIL_NAME[k], 'abitanti': NIL_AB[k], 'km2': NIL_KM2[k], 'punti': n}
    r['copertura'] = round(min(1.0, n * 0.01 / NIL_KM2[k]), 3) if NIL_KM2[k] else None  # ogni punto = 100 m x 100 m = 0,01 km2
    if n:
        u, d = quota(s)
        r.update(vel_media=round(float(s.mean()), 3), vel_mediana=round(float(np.median(s)), 3),
                 quota_sopra_1=round(u, 3), quota_sotto_1=round(d, 3), quota_ferma=round(1 - u - d, 3))
    else:
        r.update(vel_media=None, vel_mediana=None, quota_sopra_1=None, quota_sotto_1=None, quota_ferma=None)
    rows.append(r)
Q = pd.DataFrame(rows)
print(Q.sort_values('vel_mediana').to_string())

# ---------- serie della citta' nel tempo ----------
S = ser.astype(np.float64)
mean_t = S.mean(0); med_t = np.median(S, 0)
mean_t0 = mean_t - mean_t[0]; med_t0 = med_t - med_t[0]
tt = np.array([(pd.Timestamp(d) - pd.Timestamp(dates[0])).days / 365.25 for d in dates])
fit = stats.linregress(tt, mean_t0)
print('serie: pendenza %.3f mm/anno, r2 %.3f, primo %.2f ultimo %.2f' % (fit.slope, fit.rvalue ** 2, mean_t0[0], mean_t0[-1]))
# media dei singoli punti contro pendenza della media: devono essere simili
print('media delle velocita dei punti %.3f' % v.mean())
# stagionalita': differenza tra l'estate e l'inverno (grezza)
mesi = np.array([int(d[4:6]) for d in dates])
print('media per mese (mm, rispetto alla media della serie):', {m: round(float(mean_t0[mesi == m].mean() - mean_t0.mean()), 2) for m in range(1, 13)})
# per anno civile: spostamento da dic 2020 a dic 2021 ecc. (media di 3 date vicine)
# oscillazione stagionale: scarto dalla retta, media dei mesi di inverno (dic-feb) e di estate (giu-ago)
resid = mean_t0 - (fit.intercept + fit.slope * tt)
inverno = float(resid[np.isin(mesi, [12, 1, 2])].mean()); estate = float(resid[np.isin(mesi, [6, 7, 8])].mean())
print('scarto dalla retta: inverno %.3f estate %.3f' % (inverno, estate))
serie_csv = pd.DataFrame({'data': ['%s-%s-%s' % (d[:4], d[4:6], d[6:]) for d in dates],
                          'spostamento_medio_mm': np.round(mean_t0, 3), 'spostamento_mediano_mm': np.round(med_t0, 3),
                          'tendenza_mm': np.round(fit.intercept + fit.slope * tt, 3)})
serie_csv.to_csv(os.path.join(OUT, 'suolo_serie.csv'), index=False, sep=';')

# gruppi estremi per la serie: i punti che scendono di piu' e quelli che salgono di piu' (10%)
lo, hi = np.percentile(v, 10), np.percentile(v, 90)
g_down = S[v <= lo].mean(0); g_up = S[v >= hi].mean(0)
g_down -= g_down[0]; g_up -= g_up[0]

# ---------- accostamento con la falda ----------
acc = {}
fq = os.path.join(OUT, 'falda_quartieri.json')
if os.path.exists(fq):
    F = pd.DataFrame(json.load(open(fq, encoding='utf-8')))
    NS = json.load(open(os.path.join(OUT, 'falda_serie_quartieri.json'), encoding='utf-8'))
    carte = NS['carte']
    ia, ib = carte.index('2007-03'), carte.index('2013-09')
    F['salita_2007_2013'] = F['i'].map(lambda i: NS['quartieri'][str(i)][ib] - NS['quartieri'][str(i)][ia])
    M = Q.merge(F[['i', 'q10', 'q22', 'd', 'sog', 's5', 'salita_2007_2013']], on='i')
    NMIN = 30  # quartieri con meno di 30 punti (0,3 km2 misurati) esclusi dall'accostamento
    M = M[(M.punti >= NMIN)].copy()
    cen = {NIL_ID[k]: (NIL_GEOM[k].centroid.x, NIL_GEOM[k].centroid.y) for k in range(len(NIL_GEOM))}
    M['cx'] = M.i.map(lambda i: cen[i][0]); M['cy'] = M.i.map(lambda i: cen[i][1])
    def parziale(a, b, zs):
        """Spearman tolti gli effetti lineari (sui ranghi) delle coordinate: correlazione parziale."""
        ra, rb = stats.rankdata(a), stats.rankdata(b)
        Z = np.column_stack([np.ones(len(a))] + [stats.rankdata(z) for z in zs])
        ea = ra - Z @ np.linalg.lstsq(Z, ra, rcond=None)[0]; eb = rb - Z @ np.linalg.lstsq(Z, rb, rcond=None)[0]
        return float(np.corrcoef(ea, eb)[0, 1])
    def sp(x, y, nome):
        a1, a2 = M[x].to_numpy(), M[y].to_numpy()
        r = stats.spearmanr(a1, a2)
        rng = np.random.default_rng(1); b = []; bp = []
        zs = [M.cx.to_numpy(), M.cy.to_numpy()]
        for _ in range(2000):
            ix = rng.integers(0, len(M), len(M)); b.append(stats.spearmanr(a1[ix], a2[ix])[0])
            bp.append(parziale(a1[ix], a2[ix], [z[ix] for z in zs]))
        lo_, hi_ = np.percentile(b, [2.5, 97.5]); plo, phi = np.percentile(bp, [2.5, 97.5])
        rp = parziale(a1, a2, zs)
        res = {'n': int(len(M)), 'rho': round(float(r[0]), 3), 'p': float(r[1]), 'ic95': [round(float(lo_), 3), round(float(hi_), 3)],
               'rho_a_parita_di_posizione': round(rp, 3), 'ic95_a_parita_di_posizione': [round(float(plo), 3), round(float(phi), 3)]}
        print(nome, res); acc[nome] = res
    sp('vel_media', 'd', 'velocita_vs_variazione_falda_2010_2022')
    sp('vel_media', 'salita_2007_2013', 'velocita_vs_salita_falda_2007_2013')
    sp('vel_media', 'q22', 'velocita_vs_quota_falda_2022')
    sp('vel_media', 'sog', 'velocita_vs_profondita_falda_2022')
    # la velocita' contro la sola posizione (ovest-est, nord-sud): quanto e' una questione di geografia
    for c_, nome in (('cx', 'velocita_vs_longitudine'), ('cy', 'velocita_vs_latitudine')):
        r = stats.spearmanr(M.vel_media, M[c_]); acc[nome] = {'n': int(len(M)), 'rho': round(float(r[0]), 3), 'p': float(r[1])}; print(nome, acc[nome])
    # gruppi: quartieri dove la falda e' scesa di piu' (terzo basso) contro dove e' scesa meno
    t1, t2 = M.d.quantile([1 / 3, 2 / 3])
    g1, g2 = M[M.d <= t1], M[M.d >= t2]
    acc['terzi'] = {'falda_scesa_di_piu': {'n': int(len(g1)), 'vel_media_dei_quartieri': round(float(g1.vel_media.mean()), 3), 'soglia_d': round(float(t1), 2)},
                    'falda_scesa_di_meno': {'n': int(len(g2)), 'vel_media_dei_quartieri': round(float(g2.vel_media.mean()), 3), 'soglia_d': round(float(t2), 2)}}
    print(acc['terzi'])
    # prova di robustezza: soglia 100 punti
    M2 = M[M.punti >= 100]
    r2 = stats.spearmanr(M2.vel_media, M2.d); acc['robustezza_100_punti'] = {'n': int(len(M2)), 'rho': round(float(r2[0]), 3), 'p': float(r2[1])}
    print('robustezza', acc['robustezza_100_punti'])
    acc['quartieri_esclusi_meno_di_%d_punti' % NMIN] = [r for r in Q[Q.punti < NMIN].quartiere.tolist()]
    Q = Q.merge(F[['i', 'd', 'sog']].rename(columns={'d': 'falda_variazione_2010_2022_m', 'sog': 'falda_profondita_2022_m'}), on='i', how='left')

# ---------- scrittura ----------
Q.to_csv(os.path.join(OUT, 'suolo_quartieri.csv'), index=False, sep=';', decimal='.')
nome_q = Q.set_index('i')
quart_json = [{'i': int(r.i), 'n': r.quartiere, 'ab': (None if pd.isna(r.abitanti) else int(r.abitanti)), 'np': int(r.punti), 'cop': (None if pd.isna(r.copertura) else float(r.copertura)),
               'vm': (None if pd.isna(r.vel_media) else float(r.vel_media)), 'vd': (None if pd.isna(r.vel_mediana) else float(r.vel_mediana)),
               'su': (None if pd.isna(r.quota_sopra_1) else float(r.quota_sopra_1)), 'giu': (None if pd.isna(r.quota_sotto_1) else float(r.quota_sotto_1))} for r in Q.itertuples()]
out = {'citta': citta, 'quartieri': quart_json, 'accostamento_falda': acc,
       'serie': {'date': ['%s-%s-%s' % (d[:4], d[4:6], d[6:]) for d in dates], 'media': [round(float(x), 2) for x in mean_t0],
                 'tendenza_mm_anno': round(float(fit.slope), 3), 'r2': round(float(fit.rvalue ** 2), 3), 'ultimo_mm': round(float(mean_t0[-1]), 2),
                 'giu10': [round(float(x), 2) for x in g_down], 'su10': [round(float(x), 2) for x in g_up],
                 'soglia_p10': round(float(lo), 2), 'soglia_p90': round(float(hi), 2),
                 'scarto_inverno_mm': round(inverno, 3), 'scarto_estate_mm': round(estate, 3)},
      }
json.dump(out, open(os.path.join(OUT, 'suolo.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for f in ['suolo.json', 'suolo_quartieri.csv', 'suolo_serie.csv']:
    print(f, os.path.getsize(os.path.join(OUT, f)), 'byte')
