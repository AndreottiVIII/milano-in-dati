"""I data center attorno a Milano: prepara i dati della pagina.

Legge  data-center/raw/DC_Milan_.xlsx            (Politecnico di Milano, Zenodo, CC BY 4.0, scaricato il 9/12/2026)
       docs/hinterland/data/comuni.geojson        (confini dei comuni, gia' nel sito)
       docs/hinterland/data/comuni.csv            (residenti al 1/1/2026, ISTAT, gia' nel sito)
       docs/consumi/data/pagina.json              (elettricita' della provincia di Milano 2025, Terna, gia' nel sito)
Scrive bozze-grafici/data-center-v2/data/siti.json, comuni_mappa.json, contesto.json

Uso:  python -I -X utf8 <percorso assoluto>/prepara.py <radice del progetto>
Si puo' rilanciare quante volte si vuole: riscrive sempre gli stessi file.
"""
import csv, json, math, os, re, sys
import openpyxl

R = os.path.abspath(sys.argv[1])
RAW = os.path.join(R, 'data-center', 'raw', 'DC_Milan_.xlsx')
OUT = os.path.join(R, 'bozze-grafici', 'data-center-v2', 'data')
os.makedirs(OUT, exist_ok=True)


def pulisci(s):
    return re.sub(r'\s+', ' ', (s or '').replace('\xa0', ' ')).strip()


def norm(s):
    return re.sub(r"[’'`]", "'", pulisci(s)).lower().replace('sesto s. giovanni', 'sesto san giovanni')


# ---------- confini e abitanti ----------
geo = json.load(open(os.path.join(R, 'docs', 'hinterland', 'data', 'comuni.geojson'), encoding='utf-8'))
feats = [f for f in geo['features'] if f['properties']['g'] in ('MI', 'MILANO')]
by_name = {norm(f['properties']['n']): f for f in feats}
pop = {}
with open(os.path.join(R, 'docs', 'hinterland', 'data', 'comuni.csv'), encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        pop[r['cod']] = int(float(r['pop_2026_stima']))

# ---------- elenco ----------
ST = {'ATTIVO': 'A', 'IN COSTRUZIONE': 'C', 'PROGETTO': 'P', 'PROPOSTA': 'P', '': ''}
wb = openpyxl.load_workbook(RAW)
ws = wb.active
siti = []
for r in ws.iter_rows(min_row=2, values_only=True):
    com = pulisci(r[0])
    if not com:
        continue
    f = by_name.get(norm(com))
    if f is None:
        sys.exit('Comune non trovato nei confini: ' + com)
    mw = pulisci(r[4])
    st = pulisci(r[5]).upper()
    if st not in ST:
        sys.exit('Stato sconosciuto: ' + st)
    siti.append({'c': f['properties']['n'], 'k': f['properties']['i'], 'o': pulisci(r[1]), 'n': pulisci(r[2]),
                 'i': pulisci(r[3]).strip(' ,'), 'f': '' if mw.lower() == 'n.a.' else mw, 's': ST[st]})

# controlli sui numeri scritti nella scheda della fonte
assert len(siti) == 67, len(siti)
cont = {k: sum(1 for s in siti if s['s'] == k) for k in 'ACP'}
assert cont == {'A': 33, 'C': 10, 'P': 23}, cont
assert sum(1 for s in siti if s['c'] == 'Milano') == 18
assert sum(1 for s in siti if s['c'] == 'Settimo Milanese') == 13
json.dump({'siti': siti}, open(os.path.join(OUT, 'siti.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------- mappa: solo la citta' metropolitana, proiezione piana ----------
def anelli(g):
    """Elenco di poligoni; ogni poligono e' una lista di anelli di (lon, lat)."""
    if g['type'] == 'Polygon':
        return [g['coordinates']]
    return g['coordinates']


lons = [c[0] for f in feats for pol in anelli(f['geometry']) for ring in pol for c in ring]
lats = [c[1] for f in feats for pol in anelli(f['geometry']) for ring in pol for c in ring]
lon0, lon1, lat0, lat1 = min(lons), max(lons), min(lats), max(lats)
KX = math.cos(math.radians((lat0 + lat1) / 2))
SC = 1000.0 / ((lon1 - lon0) * KX)
W = 1000
H = int(round((lat1 - lat0) * SC))


def prj(c):
    return ((c[0] - lon0) * KX * SC, (lat1 - c[1]) * SC)


def area_centro(ring):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        q = x0 * y1 - x1 * y0
        a += q
        cx += (x0 + x1) * q
        cy += (y0 + y1) * q
    if abs(a) < 1e-9:
        return 0, ring[0][0], ring[0][1]
    return a / 2, cx / (3 * a), cy / (3 * a)


com = []
for f in feats:
    d = ''
    best = (0, 0, 0)
    for pol in anelli(f['geometry']):
        for j, ring in enumerate(pol):
            pts = [prj(c) for c in ring]
            if pts[0] == pts[-1]:
                pts = pts[:-1]
            d += 'M' + 'L'.join('%.1f %.1f' % p for p in pts) + 'Z'
            if j == 0:
                a = area_centro(pts)
                if abs(a[0]) > abs(best[0]):
                    best = a
    p = f['properties']
    com.append({'k': p['i'], 'n': p['n'], 'd': d, 'cx': round(best[1], 1), 'cy': round(best[2], 1), 'pop': pop.get(p['i'])})
com.sort(key=lambda x: x['n'])
json.dump({'w': W, 'h': H, 'com': com}, open(os.path.join(OUT, 'comuni_mappa.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------- contesto: corrente della provincia di Milano (Terna, dalla pagina dei consumi) ----------
pg = json.load(open(os.path.join(R, 'docs', 'consumi', 'data', 'pagina.json'), encoding='utf-8'))
ult = pg['settori']['serie'][-1]
ctx = {
    'terna': {'anno': ult['anno'], 'gwh': ult['milano'], 'scarico': pg['data_scarico_terna']},
    'ore_anno': 8760,
    'scarico': '2026-12-09',
}
json.dump(ctx, open(os.path.join(OUT, 'contesto.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for n in ('siti', 'comuni_mappa', 'contesto'):
    print(n, os.path.getsize(os.path.join(OUT, n + '.json')), 'byte')
print('mappa', W, H, 'comuni', len(com), 'con siti', len({s['k'] for s in siti}))
