"""Disegna le province italiane (confini Natural Earth, pubblico dominio) come percorsi SVG, con i codici ISTAT.
Le 8 province sarde di Natural Earth si riuniscono nelle 5 attuali: Sassari+Olbia-Tempio, Nuoro+Ogliastra, Cagliari, Oristano,
Sud Sardegna=Carbonia-Iglesias+Medio Campidano (confini approssimati: le nuove province hanno limiti un po' diversi).
Uso: python -I -X utf8 mappa_province.py <shapefile> <nomi_aree.json> <uscita.json>"""
import sys, json, math
import shapefile
from shapely.geometry import shape
from shapely.ops import unary_union
shp, nomi_f, out = sys.argv[1:4]
nomi = json.load(open(nomi_f, encoding='utf-8'))
inv = {v: k for k, v in nomi.items() if len(k) == 5 and k.startswith('IT')}
ECC = {'Aoste': "Valle d'Aosta / Vallée d'Aoste", 'Bozen': 'Bolzano / Bozen', 'Turin': 'Torino', 'Crotene': 'Crotone',
       'Reggio Calabria': 'Reggio di Calabria', 'Reggio Emilia': "Reggio nell'Emilia", 'Monza e Brianza': 'Monza e della Brianza',
       'Barletta-Andria Trani': 'Barletta-Andria-Trani', 'Oristrano': 'Oristano'}
SARD = {'Olbia-Tempio': 'Sassari', 'Ogliastra': 'Nuoro', 'Carbonia-Iglesias': 'Sud Sardegna', 'Medio Campidano': 'Sud Sardegna'}
sf = shapefile.Reader(shp, encoding='utf-8')
campi = [f[0] for f in sf.fields[1:]]
gruppi = {}
for sr in sf.shapeRecords():
    a = dict(zip(campi, sr.record))
    if a.get('iso_a2') != 'IT':
        continue
    nome = ECC.get(a['name'], a['name'])
    nome = SARD.get(nome, nome)
    gruppi.setdefault(nome, []).append(shape(sr.shape.__geo_interface__))
LAT0, LON0, K = 47.2, 6.5, 100.0
ck = math.cos(math.radians(42))
def pr(lon, lat):
    return ((lon - LON0) * ck * K, (LAT0 - lat) * K)
res, mancanti = [], []
for nome, geoms in gruppi.items():
    cod = inv.get(nome)
    if not cod:
        mancanti.append(nome); continue
    g = unary_union(geoms).simplify(0.012, preserve_topology=True)
    polys = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    d = ''
    for p in polys:
        if p.area < 0.0008:  # isolotti minuscoli
            continue
        for ring in [p.exterior]:
            pts = [pr(*c) for c in ring.coords]
            d += 'M' + 'L'.join('%d %d' % (round(x), round(y)) for x, y in pts) + 'Z'
    c = g.representative_point()
    cx, cy = pr(c.x, c.y)
    cen = g.centroid; gx, gy = pr(cen.x, cen.y)
    res.append({'id': cod, 'nome': nome, 'd': d, 'cx': round(gx), 'cy': round(gy)})
res.sort(key=lambda r: r['id'])
W = round((18.6 - LON0) * ck * K); H = round((LAT0 - 36.5) * K)
json.dump({'w': W, 'h': H, 'prov': res}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(res), 'province; mancanti:', mancanti, '; W,H', W, H)
codes = {r['id'] for r in res}
print('codici ISTAT 2022 senza forma:', sorted(k for k in nomi if len(k) == 5 and k.startswith('IT') and k not in codes and k in ()))
