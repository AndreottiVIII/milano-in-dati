"""Forme dei 88 quartieri (NIL) già proiettate, per le quattro mappe «Milano si sveglia» della pagina Quanto aspetti alla fermata.
Fonte dei confini: docs/caldo/data/nil.geojson (Comune di Milano, NIL, CC BY; già pubblicato). Nessun download.
Metodo: longitudine corretta con il coseno della latitudine media, scala fissa (larghezza 400), coordinate a un decimale, ogni anello un tratto «M…Z» (riempimento pari-dispari: un quartiere ha un buco).
Scrive docs/attesa-fermata/data/risveglio_forme.json ({w, h, f:[{i: codice NIL, d: tracciato}]}). Si può rilanciare quando si vuole: il risultato è sempre lo stesso.
Uso: python -I -X utf8 attesa-fermata/scripts/risveglio_forme.py"""
import json, math, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
g = json.load(open(os.path.join(R, 'docs', 'caldo', 'data', 'nil.geojson'), encoding='utf-8'))
fer = json.load(open(os.path.join(R, 'docs', 'attesa-fermata', 'data', 'fermate.json'), encoding='utf-8'))
ids_fer = {q['id'] for q in fer['quartieri']}
ids_geo = {f['properties']['i'] for f in g['features']}
assert ids_fer == ids_geo and len(ids_geo) == 88, (len(ids_fer), len(ids_geo), ids_fer ^ ids_geo)
pts = [p for f in g['features'] for poly in (f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiPolygon' else [f['geometry']['coordinates']]) for r in poly for p in r]
lo0, lo1 = min(p[0] for p in pts), max(p[0] for p in pts)
la0, la1 = min(p[1] for p in pts), max(p[1] for p in pts)
kx = math.cos(math.radians((la0 + la1) / 2))
W = 400.0
sc = W / ((lo1 - lo0) * kx)
H = round((la1 - la0) * sc, 1)
def anello(r):
    return 'M' + 'L'.join('%s,%s' % (('%.1f' % ((x - lo0) * kx * sc)).rstrip('0').rstrip('.'), ('%.1f' % ((la1 - y) * sc)).rstrip('0').rstrip('.')) for x, y in r[:-1]) + 'Z'
F = []
for f in sorted(g['features'], key=lambda f: f['properties']['i']):
    polys = f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiPolygon' else [f['geometry']['coordinates']]
    F.append({'i': f['properties']['i'], 'd': ''.join(anello(r) for poly in polys for r in poly)})
out = os.path.join(R, 'docs', 'attesa-fermata', 'data', 'risveglio_forme.json')
open(out, 'w', encoding='utf-8', newline='\n').write(json.dumps({'w': int(W), 'h': H, 'f': F}, ensure_ascii=False, separators=(',', ':')))
print(out, os.path.getsize(out), 'byte', 'altezza', H)
