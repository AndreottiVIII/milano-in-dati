"""Controllo: i conteggi scaricati riga per riga devono coincidere con i conteggi a faccette di GBIF (stessa area, stessi filtri)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gbif import *
from _dati import carica
g = json.load(open(os.path.join(R, '..', 'docs', 'hinterland', 'data', 'comuni.geojson'), encoding='utf-8'))
mi = [f for f in g['features'] if f['properties']['g'] == 'MILANO'][0]
wkt = wkt_poligono(mi['geometry']['coordinates'])
d = get('occurrence/search', {'geometry': wkt, 'limit': 0, 'facet': 'year', 'facetLimit': 60, 'basisOfRecord': ['HUMAN_OBSERVATION', 'MACHINE_OBSERVATION'], 'occurrenceStatus': 'PRESENT'})
fac = {int(c['name']): c['count'] for c in d['facets'][0]['counts']}
df = carica()
mio = df.groupby('year').size()
print('anno  gbif  scaricate  differenza')
for a in range(2015, 2027):
    print(a, fac.get(a, 0), int(mio.get(a, 0)), fac.get(a, 0) - int(mio.get(a, 0)))
print('totale gbif 2015-2026', sum(fac.get(a, 0) for a in range(2015, 2027)), 'scaricate', len(df))
