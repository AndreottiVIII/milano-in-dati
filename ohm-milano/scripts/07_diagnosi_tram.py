"""Diagnosi: tratti OHM «attivi oggi» (senza data di fine) che non hanno binari OSM di oggi entro 15 m. Solo controllo."""
import json, os, re, math, collections
from shapely.geometry import LineString
from shapely.ops import unary_union
QUI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(QUI))
LAT0, LON0 = 45.4642, 9.19; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
def xy(lon, lat): return ((lon - LON0) * KX, (lat - LAT0) * KY)
def G(e): return LineString([xy(p['lon'], p['lat']) for p in e['geometry']])
ohm = [e for e in json.load(open(os.path.join(R, 'ohm-milano/raw/ohm_milano.json'), encoding='utf-8'))['elements'] if e['type'] == 'way' and e.get('tags', {}).get('railway') == 'tram']
osm = [e for e in json.load(open(os.path.join(R, 'ohm-milano/raw/osm_tram_oggi.json'), encoding='utf-8'))['elements'] if e['type'] == 'way']
B = unary_union([G(e) for e in osm]).buffer(15)
fuori = []
for e in ohm:
    t = e['tags']
    if t.get('end_date'): continue
    g = G(e); q = g.intersection(B).length / g.length if g.length else 1
    if q < 0.5: fuori.append((round(g.length), t.get('start_date'), round(q, 2), e['geometry'][0]['lat'], e['geometry'][0]['lon'], {k: v for k, v in t.items() if k not in ('railway', 'gauge', 'electrified')}))
fuori.sort(key=lambda r: -r[0])
print(len(fuori), 'tratti', sum(r[0] for r in fuori) / 1000, 'km')
for r in fuori[:40]: print(r)
c = collections.Counter(e['tags'].get('service') for e in osm); print('OSM service', c)
