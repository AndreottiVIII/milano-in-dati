"""Guarda il campione di prova (solo etichette) del giro fonti del 10/12 per scegliere cosa scaricare con geometria."""
import json, sys, collections
d = json.load(open(sys.argv[1], encoding='utf-8'))
c = collections.Counter()
for e in d['elements']:
    t = e.get('tags') or {}
    for k in ('railway', 'amenity', 'public_transport', 'route'):
        if k in t: c[(e['type'], k, t[k])] += 1
for k, v in c.most_common(60): print(v, k)
