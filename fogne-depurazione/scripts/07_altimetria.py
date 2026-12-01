"""Altimetria di Milano: quanto e' alta la citta' sul livello del mare.

Uso:  python -I -X utf8 07_altimetria.py <nil.geojson> <docs/fogne/data> <cartella raw/altimetria>
Esempio (dalla cartella del filone):
  python -I -X utf8 scripts/07_altimetria.py ../docs/alberi/data/nil.geojson ../docs/fogne/data raw/altimetria

Fonte: Regione Lombardia, DTM 5x5 m, edizione 2015 (modello digitale del TERRENO, senza edifici ne' alberi),
quote in metri sul livello del mare, accuratezza 0,30 m nelle aree urbane (scheda dei metadati del Geoportale
della Lombardia). Licenza CC BY 4.0 (campo "vincoli di fruibilita'" della stessa scheda).
Servizio pubblico, senza accesso riservato: https://www.cartografia.servizirl.it/arcgis2/rest/services/BaseMap/DTM5_RL_img/ImageServer
(il sito non ha robots.txt; richieste: 4 in tutto, User-Agent "milano-in-dati/1.0").

Cosa fa
1. Scarica 4 riquadri GeoTIFF (float32, 5 m, EPSG:32632) che coprono il Comune e li salva in raw/ (riprende da dove era).
2. Li unisce, tiene i pixel dentro il Comune (88 quartieri di nil.geojson, portati in EPSG:32632).
3. Calcola quota media, mediana, minima, massima, percentili; punto piu' alto e piu' basso; quota di piazza Duomo.
4. Per quartiere: media, mediana, minima, massima, 5 e 95 percentile, % di territorio a quota < 110 m e > 130 m.
5. Pendenza generale: piano medio (regressione) -> direzione di discesa e metri per chilometro; prova per fasce.
6. Profilo della quota lungo l'asse nord-ovest/sud-est che passa dal Duomo (fascia larga 1,5 km).
7. Istogramma delle quote, e un elenco dei "colli e buche": gruppi di pixel piu' alti o piu' bassi,
   per riconoscere cosa sono (Monte Stella, rilevati, sottopassi...).
8. Scrive file leggeri (tutti sotto 2 MB): altimetria_quartieri.csv, altimetria.json
"""
import sys, os, json, csv, math, urllib.request, urllib.parse
import numpy as np
import shapely
from shapely.geometry import shape, Point
from shapely.ops import transform as shp_transform
from pyproj import Transformer
import rasterio
from rasterio.features import rasterize
from rasterio.merge import merge
from scipy import ndimage

NIL, OUT, RAW = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(RAW, exist_ok=True)
BASE = 'https://www.cartografia.servizirl.it/arcgis2/rest/services/BaseMap/DTM5_RL_img/ImageServer/exportImage'
XS = [502500, 512350, 522200]
YS = [5025400, 5034200, 5043000]
PX = 5.0

# ---------- 1. scarico (4 riquadri) ----------
tiles = []
for j in range(2):
    for i in range(2):
        bb = (XS[i], YS[j], XS[i + 1], YS[j + 1])
        fn = os.path.join(RAW, 'dtm5_%d_%d.tif' % (bb[0], bb[1]))
        if not os.path.exists(fn):
            w, h = int((bb[2] - bb[0]) / PX), int((bb[3] - bb[1]) / PX)
            q = urllib.parse.urlencode({'bbox': '%d,%d,%d,%d' % bb, 'bboxSR': 32632, 'imageSR': 32632, 'size': '%d,%d' % (w, h),
                                        'format': 'tiff', 'pixelType': 'F32', 'interpolation': 'RSP_NearestNeighbor', 'f': 'image'})
            req = urllib.request.Request(BASE + '?' + q, headers={'User-Agent': 'milano-in-dati/1.0'})
            print('scarico', fn, flush=True)
            with urllib.request.urlopen(req, timeout=300) as r, open(fn + '.part', 'wb') as o:
                o.write(r.read())
            os.replace(fn + '.part', fn)
        tiles.append(fn)

srcs = [rasterio.open(t) for t in tiles]
arr, tr = merge(srcs)
Z = arr[0].astype('float32')
for s in srcs:
    s.close()
H, W = Z.shape
print('mosaico', Z.shape, 'quote', float(np.nanmin(Z)), float(np.nanmax(Z)))
X0, Y1 = tr.c, tr.f  # angolo in alto a sinistra
xc = X0 + (np.arange(W) + 0.5) * PX
yc = Y1 - (np.arange(H) + 0.5) * PX

# ---------- 2. quartieri e Comune in EPSG:32632 ----------
T_FWD = Transformer.from_crs(4326, 32632, always_xy=True)
T_INV = Transformer.from_crs(32632, 4326, always_xy=True)
gj = json.load(open(NIL, encoding='utf-8'))
Q = []
for f in gj['features']:
    g = shp_transform(lambda x, y, z=None: T_FWD.transform(x, y), shape(f['geometry']))
    Q.append({'i': f['properties']['i'], 'n': f['properties']['n'], 'g': g})
com = shapely.union_all([q['g'] for q in Q])
print('area comune km2', com.area / 1e6)


def mask_of(g):
    return rasterize([(g, 1)], out_shape=(H, W), transform=tr, fill=0, dtype='uint8', all_touched=False).astype(bool)


M = mask_of(com)
valid = M & np.isfinite(Z)
print('pixel nel Comune', int(valid.sum()), 'area km2', valid.sum() * 25 / 1e6)
zc = Z[valid]


def ll(r, c):
    x, y = xc[c], yc[r]
    lon, lat = T_INV.transform(x, y)
    return float(lat), float(lon)


def quota_in(lat, lon):
    x, y = T_FWD.transform(lon, lat)
    c = int((x - X0) / PX)
    r = int((Y1 - y) / PX)
    return float(Z[r, c])


def media_raggio(lat, lon, rad):
    x, y = T_FWD.transform(lon, lat)
    xx, yy = np.meshgrid(xc, yc)
    m = (xx - x) ** 2 + (yy - y) ** 2 <= rad ** 2
    return float(np.nanmean(Z[m]))


# ---------- 3. numeri della citta' ----------
Zm = np.where(valid, Z, np.nan)
imax = np.unravel_index(np.nanargmax(Zm), Zm.shape)
imin = np.unravel_index(np.nanargmin(Zm), Zm.shape)
pct = {str(p): float(np.percentile(zc, p)) for p in (1, 5, 10, 25, 50, 75, 90, 95, 99)}
citta = {
    'pixel': int(valid.sum()), 'km2': float(valid.sum() * 25 / 1e6),
    'media': float(zc.mean()), 'mediana': float(np.median(zc)), 'min': float(zc.min()), 'max': float(zc.max()),
    'percentili': pct,
    'max_luogo': ll(*imax), 'min_luogo': ll(*imin),
}
DUOMO = (45.46417, 9.19002)
citta['duomo'] = quota_in(*DUOMO)
citta['duomo_raggio100'] = media_raggio(DUOMO[0], DUOMO[1], 100)
print(json.dumps(citta, indent=1))

# ---------- 4. colli e buche: gruppi di pixel estremi ----------
# gruppi connessi di pixel sopra (mediana+25 m) o sotto (mediana-12 m); servono a capire cosa sono i punti estremi
def gruppi(sel, ordina_alto):
    lab, n = ndimage.label(sel)
    out = []
    for k in range(1, n + 1):
        rr, cc = np.where(lab == k)
        if len(rr) < 20:
            continue
        zz = Zm[rr, cc]
        j = np.argmax(zz) if ordina_alto else np.argmin(zz)
        la, lo = ll(rr[j], cc[j])
        out.append({'pixel': int(len(rr)), 'area_ha': float(len(rr) * 25 / 1e4), 'estremo': float(zz[j]), 'lat': la, 'lon': lo,
                    'media': float(zz.mean())})
    out.sort(key=lambda d: -d['estremo'] if ordina_alto else d['estremo'])
    return out[:12]


alti = gruppi(np.nan_to_num(Zm, nan=-1) > np.median(zc) + 25, True)
print('gruppi alti', [(round(g['estremo'], 1), round(g['lat'], 4), round(g['lon'], 4), round(g['area_ha'], 1)) for g in alti[:8]])

# Monte Stella (collina di macerie): cima = massimo entro 500 m da 45.4909 N 9.1346 E;
# base = quota mediana in un anello tra 700 e 1.200 m dalla cima (la pianura intorno)
sx, sy = T_FWD.transform(9.1346, 45.4909)
XX, YY = np.meshgrid(xc, yc)
D2 = (XX - sx) ** 2 + (YY - sy) ** 2
cima = float(np.nanmax(np.where(D2 <= 500 ** 2, Z, np.nan)))
base = float(np.nanmedian(np.where((D2 >= 700 ** 2) & (D2 <= 1200 ** 2), Z, np.nan)))
citta['monte_stella'] = {'cima': cima, 'pianura_intorno': base, 'dislivello': cima - base}
del XX, YY, D2
# secondo "punto alto": il cavalcavia dello svincolo della Tangenziale Nord vicino a Expo/Rho (45.529 N 9.093 E)
citta['cavalcavia_tangenziale_nord'] = quota_in(45.52886, 9.09333)
print('Monte Stella', citta['monte_stella'], 'cavalcavia', citta['cavalcavia_tangenziale_nord'])

# ---------- 5. quartieri ----------
rows = []
for q in Q:
    m = mask_of(q['g']) & np.isfinite(Z)
    z = Z[m]
    if len(z) == 0:
        continue
    rr, cc = np.where(m)
    ia, ib = np.argmax(Z[m]), np.argmin(Z[m])
    rows.append({'i': q['i'], 'n': q['n'], 'np': int(len(z)), 'media': float(z.mean()), 'mediana': float(np.median(z)), 'min': float(z.min()), 'max': float(z.max()),
                 'p5': float(np.percentile(z, 5)), 'p95': float(np.percentile(z, 95)),
                 'max_lat_lon': ll(rr[ia], cc[ia]), 'min_lat_lon': ll(rr[ib], cc[ib])})
rows.sort(key=lambda d: -d['media'])
print('quartieri', len(rows), 'piu alti', [(r['n'], round(r['media'], 1)) for r in rows[:4]], 'piu bassi', [(r['n'], round(r['media'], 1)) for r in rows[-4:]])

# ---------- 6. pendenza: piano medio ----------
# sottocampione ogni 10 pixel (50 m); escluse le "colline" artificiali (gruppi alti) perche' non sono la pendenza del terreno
ex = ndimage.binary_dilation(np.nan_to_num(Zm, nan=-1) > np.median(zc) + 25, iterations=40)
sel = valid & ~ex
rr, cc = np.where(sel)
rr, cc = rr[::50], cc[::50]
xx, yy, zz = xc[cc], yc[rr], Z[rr, cc]
A = np.c_[xx - xx.mean(), yy - yy.mean(), np.ones(len(xx))]
coef, *_ = np.linalg.lstsq(A, zz, rcond=None)
gx, gy = coef[0], coef[1]  # metri per metro verso est e verso nord
grad = math.hypot(gx, gy)
# direzione di discesa: bussola (0 = nord, 90 = est)
disc_az = (math.degrees(math.atan2(-gx, -gy))) % 360
res = zz - A @ coef
pend = {'m_per_km': grad * 1000, 'discesa_azimut_gradi': disc_az, 'r2': float(1 - res.var() / zz.var()),
        'scarto_residuo_m': float(res.std()), 'n': int(len(zz))}
print('pendenza', pend)

# fasce ortogonali alla discesa: quota media per fascia di distanza lungo la direzione di discesa
az = math.radians(disc_az)
dx, dy = math.sin(az), math.cos(az)  # versore di discesa
cx, cy = T_FWD.transform(DUOMO[1], DUOMO[0])
sp = ((xc[cc] - cx) * dx + (yc[rr] - cy) * dy) / 1000.0  # km lungo la discesa (0 = Duomo, positivo = verso sud-est)
# quote prese sul Comune intero (esclusi i colli), per fasce da 1 km
fasce = []
for a in np.arange(math.floor(sp.min()), math.ceil(sp.max()), 1.0):
    mm = (sp >= a) & (sp < a + 1)
    if mm.sum() > 20:
        fasce.append([float(a + .5), float(zz[mm].mean()), int(mm.sum())])
pend['fasce_km'] = fasce

# ---------- 7. profilo lungo l'asse di discesa ----------
# fascia larga 1,5 km (+-750 m) attorno alla retta per il Duomo, a passi di 250 m
perp_x, perp_y = -dy, dx
xs_all = xc[None, :]
ys_all = yc[:, None]
# per non creare due matrici enormi, lavoro solo sui pixel validi (non esclusi) sottocampionati ogni 4
rr2, cc2 = np.where(valid)
rr2, cc2 = rr2[::4], cc2[::4]
d_al = ((xc[cc2] - cx) * dx + (yc[rr2] - cy) * dy) / 1000.0
d_tr = ((xc[cc2] - cx) * perp_x + (yc[rr2] - cy) * perp_y)
z2 = Z[rr2, cc2]
prof = []
for a in np.arange(math.floor(d_al.min() * 4) / 4, math.ceil(d_al.max() * 4) / 4, 0.25):
    mm = (d_al >= a) & (d_al < a + 0.25) & (np.abs(d_tr) <= 750)
    if mm.sum() >= 30:
        v = z2[mm]
        prof.append([float(round(a + 0.125, 3)), float(round(np.median(v), 2)), float(round(np.percentile(v, 10), 2)), float(round(np.percentile(v, 90), 2)), int(mm.sum())])
print('profilo', len(prof), prof[0], prof[len(prof) // 2], prof[-1])

# ---------- 8. istogramma delle quote (classi da 2 m) ----------
lo, hi = math.floor(zc.min() / 2) * 2, math.ceil(zc.max() / 2) * 2
h, ed = np.histogram(zc, bins=np.arange(lo, hi + 2, 2))
isto = [[float(ed[k]), float(ed[k + 1]), float(100 * h[k] / len(zc))] for k in range(len(h))]

# ---------- 9. controllo con i punti radar EGMS (height_ortho): sono tetti e strade, non il terreno ----------
EG = os.path.join('..', '_esplorazione', 'dati_nuovi', 'egms_ortho_vertical', 'egms_milano_cache.npz')
if os.path.exists(EG):
    z = np.load(EG, allow_pickle=True)
    meta = z['meta']
    ex_, ey_ = Transformer.from_crs(3035, 32632, always_xy=True).transform(meta[:, 0], meta[:, 1])  # le coordinate EGMS sono in EPSG:3035
    ex_, ey_, eh = np.asarray(ex_), np.asarray(ey_), meta[:, 2]
    cc_ = ((ex_ - X0) / PX).astype(int)
    rr_ = ((Y1 - ey_) / PX).astype(int)
    ok = (cc_ >= 0) & (cc_ < W) & (rr_ >= 0) & (rr_ < H)
    ok[ok] = valid[rr_[ok], cc_[ok]]
    dz = eh[ok] - Z[rr_[ok], cc_[ok]]
    citta['controllo_egms'] = {'punti': int(ok.sum()), 'differenza_mediana_m': float(np.median(dz)), 'p10': float(np.percentile(dz, 10)), 'p90': float(np.percentile(dz, 90)),
                               'correlazione': float(np.corrcoef(eh[ok], Z[rr_[ok], cc_[ok]])[0, 1])}
    print('controllo EGMS', citta['controllo_egms'])

# ---------- scrittura ----------
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'altimetria_quartieri.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['id_quartiere', 'quartiere', 'pixel_5m', 'quota_media_m', 'quota_mediana_m', 'quota_minima_m', 'quota_massima_m', 'quota_5_percentile_m', 'quota_95_percentile_m'])
    for r in sorted(rows, key=lambda d: d['n']):
        w.writerow([r['i'], r['n'], r['np']] + [str(round(r[k], 2)).replace('.', ',') for k in ('media', 'mediana', 'min', 'max', 'p5', 'p95')])
out = {
    'fonte': 'Regione Lombardia, DTM 5x5, edizione 2015, CC BY 4.0',
    'citta': citta, 'pendenza': pend, 'profilo': {'passo_km': 0.25, 'larghezza_m': 1500, 'azimut_discesa': disc_az, 'punti': prof},
    'istogramma': isto, 'colli': alti[:8],
    'quartieri': [{'i': r['i'], 'n': r['n'], 'np': r['np'], 'm': round(r['media'], 2), 'md': round(r['mediana'], 2), 'lo': round(r['min'], 2), 'hi': round(r['max'], 2),
                   'p5': round(r['p5'], 2), 'p95': round(r['p95'], 2)} for r in sorted(rows, key=lambda d: d['n'])],
}
json.dump(out, open(os.path.join(OUT, 'altimetria.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('scritto', os.path.getsize(os.path.join(OUT, 'altimetria.json')), 'byte')
