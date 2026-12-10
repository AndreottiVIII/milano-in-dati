"""Scarica da GBIF (API pubblica, nessun account) le osservazioni dentro il confine del Comune di Milano, anni 2015-2026.
Salva solo i campi che servono (e un codice anonimo per chi ha osservato), a pezzi di 300 righe in raw/occ/.
Riparte da dove si e' fermato: i pezzi gia' scritti non si rifanno. Pausa di 1,1 secondi tra una richiesta e l'altra.
Uso: python -I -X utf8 scripts/scarica_occorrenze.py"""
import sys, os, json, time, hashlib, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gbif import R, UA, BASE, PAUSA, wkt_poligono
OUT = os.path.join(R, 'raw', 'occ'); os.makedirs(OUT, exist_ok=True)
g = json.load(open(os.path.join(R, '..', 'docs', 'hinterland', 'data', 'comuni.geojson'), encoding='utf-8'))
mi = [f for f in g['features'] if f['properties']['g'] == 'MILANO'][0]
WKT = wkt_poligono(mi['geometry']['coordinates'])
CAMPI = ['key', 'datasetKey', 'year', 'month', 'day', 'decimalLatitude', 'decimalLongitude', 'coordinateUncertaintyInMeters',
         'speciesKey', 'species', 'scientificName', 'taxonRank', 'kingdomKey', 'kingdom', 'classKey', 'class', 'order', 'family',
         'license', 'basisOfRecord', 'individualCount', 'establishmentMeans', 'vernacularName', 'issues']

def chiedi(params):
    url = BASE + 'occurrence/search?' + urllib.parse.urlencode(params, doseq=True)
    for t in range(6):
        try:
            time.sleep(PAUSA)
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120) as r:
                return json.load(r)
        except Exception as e:
            print('errore', e, flush=True); time.sleep(10 * (t + 1))
    raise RuntimeError('troppi errori')

def riga(o):
    r = {k: o.get(k) for k in CAMPI}
    r['obs'] = hashlib.sha1(('x' + str(o.get('recordedBy') or '')).encode()).hexdigest()[:10] if o.get('recordedBy') else None
    r['issues'] = [i for i in (o.get('issues') or []) if i in ('COORDINATE_ROUNDED', 'COUNTRY_COORDINATE_MISMATCH', 'COORDINATE_UNCERTAINTY_METERS_INVALID')]
    return r

LIM = 300
# Il servizio non risponde piu' oltre i 10.000 risultati per richiesta: dal 2021 si chiede un mese alla volta.
lavori = [(a, None) for a in range(2015, 2021)] + [(a, m) for a in range(2021, 2027) for m in range(1, 13)]
for anno, mese in lavori:
    off = 0
    sigla = '%d' % anno if mese is None else '%dm%02d' % (anno, mese)
    while True:
        fp = os.path.join(OUT, '%s_%06d.json' % (sigla, off))
        if os.path.exists(fp):
            d = json.load(open(fp, encoding='utf-8'))
        else:
            q = {'geometry': WKT, 'year': anno, 'basisOfRecord': ['HUMAN_OBSERVATION', 'MACHINE_OBSERVATION'],
                 'occurrenceStatus': 'PRESENT', 'limit': LIM, 'offset': off}
            if mese: q['month'] = mese
            a = chiedi(q)
            d = {'count': a['count'], 'end': a['endOfRecords'], 'rows': [riga(o) for o in a['results']]}
            json.dump(d, open(fp + '.tmp', 'w', encoding='utf-8'), ensure_ascii=False)
            os.replace(fp + '.tmp', fp)
            print(sigla, off, a['count'], flush=True)
        if d['end'] or not d['rows']:
            break
        off += LIM
print('FATTO')
