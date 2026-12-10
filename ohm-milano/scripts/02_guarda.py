"""Prima occhiata: chiavi delle etichette dei cinema e dei tram, forme delle date."""
import json, os, collections, re
QUI = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(QUI, '..', 'raw', 'ohm_milano.json'), encoding='utf-8'))
def kind(t):
    if t.get('amenity') == 'cinema': return 'cinema'
    if t.get('railway') == 'tram': return 'tram'
    return None
for K in ('cinema', 'tram'):
    els = [e for e in d['elements'] if kind(e.get('tags', {})) == K]
    keys = collections.Counter(k for e in els for k in e['tags'])
    print(K, len(els), collections.Counter(e['type'] for e in els)); print(keys.most_common(40))
    forme = collections.Counter()
    for e in els:
        for k in ('start_date', 'end_date'):
            v = e['tags'].get(k)
            forme[(k, re.sub(r'\d', '9', v) if v else None)] += 1
    print(sorted(forme.items(), key=lambda x: -x[1])[:20])
    for e in els[:5]: print(e['tags'])
