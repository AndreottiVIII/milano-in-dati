"""Cinema anno per anno per la mappa con il cursore: l'elenco della pagina Cinema spariti (docs/cinema-spariti/data/cinema.json) + OpenHistoricalMap (CC0).
Regole:
- Si parte dalle 199 sale della pagina (date della pagina: sono quelle del grafico «Quanti cinema c'erano»).
- Ogni punto OHM (un punto per ogni nome avuto dalla sala) si abbina a una sala della pagina se: un nome in comune (anche il nome alternativo)
  e periodi che si toccano (±3 anni); se la posizione della pagina è esatta deve stare entro 400 m, se è approssimata o manca va bene ovunque
  (si sceglie la più vicina). I punti OHM nello stesso posto (entro 35 m) di un punto abbinato, con anni compatibili, vanno alla stessa sala.
- Posizione: quella di OHM se la sala è abbinata e la pagina non ha una posizione esatta; altrimenti quella della pagina.
- Sale aperte oggi senza anno di apertura nella pagina: se OHM lo ha, si usa quello di OHM.
- Sale solo su OHM (nessun punto abbinato): si aggiungono con le date di OHM.
Scrive docs/cinema-spariti/data/ohm_cinema_anni.json (nuovo file) e ohm-milano/cinema_abbinamenti.csv (per controllare a mano).
Uso: python -I -X utf8 ohm-milano/scripts/08_cinema.py"""
import json, os, re, math, unicodedata, collections, csv
QUI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(QUI))
ohm = json.load(open(os.path.join(R, 'ohm-milano', 'raw', 'ohm_milano.json'), encoding='utf-8'))['elements']
pag = json.load(open(os.path.join(R, 'docs', 'cinema-spariti', 'data', 'cinema.json'), encoding='utf-8'))['cinema']
VIA = {'cinema', 'cine', 'cin', 'cineteatro', 'teatro', 'multisala', 'spazio', 'spaziocinema', 'sala', 'uci', 'cinemas', 'film', 'center', 'arena', 'il', 'la', 'lo', 'nuovo', 'supercinema', 'e', 'di', 'del', 'della', 'delle', 'milano', 'via', 'piazza', 'centro', 'viale', 'corso', 'sexy', 'cinestudio', 'auditorium'}
def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return {x for x in re.findall(r'[a-z0-9]+', s) if x not in VIA and len(x) > 2}
def km(a, b, c, d): return 6371 * math.hypot(math.radians(c - a), math.radians(d - b) * math.cos(math.radians(a)))
def anno(v):
    m = re.match(r'(\d{4})', v or ''); return int(m.group(1)) if m else None
def tocca(a1, c1, a2, c2):
    if a1 is None or a2 is None: return True
    return a1 <= (c2 or 2030) + 3 and a2 <= (c1 or 2030) + 3
O = [{'id': e['id'], 'n': e['tags']['name'], 'lat': e['lat'], 'lon': e['lon'], 'a': anno(e['tags'].get('start_date')), 'c': anno(e['tags'].get('end_date')),
      'circa': bool(re.search(r'[/~?]|\.\.', e['tags'].get('start_date:edtf', '') + e['tags'].get('end_date:edtf', ''))), 'w': norm(e['tags']['name'])}
     for e in ohm if e.get('tags', {}).get('amenity') == 'cinema']
P = []
for x in pag:
    per = [list(p) for p in (x.get('per') or [])]
    if per and x['st'] != 'chiuso': per[-1][1] = None
    P.append({'id': x['id'], 'n': x['n'], 'alt': x.get('alt') or '', 'ind': x.get('ind') or '', 'lat': x.get('lat'), 'lon': x.get('lon'), 'pos': x.get('pos') or '',
              'st': x['st'], 'per': per, 'circa': bool(x.get('ac') or x.get('cc')), 'w': norm(x['n']) | norm(x.get('alt')), 'ohm': []})
def pa(p): return (p['per'][0][0] if p['per'] else None), (p['per'][-1][1] if p['per'] else None)
# 1) abbinamento per nome
for o in O:
    cand = []
    for p in P:
        if not (o['w'] & p['w']): continue
        a, c = pa(p)
        if p['st'] == 'chiuso' and not tocca(o['a'], o['c'], a, c): continue
        if p['lat'] is not None:
            d = km(o['lat'], o['lon'], p['lat'], p['lon'])
            if p['pos'] == 'e' and d > 0.4: continue
        else: d = 5
        cand.append((d, p['id'], p))
    if cand:
        cand.sort(key=lambda t: t[0]); o['p'] = cand[0][2]; o['come'] = 'nome'; cand[0][2]['ohm'].append(o)
# 2) stessi posti
for o in O:
    if o.get('p'): continue
    for q in O:
        if q.get('p') and q.get('come') == 'nome' and km(o['lat'], o['lon'], q['lat'], q['lon']) < 0.035:
            p = q['p']; a, c = pa(p)
            if tocca(o['a'], o['c'], a, c): o['p'] = p; o['come'] = 'posto'; p['ohm'].append(o); break
# 3) solo OHM: raggruppa per posto
solo = [o for o in O if not o.get('p')]
grp = []
for o in solo:
    for g in grp:
        if any(km(o['lat'], o['lon'], q['lat'], q['lon']) < 0.035 for q in g): g.append(o); break
    else: grp.append([o])
S = []
def yr(v): return v
for p in P:
    lat, lon, pos = p['lat'], p['lon'], p['pos']
    if p['ohm'] and pos != 'e':
        lat = sum(o['lat'] for o in p['ohm']) / len(p['ohm']); lon = sum(o['lon'] for o in p['ohm']) / len(p['ohm']); pos = 'h'
    per = p['per']; fonte_date = 'p'
    if not per and p['ohm']:
        a = min(o['a'] for o in p['ohm'] if o['a']); per = [[a, None if p['st'] != 'chiuso' else max((o['c'] or 0) for o in p['ohm']) or None]]; fonte_date = 'h'
    nomi = [[o['n'], o['a'], o['c']] for o in sorted(p['ohm'], key=lambda o: o['a'] or 0)]
    S.append({'id': p['id'], 'n': p['n'], 'ind': p['ind'], 'lat': round(lat, 5) if lat else None, 'lon': round(lon, 5) if lon else None, 'pos': pos,
              'per': per, 'oggi': p['st'] != 'chiuso', 'fd': fonte_date, 'circa': p['circa'], 'ohm': nomi})
for g in grp:
    g.sort(key=lambda o: o['a'] or 0)
    per = [[o['a'], o['c']] for o in g]
    S.append({'n': g[-1]['n'] if len(g) == 1 else ' / '.join(dict.fromkeys(o['n'] for o in g)), 'ind': '', 'lat': round(sum(o['lat'] for o in g) / len(g), 5), 'lon': round(sum(o['lon'] for o in g) / len(g), 5),
              'pos': 'h', 'per': per, 'oggi': any(o['c'] is None for o in g), 'fd': 'h', 'circa': any(o['circa'] for o in g), 'ohm': [[o['n'], o['a'], o['c']] for o in g], 'solo_ohm': 1})
# posizioni fuori dal comune (geocodifica sbagliata): si tolgono, la sala resta nei conti
from shapely.geometry import shape, Point
MIc = [f for f in json.load(open(os.path.join(R, 'docs', 'hinterland', 'data', 'comuni.geojson'), encoding='utf-8'))['features'] if f['properties'].get('g') == 'MILANO'][0]
MIp = shape(MIc['geometry']).buffer(0.002)
fuori = []
for x in S:
    if x['lat'] is not None and not MIp.contains(Point(x['lon'], x['lat'])):
        fuori.append((x['n'], x['pos'], x['lat'], x['lon'])); x['lat'] = x['lon'] = None; x['pos'] = ''
print('fuori dal comune, posizione tolta:', fuori)
def aperto(s, y): return any(a is not None and a <= y and (c is None or c >= y) for a, c in s['per'])
anni = list(range(1896, 2027))
serie = {str(y): sum(1 for s in S if s['lat'] and aperto(s, y)) for y in anni}
serie_tutte = {str(y): sum(1 for s in S if aperto(s, y)) for y in anni}
serie_pag = {str(y): sum(1 for s in S if not s.get('solo_ohm') and aperto(s, y)) for y in anni}
oggi_senza_anno = sum(1 for s in S if s['oggi'] and not s['per'])
st = {'sale': len(S), 'dalla_pagina': len(P), 'solo_ohm': len(grp), 'punti_ohm': len(O), 'punti_ohm_abbinati': sum(1 for o in O if o.get('p')),
      'per_nome': sum(1 for o in O if o.get('come') == 'nome'), 'per_posto': sum(1 for o in O if o.get('come') == 'posto'),
      'sale_pagina_con_ohm': sum(1 for p in P if p['ohm']), 'posizione_da_ohm': sum(1 for s in S if s['pos'] == 'h' and not s.get('solo_ohm')),
      'posizione_ohm_prima_mancante': sum(1 for p in P if p['ohm'] and p['lat'] is None),
      'spostate_oltre_500m': sum(1 for p in P if p['ohm'] and p['lat'] is not None and p['pos'] != 'e' and km(p['lat'], p['lon'], sum(o['lat'] for o in p['ohm']) / len(p['ohm']), sum(o['lon'] for o in p['ohm']) / len(p['ohm'])) > 0.5),
      'pos_esatta_e_ohm_distanza_mediana_m': None, 'senza_posizione': sum(1 for s in S if not s['lat']), 'posizione_fuori_comune_tolta': len(fuori), 'aperte_oggi_senza_anno': oggi_senza_anno,
      'anno_apertura_da_ohm': sum(1 for s in S if s['fd'] == 'h' and not s.get('solo_ohm'))}
dd = sorted(km(p['lat'], p['lon'], o['lat'], o['lon']) * 1000 for p in P if p['pos'] == 'e' and p['lat'] for o in p['ohm'] if o['come'] == 'nome')
st['pos_esatta_e_ohm_distanza_mediana_m'] = round(dd[len(dd) // 2]) if dd else None; st['n_confronti_pos_esatta'] = len(dd)
# accordo sulle date tra pagina e OHM (sale abbinate con date in entrambe)
da, dc = [], []
for p in P:
    if not p['ohm'] or not p['per']: continue
    oa = [o['a'] for o in p['ohm'] if o['a']]; oc = [o['c'] for o in p['ohm']]
    if oa and p['per'][0][0]: da.append(abs(min(oa) - p['per'][0][0]))
    if p['st'] == 'chiuso' and oc and None not in oc and p['per'][-1][1]: dc.append(abs(max(oc) - p['per'][-1][1]))
st['confronti_apertura'] = len(da); st['apertura_entro_3'] = sum(1 for x in da if x <= 3); st['confronti_chiusura'] = len(dc); st['chiusura_entro_3'] = sum(1 for x in dc if x <= 3)
ohm_raw = [e for e in ohm if e.get('tags', {}).get('amenity') == 'cinema']
st['ohm_fonte_principale'] = sum(1 for e in ohm_raw if 'giusepperausa' in (e['tags'].get('source:url', '') + e['tags'].get('start_date:source', '') + e['tags'].get('end_date:source', '')))
st['ohm_inizio_solo_anno'] = sum(1 for e in ohm_raw if len(e['tags'].get('start_date', '')) == 4)
st['ohm_inizio_intervallo'] = sum(1 for e in ohm_raw if re.search(r'[/~?]|\.\.', e['tags'].get('start_date:edtf', '')))
st['ohm_fine_intervallo'] = sum(1 for e in ohm_raw if re.search(r'[/~?]|\.\.', e['tags'].get('end_date:edtf', '')))
mx = max(anni, key=lambda y: serie_tutte[str(y)])
out = {'nota': "Sale cinematografiche di Milano anno per anno. Elenco della pagina (spazioCinema 2017, Wikidata, OpenStreetMap) unito a OpenHistoricalMap e i suoi contributori (CC0), scaricato il 10/12/2026. per = periodi di attività [apertura, chiusura] (null = aperta). pos: e = posizione esatta della pagina, h = posizione da OpenHistoricalMap, a = approssimata (geocodifica). ohm = nomi e anni su OpenHistoricalMap.",
       'stat': st, 'anni': serie_tutte, 'anni_pagina': serie_pag, 'massimo': {'anno': mx, 'sale': serie_tutte[str(mx)]},
       'sale': [{k: v for k, v in s.items() if v not in ('', [], None, False) or k in ('per',)} for s in S]}
json.dump(out, open(os.path.join(R, 'docs', 'cinema-spariti', 'data', 'ohm_cinema_anni.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(R, 'ohm-milano', 'cinema_abbinamenti.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['sala_pagina', 'periodi_pagina', 'pos_pagina', 'nomi_ohm', 'come'])
    for p in P: w.writerow([p['n'], p['per'], p['pos'], '; '.join('%s %s-%s' % (o['n'], o['a'], o['c']) for o in p['ohm']), ','.join(o['come'] for o in p['ohm'])])
    for g in grp: w.writerow(['(solo OHM)', '', '', '; '.join('%s %s-%s' % (o['n'], o['a'], o['c']) for o in g), ''])
for k, v in st.items(): print(k, v)
print('massimo', out['massimo'], {y: (serie_tutte[y], serie_pag[y]) for y in ('1910', '1930', '1950', '1960', '1970', '1990', '2010', '2026')})
print('SOLO OHM:', '; '.join(s['n'] + ' ' + str(s['per']) for s in S if s.get('solo_ohm')))
print('peso', os.path.getsize(os.path.join(R, 'docs', 'cinema-spariti', 'data', 'ohm_cinema_anni.json')))
