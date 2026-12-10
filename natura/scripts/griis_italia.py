"""Scarica da GBIF l'elenco GRIIS Italia (specie introdotte, DOI 10.15468/n4iafs, CC BY 4.0): chiave GBIF, nome, regno."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gbif import *
K = 'f6ae66a3-f267-4d03-8541-fdfa7ffc9eaf'
righe = []; off = 0
while True:
    d = get('species/search', {'datasetKey': K, 'rank': 'SPECIES', 'limit': 500, 'offset': off})
    for r in d['results']:
        righe.append({'nub': r.get('nubKey'), 'nome': r.get('canonicalName'), 'regno': r.get('kingdom'), 'classe': r.get('class'), 'stato': r.get('taxonomicStatus')})
    off += 500
    if d['endOfRecords'] or not d['results']: break
json.dump(righe, open(os.path.join(R, 'raw', 'griis_italia.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(len(righe), sum(1 for r in righe if r['nub']))
