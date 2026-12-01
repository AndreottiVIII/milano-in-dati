"""Superficie costruita 1975-2020 (GHS-BUILT-S R2023A, JRC / Commissione europea): per anelli di distanza dal Duomo e per comune.

Fonte: JRC, GHS-BUILT-S R2023A (Pesaresi e Politis), griglia di 100 m (proiezione Mollweide ESRI:54009), ogni cella = m2 di edifici (0-10.000).
Dove sono i file: _esplorazione/dati_nuovi/ghsl_built_s/x_GHS_BUILT_S_E<anno>_*/ (tessera R4_C19, un raster per anno 1975, 1980, ... 2020).
Confini dei comuni: docs/hinterland/data/comuni.geojson (ISTAT 2021, solo lettura).

Scrive FILE NUOVI (non tocca quelli esistenti):
  docs/suolo/data/costruito_anelli.csv       8 anelli + totale entro 50 km
  docs/suolo/data/costruito_riepilogo.json   i numeri di Milano e del confronto con ISPRA, per la pagina Suolo
  docs/hinterland/data/costruito_comuni.csv  Milano + 187 comuni, ettari costruiti per ogni anno

Differenza dal programma di esplorazione (ghsl_serie_analisi.py): la distanza dal Duomo e' calcolata su una proiezione
equidistante centrata sul Duomo (cerchi veri), non sulle coordinate Mollweide (che deformano le distanze di qualche percento).
Uso: python -I -X utf8 suolo/scripts/costruito_ghsl.py [percorso assoluto di milano-in-dati]"""
import csv, glob, json, os, sys, warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)
import numpy as np, rasterio
from rasterio import features, windows
from pyproj import Transformer, CRS
from shapely.geometry import shape, mapping
from shapely.ops import transform as shp_transform

R = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\davide\Desktop\ClaudeTower\milano-in-dati"
GH = os.path.join(R, "_esplorazione", "dati_nuovi", "ghsl_built_s")
EPOCHS = list(range(1975, 2021, 5))
DUOMO = (9.1900, 45.4642)
ANELLI = [(0, 3), (3, 6), (6, 10), (10, 15), (15, 20), (20, 30), (30, 40), (40, 50)]

to_moll = Transformer.from_crs("EPSG:4326", "ESRI:54009", always_xy=True)
aeqd = CRS.from_proj4("+proj=aeqd +lat_0=%s +lon_0=%s +datum=WGS84 +units=m +no_defs" % (DUOMO[1], DUOMO[0]))
moll_to_aeqd = Transformer.from_crs("ESRI:54009", aeqd, always_xy=True)

def tif(y):
    return glob.glob(os.path.join(GH, "x_GHS_BUILT_S_E%d_*" % y, "GHS_BUILT_S_E%d_*.tif" % y))[0]

src = {y: rasterio.open(tif(y)) for y in EPOCHS}
ref = src[2020]
for y in EPOCHS:
    assert src[y].transform == ref.transform and src[y].shape == ref.shape and src[y].crs == ref.crs, y

def leggi(y, w):
    a = src[y].read(1, window=w).astype("float64")
    a[(a < 0) | (a > 10000)] = 0          # valori fuori scala = senza dato
    return a

# ---------- anelli dal Duomo ----------
cx, cy = to_moll.transform(*DUOMO)
RAGGIO = 52000
w = windows.from_bounds(cx - RAGGIO, cy - RAGGIO, cx + RAGGIO, cy + RAGGIO, ref.transform).round_offsets().round_lengths()
tw = ref.window_transform(w)
cols = np.arange(w.width) + 0.5
rows = np.arange(w.height) + 0.5
xs = tw.c + cols * tw.a                    # centro delle celle, Mollweide
ys = tw.f + rows * tw.e
XX, YY = np.meshgrid(xs, ys)
ax, ay = moll_to_aeqd.transform(XX, YY)
dist_km = np.hypot(ax, ay) / 1000.0
stack = {y: leggi(y, w) for y in EPOCHS}   # m2 di edifici per cella
CELLA_HA = 1.0                             # 100 m x 100 m = 1 ettaro (la proiezione Mollweide conserva le aree)

righe_anelli = []
def riga_anello(nome, k0, k1):
    m = (dist_km >= k0) & (dist_km < k1)
    ha_area = m.sum() * CELLA_HA
    ha = {y: stack[y][m].sum() / 1e4 for y in EPOCHS}
    return nome, k0, k1, ha_area, ha

for k0, k1 in ANELLI:
    righe_anelli.append(riga_anello("%d-%d" % (k0, k1), k0, k1))
tot = riga_anello("0-50", 0, 50)
righe_anelli.append(tot)
tot15 = riga_anello("0-15", 0, 15)

with open(os.path.join(R, "docs", "suolo", "data", "costruito_anelli.csv"), "w", newline="", encoding="utf-8") as fh:
    wr = csv.writer(fh, delimiter=";")
    wr.writerow(["anello_km_dal_duomo", "area_ha", *["costruito_%d_ha" % y for y in EPOCHS], "quota_1975_pc", "quota_2020_pc", "nuovo_1975_2020_ha", "variazione_1975_2020_pc", "area_teorica_ha"])
    for nome, k0, k1, a, ha in righe_anelli:
        wr.writerow([nome, round(a, 1), *[round(ha[y], 1) for y in EPOCHS], round(100 * ha[1975] / a, 3), round(100 * ha[2020] / a, 3),
                     round(ha[2020] - ha[1975], 1), round(100 * (ha[2020] / ha[1975] - 1), 3), round(np.pi * (k1 ** 2 - k0 ** 2) * 100, 0)])

# ---------- comuni ----------
com = json.load(open(os.path.join(R, "docs", "hinterland", "data", "comuni.geojson"), encoding="utf-8"))["features"]
nomi = {}
for r in csv.DictReader(open(os.path.join(R, "docs", "hinterland", "data", "comuni.csv"), encoding="utf-8")):
    nomi[r["cod"]] = (r["comune"], r["gruppo"])
def conta(geom):
    minx, miny, maxx, maxy = geom.bounds
    ww = windows.from_bounds(minx, miny, maxx, maxy, ref.transform).round_offsets().round_lengths()
    ww = windows.Window(ww.col_off - 1, ww.row_off - 1, ww.width + 2, ww.height + 2)
    t = ref.window_transform(ww)
    mask = features.rasterize([(mapping(geom), 1)], out_shape=(ww.height, ww.width), transform=t, all_touched=False, fill=0).astype(bool)
    return {y: leggi(y, ww)[mask].sum() / 1e4 for y in EPOCHS}, float(mask.sum())
res = {}
for f in com:
    cod = f["properties"]["i"]
    g = shp_transform(to_moll.transform, shape(f["geometry"]))
    ha, area = conta(g)
    res[cod] = (nomi[cod][0], nomi[cod][1], area, ha)
assert len(res) == 188 and "015146" in res, len(res)
with open(os.path.join(R, "docs", "hinterland", "data", "costruito_comuni.csv"), "w", newline="", encoding="utf-8") as fh:
    wr = csv.writer(fh, delimiter=";")
    wr.writerow(["cod", "comune", "gruppo", "area_ha", *["costruito_%d_ha" % y for y in EPOCHS], "quota_1975_pc", "quota_2020_pc", "nuovo_1975_2020_ha", "variazione_1975_2020_pc"])
    for cod, (n, g, a, ha) in sorted(res.items()):
        v = 100 * (ha[2020] / ha[1975] - 1) if ha[1975] > 0 else ""
        wr.writerow([cod, n, g, round(a, 1), *[round(ha[y], 1) for y in EPOCHS], round(100 * ha[1975] / a, 3), round(100 * ha[2020] / a, 3), round(ha[2020] - ha[1975], 1), round(v, 3) if v != "" else ""])

# ---------- riepilogo per la pagina ----------
mi = res["015146"]
hint = [(c, r) for c, r in res.items() if c != "015146"]
sh = sum(r[3][1975] for c, r in hint); s20 = sum(r[3][2020] for c, r in hint)
a_h = sum(r[2] for c, r in hint)
isp = json.load(open(os.path.join(R, "docs", "suolo", "data", "riepilogo.json"), encoding="utf-8"))["milano"]
mi75, mi20, mi05 = mi[3][1975], mi[3][2020], mi[3][2005]
rie = {
    "fonte": "JRC GHS-BUILT-S R2023A",
    "milano": {"ha_1975": round(mi75, 1), "ha_2020": round(mi20, 1), "area_ha": round(mi[2], 1),
               "var_pc": round(100 * (mi20 / mi75 - 1), 2), "nuovo_ha": round(mi20 - mi75, 1),
               "quota_1975": round(100 * mi75 / mi[2], 3), "quota_2020": round(100 * mi20 / mi[2], 3),
               "var_2005_2020_pc": round(100 * (mi20 / mi05 - 1), 2),
               "serie": {str(y): round(mi[3][y], 1) for y in EPOCHS}},
    "ispra": {"milano_pct25": isp["pct25"], "var_2006_2025_pc": round(100 * (isp["ha25"] / isp["ha06"] - 1), 2)},
    "hinterland": {"n": len(hint), "ha_1975": round(sh, 1), "ha_2020": round(s20, 1), "var_pc": round(100 * (s20 / sh - 1), 2), "area_ha": round(a_h, 1)},
    "entro_50_km": {"ha_1975": round(tot[4][1975], 1), "ha_2020": round(tot[4][2020], 1), "var_pc": round(100 * (tot[4][2020] / tot[4][1975] - 1), 2)},
    "entro_15_km": {"ha_1975": round(tot15[4][1975], 1), "ha_2020": round(tot15[4][2020], 1), "var_pc": round(100 * (tot15[4][2020] / tot15[4][1975] - 1), 2)},
    "quota_nuovo_milano_su_50km_pc": round(100 * (mi20 - mi75) / (tot[4][2020] - tot[4][1975]), 2),
    "anni_con_immagini": [1975, 1990, 2000, 2014, 2018],
}
json.dump(rie, open(os.path.join(R, "docs", "suolo", "data", "costruito_riepilogo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)

# ---------- controlli a video ----------
print("ISPRA Milano", rie["ispra"])
print("Milano GHSL", {k: v for k, v in rie["milano"].items() if k != "serie"})
print("hinterland", rie["hinterland"], "| 0-15 km", rie["entro_15_km"], "| 0-50 km", rie["entro_50_km"], "| quota Milano nuovo", rie["quota_nuovo_milano_su_50km_pc"])
for nome, k0, k1, a, ha in righe_anelli:
    print("%-6s area %8.0f (teorica %8.0f) | %8.1f -> %8.1f ha | quota %5.1f%% -> %5.1f%% | %+6.1f%%" % (nome, a, np.pi * (k1 ** 2 - k0 ** 2) * 100, ha[1975], ha[2020], 100 * ha[1975] / a, 100 * ha[2020] / a, 100 * (ha[2020] / ha[1975] - 1)))
top = sorted(hint, key=lambda c: -(c[1][3][2020] - c[1][3][1975]))[:5]
print("piu ettari nuovi:", [(r[0], round(r[3][2020] - r[3][1975])) for c, r in top])
q = [100 * r[3][2020] / r[2] for c, r in hint]
print("comuni con quota 2020 sopra Milano:", sum(1 for x in q if x > 100 * mi20 / mi[2]))
