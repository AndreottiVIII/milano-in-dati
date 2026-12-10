"""Rete del tram di Milano anno per anno da OpenHistoricalMap (CC0).
- Binari tagliati sul confine del comune di Milano (docs/hinterland/data/comuni.geojson, g=MILANO).
- km di binari = somma delle lunghezze dei tratti attivi (un binario doppio conta due volte, se mappato come due tratti);
  km di rete = binari paralleli entro 12 m contati una volta (campioni ogni 10 m: un campione è "già coperto" se un tratto già contato passa entro 12 m).
- Attivo nell'anno Y: inizio <= Y e (fine assente o fine > Y). Tratti senza data d'inizio: esclusi (si dice nei limiti).
- «Chiusi in un anno non noto»: tratti OHM senza data di fine che oggi non hanno binari su OpenStreetMap entro 15 m (meno di metà della lunghezza):
  il binario non c'è più ma la mappa non dice quando ha chiuso. Si contano a parte: rete_km li esclude, rete_km_max li conta ancora attivi.
- Controllo: rete di oggi di OHM contro i binari di oggi su OpenStreetMap (raw/osm_tram_oggi.json, solo controllo, non si pubblica).
Scrive docs/metro/data/ohm_tram_anni.json (serie) e docs/metro/data/ohm_tram_tratti.json (tratti semplificati per la mappa), ohm-milano/qualita_tram.json.
Uso: python -I -X utf8 ohm-milano/scripts/06_tram.py"""
import json, os, re, math, collections
from shapely.geometry import LineString, shape, Point
from shapely.ops import transform, unary_union
from shapely.prepared import prep
QUI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(QUI))
LAT0, LON0 = 45.4642, 9.19; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
def xy(lon, lat): return ((lon - LON0) * KX, (lat - LAT0) * KY)
def ll(x, y): return (LON0 + x / KX, LAT0 + y / KY)
com = [f for f in json.load(open(os.path.join(R, 'docs', 'hinterland', 'data', 'comuni.geojson'), encoding='utf-8'))['features'] if f['properties'].get('g') == 'MILANO'][0]
MI = transform(lambda x, y, z=None: xy(x, y), shape(com['geometry'])).buffer(0); MIp = prep(MI)
def anno(v):
    m = re.match(r'(\d{4})', v or ''); return int(m.group(1)) if m else None
def linee(elements, filtro):
    out = []
    for e in elements:
        t = e.get('tags', {})
        if e['type'] != 'way' or not filtro(t) or 'geometry' not in e: continue
        g = LineString([xy(p['lon'], p['lat']) for p in e['geometry']])
        c = g.intersection(MI)
        if c.is_empty: continue
        parts = [c] if c.geom_type == 'LineString' else [p for p in getattr(c, 'geoms', []) if p.geom_type == 'LineString']
        for p in parts:
            if p.length > 1: out.append({'id': e['id'], 'a': anno(t.get('start_date')), 'c': anno(t.get('end_date')), 'g': p, 'vago': bool(re.search(r'[/~?]|\.\.', t.get('start_date:edtf', '') + t.get('end_date:edtf', '')))})
    return out
ohm = json.load(open(os.path.join(R, 'ohm-milano', 'raw', 'ohm_milano.json'), encoding='utf-8'))['elements']
T = linee(ohm, lambda t: t.get('railway') == 'tram')
senza = [x for x in T if x['a'] is None]
T_ok = [x for x in T if x['a'] is not None]
osm = json.load(open(os.path.join(R, 'ohm-milano', 'raw', 'osm_tram_oggi.json'), encoding='utf-8'))['elements']
B_tutti = unary_union([LineString([xy(p['lon'], p['lat']) for p in e['geometry']]) for e in osm if e['type'] == 'way' and 'geometry' in e]).buffer(15)
for x in T_ok:
    x['u'] = x['c'] is None and x['g'].intersection(B_tutti).length < 0.5 * x['g'].length
STEP, RAD, CELL = 10.0, 12.0, 12.0
for x in T_ok:
    L = x['g'].length; n = max(1, int(L // STEP))
    x['s'] = [x['g'].interpolate((i + .5) * L / n).coords[0] for i in range(n)]; x['sl'] = L / n
def attivo(x, y, con_u=False): return x['a'] <= y and (x['c'] is None or x['c'] > y) and (con_u or not x['u'])
def rete(att):
    H = collections.defaultdict(list); tot = 0.0
    for x in sorted(att, key=lambda x: (x['a'], x['id'])):
        nuovi = []
        for (px, py) in x['s']:
            cx, cy = int(px // CELL), int(py // CELL); cov = False
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for (qx, qy) in H.get((cx + dx, cy + dy), ()):
                        if (qx - px) ** 2 + (qy - py) ** 2 < RAD * RAD: cov = True; break
                    if cov: break
                if cov: break
            if not cov: tot += x['sl']
            nuovi.append((px, py))
        for (px, py) in nuovi: H[(int(px // CELL), int(py // CELL))].append((px, py))
    return tot
anni = list(range(1876, 2027)); serie = []; cache = {}
def rete_c(att):
    key = frozenset(id(x) for x in att)
    if key not in cache: cache[key] = rete(att)
    return cache[key]
for y in anni:
    att = [x for x in T_ok if attivo(x, y)]; attu = [x for x in T_ok if attivo(x, y, True)]
    serie.append({'anno': y, 'binari_km': round(sum(x['g'].length for x in att) / 1000, 1), 'rete_km': round(rete_c(att) / 1000, 1), 'rete_km_max': round(rete_c(attu) / 1000, 1), 'tratti': len(att),
                  'aperti_km': round(sum(x['g'].length for x in T_ok if x['a'] == y) / 1000, 1), 'chiusi_km': round(sum(x['g'].length for x in T_ok if x['c'] == y) / 1000, 1)})
# controllo con OSM di oggi
O = linee(osm, lambda t: t.get('railway') == 'tram' and t.get('service') not in ('yard', 'siding', 'spur', 'crossover'))
oggi = [x for x in T_ok if attivo(x, 2026)]
B_ohm = unary_union([x['g'] for x in oggi]).buffer(15); B_osm = unary_union([x['g'] for x in O]).buffer(15)
osm_len = sum(x['g'].length for x in O); osm_cop = sum(x['g'].intersection(B_ohm).length for x in O)
ohm_len = sum(x['g'].length for x in oggi); ohm_in_osm = sum(x['g'].intersection(B_osm).length for x in oggi)
for x in O:
    L = x['g'].length; n = max(1, int(L // STEP)); x['s'] = [x['g'].interpolate((i + .5) * L / n).coords[0] for i in range(n)]; x['sl'] = L / n; x['a'] = 0; x['id'] = 0
q = {'tratti_ohm_nel_comune': len(T), 'tratti_senza_data_inizio': len(senza), 'km_senza_data_inizio': round(sum(x['g'].length for x in senza) / 1000, 1),
     'tratti_con_date_vaghe': sum(1 for x in T if x['vago']),
     'tratti_chiusi_anno_non_noto': sum(1 for x in T_ok if x['u']), 'km_chiusi_anno_non_noto': round(sum(x['g'].length for x in T_ok if x['u']) / 1000, 1),
     'tratti_con_data_fine': sum(1 for x in T_ok if x['c']),
     'ohm_oggi_binari_km': round(ohm_len / 1000, 1), 'ohm_oggi_rete_km': serie[-1]['rete_km'],
     'osm_oggi_binari_km': round(osm_len / 1000, 1), 'osm_oggi_rete_km': round(rete(O) / 1000, 1),
     'quota_binari_osm_coperti_da_ohm': round(osm_cop / osm_len, 3), 'quota_binari_ohm_presenti_in_osm': round(ohm_in_osm / ohm_len, 3),
     'massimo_rete': max(serie, key=lambda s: s['rete_km']), 'massimo_binari': max(serie, key=lambda s: s['binari_km'])}
json.dump(q, open(os.path.join(R, 'ohm-milano', 'qualita_tram.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in q.items(): print(k, v)
for s in serie:
    if s['anno'] % 10 == 0 or s['anno'] in (1876, 1877, 2026): print(s)
# primo tram elettrico secondo le note di OHM («Trazione elettrica dal ...»)
el = [int(m.group(1)) for e in ohm if e.get('tags', {}).get('railway') == 'tram' for m in [re.search(r'[Tt]razione elettrica dal (?:\d+/\d+/)?(\d{4})', e['tags'].get('note', ''))] if m]
q['primo_elettrico'] = min(el) if el else None
tw = [e for e in ohm if e.get('tags', {}).get('railway') == 'tram']
q['fonte_zanin'] = sum(1 for e in tw if 'Zanin' in ' '.join(e['tags'].values())); q['fonte_rivista_comune'] = sum(1 for e in tw if 'Rivista mensile del Comune' in ' '.join(e['tags'].values()))
q['con_fonte'] = sum(1 for e in tw if any('source' in k for k in e['tags'])); q['tratti_scaricati'] = len(tw); print('primo elettrico', q['primo_elettrico'], len(el))
# file per la pagina
D = os.path.join(R, 'docs', 'metro', 'data')
json.dump({'nota': 'Rete del tram nel comune di Milano anno per anno, da OpenHistoricalMap e i suoi contributori (CC0), scaricata il 10/12/2026. binari_km: somma dei binari mappati attivi; rete_km: binari paralleli entro 12 m contati una volta. Tratti senza data di inizio esclusi.',
           'anni': serie, 'senza_inizio_km': q['km_senza_data_inizio'], 'oggi_osm_rete_km': q['osm_oggi_rete_km'], 'copertura_oggi': q['quota_binari_osm_coperti_da_ohm'], 'non_noti_km': q['km_chiusi_anno_non_noto'], 'non_noti_tratti': q['tratti_chiusi_anno_non_noto'], 'primo_elettrico': q['primo_elettrico'], 'senza_inizio_tratti': q['tratti_senza_data_inizio'], 'date_vaghe_tratti': q['tratti_con_date_vaghe'], 'tratti_totali': q['tratti_ohm_nel_comune'], 'fonte_zanin': q['fonte_zanin'], 'fonte_rivista_comune': q['fonte_rivista_comune'], 'con_fonte': q['con_fonte'], 'tratti_scaricati': q['tratti_scaricati']},
          open(os.path.join(D, 'ohm_tram_anni.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# tratti semplificati (tolleranza 6 m), coordinate in decametri dal centro: [inizio, fine o 0, [x0,y0, dx1,dy1, ...]]
TR = []
for x in T_ok:
    g = x['g'].simplify(6)
    pts = [(round(px / 10), round(py / 10)) for px, py in g.coords]
    flat = [pts[0][0], pts[0][1]]
    for i in range(1, len(pts)): flat += [pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]]
    TR.append([x['a'], -1 if x['u'] else (x['c'] or 0), flat])
TR.sort(key=lambda r: r[0])
json.dump({'nota': 'Tratti di binario del tram nel comune di Milano, OpenHistoricalMap e i suoi contributori (CC0). [anno di inizio, anno di fine (0 = attivo, -1 = chiuso in un anno non noto), [x0,y0,dx,dy,...]] in decametri da lon %.4f lat %.4f; x verso est, y verso nord; 1 grado di longitudine = %.1f m, di latitudine = %.1f m.' % (LON0, LAT0, KX, KY),
           'lon0': LON0, 'lat0': LAT0, 'kx': round(KX, 1), 'ky': KY, 'tratti': TR}, open(os.path.join(D, 'ohm_tram_tratti.json'), 'w', encoding='utf-8'), separators=(',', ':'))
print('pesi', os.path.getsize(os.path.join(D, 'ohm_tram_tratti.json')), os.path.getsize(os.path.join(D, 'ohm_tram_anni.json')))
